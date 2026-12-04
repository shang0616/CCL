//! D02/D13 production CLI regressions, independent of the Python candidate model.
use serde_json::Value;
use std::{
    fs,
    path::{Path, PathBuf},
    process::{Command, Output},
    sync::atomic::{AtomicUsize, Ordering},
};
static NEXT: AtomicUsize = AtomicUsize::new(0);
fn dir() -> PathBuf {
    let p = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("target/file-tests")
        .join(format!(
            "{}-{}-{}",
            std::process::id(),
            NEXT.fetch_add(1, Ordering::Relaxed),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
    fs::create_dir_all(&p).unwrap();
    p
}
fn file(p: &Path, text: &str) {
    fs::write(p, text).unwrap();
}
fn cli(command: &str, path: &Path, args: &[&str]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_ccl"))
        .arg(command)
        .arg(path)
        .args(args)
        .arg("--json")
        .output()
        .unwrap()
}
fn json(o: &Output) -> Value {
    serde_json::from_slice(&o.stdout)
        .unwrap_or_else(|_| panic!("stdout {:?}, stderr {:?}", o.stdout, o.stderr))
}
fn error(o: Output, code: &str) -> Value {
    assert_eq!(
        o.status.code(),
        Some(1),
        "{}",
        String::from_utf8_lossy(&o.stderr)
    );
    let v = json(&o);
    assert_eq!(v["diagnostic"]["code"], code, "{v}");
    v
}
const EN: &str = "fn main():\n    print(7)\n";
const ZH: &str = "函数 主程序():\n    输出(7)\n";
fn manifest(p: &Path, locale: &str) {
    file(
        &p.join("ccl.toml"),
        &format!(
            "manifest_version=1\n[package]\nname='test'\nlanguage_version='0.1'\n[source]\ndefault_locale='{locale}'\n"
        ),
    );
}
#[test]
fn kinds_are_checked_before_content_and_do_not_execute_ir() {
    let d = dir();
    for (name, cmd, code) in [
        ("a.txt", "run", "E_FILETYPE"),
        ("a.ccir", "run", "E_INPUT_KIND"),
        ("a.cclng", "check-ir", "E_INPUT_KIND"),
        ("a.ccl", "check-ir", "E_INPUT_KIND"),
    ] {
        let p = d.join(name);
        file(&p, EN);
        error(cli(cmd, &p, &[]), code);
    }
    let p = d.join("a.cclng");
    error(cli("check-ir", &p, &["--legacy-ir"]), "E_INPUT_KIND");
}
#[test]
fn locale_priority_table_and_conflicts() {
    for (header, explicit, project, expected) in [
        (Some("zh-CN"), None, Some("en"), "zh-CN"),
        (Some("en"), Some("en"), Some("zh-CN"), "en"),
        (None, Some("zh-CN"), Some("en"), "zh-CN"),
        (None, None, Some("zh-CN"), "zh-CN"),
        (None, Some("en"), None, "en"),
    ] {
        let d = dir();
        if let Some(v) = project {
            manifest(&d, v);
        }
        let p = d.join("同一个后缀.CCLNG");
        file(
            &p,
            &format!(
                "{}{}",
                header.map_or(String::new(), |v| format!("#!ccl locale={v}\n")),
                if expected == "en" { EN } else { ZH }
            ),
        );
        let flags = explicit.map_or(vec![], |v| vec!["--locale", v]);
        let o = cli("run", &p, &flags);
        assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stdout));
        assert_eq!(json(&o)["output"], serde_json::json!(["7"]));
    }
    let d = dir();
    manifest(&d, "en");
    let p = d.join("a.cclng");
    file(&p, &format!("#!ccl locale=zh-CN\n{ZH}"));
    let v = error(cli("check", &p, &["--locale", "en"]), "E_LOCALE_CONFLICT");
    assert_eq!(v["diagnostic"]["span"]["start"], 13);
    file(&p, EN);
    error(cli("check", &p, &["--no-project"]), "E_LOCALE_MISSING");
}
#[test]
fn directive_errors_are_located_and_strings_are_not_directives() {
    for (text, code) in [
        ("\n#!ccl locale=en\n", "E_LOCALE_POSITION"),
        ("#!ccl locale=en\n#!ccl locale=en\n", "E_LOCALE_DUPLICATE"),
        ("#!CCL locale=en\n", "E_LOCALE_DIRECTIVE"),
        (" #!ccl locale=en\n", "E_LOCALE_DIRECTIVE"),
        ("#!ccl locale=en other=1\n", "E_LOCALE_DIRECTIVE"),
        ("#!ccl locale=EN\n", "E_LOCALE_UNKNOWN"),
        ("#!ccl locale=fr\n", "E_LOCALE_UNKNOWN"),
    ] {
        let d = dir();
        let p = d.join("a.cclng");
        file(&p, text);
        error(cli("check", &p, &[]), code);
    }
    let d = dir();
    let p = d.join("a.cclng");
    file(&p, "fn main():\n    print(\"#!ccl locale=zh-CN\")\n");
    assert!(cli("run", &p, &["--locale", "en"]).status.success());
}
#[test]
fn bom_crlf_unicode_paths_and_original_spans() {
    let d = dir();
    let p = d.join("中文 空格.cclng");
    let source = "\u{feff}#!ccl locale=zh-CN\r\n函数 主程序():\r\n    输出(未定义)\r\n";
    file(&p, source);
    let v = error(cli("check", &p, &[]), "E_NAME");
    assert_eq!(
        v["diagnostic"]["span"]["start"].as_u64().unwrap() as usize,
        source.find("未定义").unwrap()
    );
    file(&p, "\u{feff}fn main():\r\n    print(7)\r\n");
    assert_eq!(
        json(&cli("run", &p, &["--locale", "en"]))["output"],
        serde_json::json!(["7"])
    );
    fs::write(&p, b"#!ccl locale=en\n\xff").unwrap();
    assert_eq!(
        error(cli("check", &p, &[]), "E_ENCODING")["diagnostic"]["span"]["start"],
        16
    );
}
#[test]
fn manifests_are_bounded_strict_and_nearest() {
    let d = dir();
    manifest(&d, "en");
    let child = d.join("child");
    fs::create_dir_all(&child).unwrap();
    manifest(&child, "zh-CN");
    let p = child.join("a.cclng");
    file(&p, ZH);
    assert!(cli("check", &p, &[]).status.success());
    file(&child.join("ccl.toml"), "manifest_version=1\nunknown=1\n");
    error(cli("check", &p, &[]), "E_MANIFEST_SCHEMA");
    file(&child.join("ccl.toml"), "[\n");
    error(cli("check", &p, &[]), "E_MANIFEST_SYNTAX");
    file(&child.join("ccl.toml"), "manifest_version=2\n");
    error(cli("check", &p, &[]), "E_MANIFEST_SCHEMA");
    manifest(&child, "fr");
    let e = error(cli("check", &p, &["--locale", "zh-CN"]), "E_LOCALE_UNKNOWN");
    assert!(e["file"].as_str().unwrap().ends_with("ccl.toml"));
    file(&child.join("ccl.toml"), &"x".repeat(65537));
    error(cli("check", &p, &[]), "E_SOURCE_LIMIT");
}
#[test]
fn explicit_project_and_repository_stop_boundary() {
    let d = dir();
    manifest(&d, "zh-CN");
    let repo = d.join("nested-repo");
    fs::create_dir_all(repo.join(".git")).unwrap();
    let p = repo.join("a.cclng");
    file(&p, ZH);
    error(cli("check", &p, &[]), "E_LOCALE_MISSING");
    assert!(
        cli("check", &p, &["--project", d.to_str().unwrap()])
            .status
            .success()
    );
}
#[test]
fn emit_output_is_explicit_typed_and_never_overwrites() {
    let d = dir();
    let p = d.join("source.cclng");
    file(&p, &format!("#!ccl locale=en\n{EN}"));
    let out = d.join("导出.ccir");
    let o = cli("emit-ir", &p, &["--output", out.to_str().unwrap()]);
    assert!(o.status.success(), "{:?}", json(&o));
    assert!(cli("check-ir", &out, &[]).status.success());
    error(cli("run", &out, &[]), "E_INPUT_KIND");
    let bytes = fs::read(&out).unwrap();
    error(
        cli("emit-ir", &p, &["--output", out.to_str().unwrap()]),
        "E_OUTPUT_EXISTS",
    );
    assert_eq!(fs::read(&out).unwrap(), bytes);
    error(
        cli("emit-ir", &p, &["--output", p.to_str().unwrap()]),
        "E_OUTPUT_KIND",
    );
    let legacy = d.join("old.log");
    fs::write(&legacy, bytes).unwrap();
    error(cli("check-ir", &legacy, &[]), "E_FILETYPE");
    assert!(cli("check-ir", &legacy, &["--legacy-ir"]).status.success());
}
#[test]
fn legacy_sources_are_preserved_and_new_sources_require_locale() {
    let d = dir();
    let old = d.join("old.ccl");
    file(&old, EN);
    assert!(cli("run", &old, &[]).status.success());
    let new = d.join("new.cclng");
    file(&new, EN);
    error(cli("check", &new, &[]), "E_LOCALE_MISSING");
    error(cli("check", &new, &["--locale", "fr"]), "E_LOCALE_UNKNOWN");
    file(&new, &" ".repeat(1048577));
    error(cli("check", &new, &["--locale", "en"]), "E_SOURCE_LIMIT");
}
#[test]
fn bilingual_canonical_ir_and_entry_symbol_match_after_metadata() {
    let en =
        ccl::files::metadata("\u{feff}#!ccl locale=en\r\nfn main():\r\n    print(7)\r\n").unwrap();
    let zh = ccl::files::metadata("#!ccl locale=zh-CN\n函数 主程序():\n    输出(7)\n").unwrap();
    assert_eq!(
        ccl::ir::canonical(&ccl::compile(&en.prepared, "en").unwrap()),
        ccl::ir::canonical(&ccl::compile(&zh.prepared, "zh-CN").unwrap())
    );
    let a = ccl::syntax::parse(&en.prepared, &ccl::syntax::Registry::load("en").unwrap()).unwrap();
    let b =
        ccl::syntax::parse(&zh.prepared, &ccl::syntax::Registry::load("zh-CN").unwrap()).unwrap();
    assert_eq!(a.functions[0].name, b.functions[0].name);
    // Full AST canonicalization is separate from symbol/semantic IR equivalence.
}
