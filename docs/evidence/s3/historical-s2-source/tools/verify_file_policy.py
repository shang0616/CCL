"""P0 D13 candidate tests + observations of unchanged S0. Does not accept D13."""
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import subprocess
import tomllib
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = ROOT / "experiments/file-types/v1"
OUT = ROOT / "docs/evidence/d13"
if (OUT / "policy-probe.json").exists():
    raise SystemExit("Historical D13 candidate/S0 observations are preserved. Current production integration is tested by tools/verify_s1.py and tests/files.rs.")
LOGS = OUT / "logs"
WORK = ROOT / "target/d13-probe"
for path in [LOGS, WORK]:
    path.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("d13_policy_probe", EXPERIMENT / "policy_probe.py")
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)
cases, observations = [], []


def expect(name, fn, expected=None, code=None):
    try:
        actual = fn()
        passed = code is None and (expected is None or actual == expected)
        detail = actual
    except policy.PolicyError as e:
        passed, detail = e.code == code, dict(code=e.code, message=str(e), start=e.start, end=e.end)
    cases.append(dict(name=name, passed=passed, expected_code=code, detail=detail))


def locale(data, cli=None, project=None):
    return policy.select_locale(data, cli, project)["locale"]


for path, kind in [("main.cclng", "source"), ("main.CCLNG", "source"), ("数据.cclng", "source"), ("dump.ccir", "core-ir"), ("dump.CCIR", "core-ir")]:
    expect("kind:"+path, lambda p=path: policy.file_kind(p), kind)
for path in ["main.ccl", "main.cclx", "main.cclsrc", "main.cclzh", "main.cclen", "main.txt", "main.cclng.bak", "main"]:
    expect("reject-kind:"+path, lambda p=path: policy.file_kind(p), code="E_FILETYPE")
expect("core-ir-is-not-source", lambda: policy.validate_input("run", "main.ccir"), code="E_INPUT_KIND")
expect("source-is-not-core-ir", lambda: policy.validate_input("check-ir", "main.cclng"), code="E_INPUT_KIND")
expect("file-over-project", lambda: locale(b"#!ccl locale=zh-CN\n", project="en"), "zh-CN")
expect("project-default", lambda: locale(b"# comment\n", project="zh-CN"), "zh-CN")
expect("explicit-cli-without-file", lambda: locale(b"fn main():\n", cli="en"), "en")
expect("cli-over-project-without-file", lambda: locale(b"# comment", cli="en", project="zh-CN"), "en")
expect("matching-cli-and-file", lambda: locale(b"#!ccl locale=en\n", cli="en", project="zh-CN"), "en")
expect("conflicting-cli-and-file", lambda: locale(b"#!ccl locale=zh-CN\n", cli="en"), code="E_LOCALE_CONFLICT")
expect("no-implicit-english", lambda: locale(b"fn main():\n"), code="E_LOCALE_MISSING")
expect("filename-not-a-locale", lambda: locale("# 中文 comment\n".encode(), project="en"), "en")
expect("directive-not-first", lambda: locale(b"\n#!ccl locale=en\n", project="en"), code="E_LOCALE_POSITION")
expect("duplicate-directive", lambda: locale(b"#!ccl locale=en\n#!ccl locale=en\n"), code="E_LOCALE_DUPLICATE")
expect("directive-key-case", lambda: locale(b"#!CCL locale=en\n"), code="E_LOCALE_DIRECTIVE")
expect("directive-indented", lambda: locale(b" #!ccl locale=en\n"), code="E_LOCALE_DIRECTIVE")
expect("directive-unknown-field", lambda: locale(b"#!ccl locale=en other=true\n"), code="E_LOCALE_DIRECTIVE")
expect("locale-case", lambda: locale(b"#!ccl locale=EN\n"), code="E_LOCALE_UNKNOWN")
expect("uninstalled-locale", lambda: locale(b"#!ccl locale=fr\n"), code="E_LOCALE_UNKNOWN")
expect("invalid-utf8", lambda: locale(b"\xff"), code="E_ENCODING")
bom = b"\xef\xbb\xbf#!ccl locale=zh-CN\r\n"
resolved = policy.select_locale(bom)
expect("BOM-and-CRLF-span", lambda: bom[resolved["directive_value_span"]["start"]:resolved["directive_value_span"]["end"]].decode(), "zh-CN")
manifest = (EXPERIMENT / "fixtures/ccl.toml").read_bytes()
expect("candidate-manifest", lambda: policy.manifest_default(manifest), "zh-CN")
expect("candidate-manifest-unknown", lambda: policy.manifest_default(manifest+b"\nunknown = true\n"), code="E_MANIFEST_SCHEMA")
expect("candidate-manifest-version", lambda: policy.manifest_default(manifest.replace(b"manifest_version = 1", b"manifest_version = 2")), code="E_MANIFEST_SCHEMA")
expect("candidate-manifest-syntax", lambda: policy.manifest_default(b"["), code="E_MANIFEST_SYNTAX")
expect("candidate-manifest-locale-type", lambda: policy.manifest_default(b'manifest_version=1\n[source]\ndefault_locale=[]'), code="E_LOCALE_UNKNOWN")
lock = tomllib.loads((EXPERIMENT / "fixtures/ccl.lock").read_text(encoding="utf-8"))
expect("lock-field-shape-only", lambda: lock["lock_version"] == 1 and {p["locale"] for p in lock["language_packs"]} == {"en", "zh-CN"}, True)
expect("unicode-portable-names", lambda: policy.collision_check(["src/统计.cclng", "src/statistics.cclng"]), True)
expect("NFC-collision", lambda: policy.collision_check(["café.cclng", "cafe\u0301.cclng"]), code="E_FILENAME_COLLISION")
expect("case-collision", lambda: policy.collision_check(["Main.cclng", "main.cclng"]), code="E_FILENAME_COLLISION")
expect("representative-confusable", lambda: policy.collision_check(["data.cclng", "dаta.cclng"]), code="E_FILENAME_CONFUSABLE_PROBE")
for name in ["CON.cclng", "nul.ccir", "COM¹.cclng", "bad?.cclng", "trailing.cclng.", "src/../main.cclng"]:
    expect("reserved-name:"+name, lambda n=name: policy.path_key(n), code="E_FILENAME")
editor = EXPERIMENT / "editor-prototype"
package = json.loads((editor / "package.json").read_text(encoding="utf-8"))
languages = package["contributes"]["languages"]
expect("one-source-language-id", lambda: [p["id"] for p in languages if ".cclng" in p["extensions"]], ["cclng"])
expect("no-legacy-ccl-id-override", lambda: all(p["id"] != "ccl" and ".ccl" not in p["extensions"] for p in languages), True)
expect("editor-kind-separation", lambda: languages[0]["id"] != languages[1]["id"], True)
for locale_id in ["en", "zh-CN"]:
    expect("editor-first-line:"+locale_id, lambda l=locale_id: bool(re.fullmatch(languages[0]["firstLine"], "#!ccl locale="+l)), True)
for grammar in package["contributes"]["grammars"]:
    value = json.loads((editor / grammar["path"]).read_text(encoding="utf-8"))
    expect("editor-scope:"+grammar["language"], lambda v=value,g=grammar: v["scopeName"] == g["scopeName"], True)
keyword = json.loads((editor / "cclng.tmLanguage.json").read_text(encoding="utf-8"))["patterns"][3]["match"]
expect("bilingual-keyword-pattern", lambda: bool(re.fullmatch(keyword,"函数")) and bool(re.fullmatch(keyword,"fn")), True)
candidate_count = len(cases)

exe = ROOT / "target/debug/ccl.exe"
if not exe.exists():
    raise SystemExit("Build S0 first: tools/cargo.ps1 build --locked")


def observe(name, args, expected_exit=0, classification="compatibility-only"):
    r = subprocess.run([str(v) for v in args], cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace", timeout=30)
    (LOGS / f"{name}.stdout.log").write_text(r.stdout, encoding="utf-8")
    (LOGS / f"{name}.stderr.log").write_text(r.stderr, encoding="utf-8")
    item = dict(name=name, command=[str(v) for v in args], exit_code=r.returncode, expected_observation_exit=expected_exit,
                observation_verified=r.returncode == expected_exit, classification=classification,
                stdout=f"docs/evidence/d13/logs/{name}.stdout.log", stderr=f"docs/evidence/d13/logs/{name}.stderr.log")
    observations.append(item)
    return r


projections = []
for name, locale_id in [("statistics.cclng","en"),("数组统计.cclng","zh-CN")]:
    file = EXPERIMENT / "fixtures" / name
    observe("check-"+locale_id, [exe,"check",file,"--locale",locale_id,"--json"])
    result = observe("run-"+locale_id, [exe,"run",file,"--locale",locale_id,"--json"])
    outcome = json.loads(result.stdout)
    expect("compat-output:"+locale_id, lambda o=outcome: o["output"], ["5050","2550","100"])
    result = observe("canonical-"+locale_id, [exe,"emit-ir",file,"--locale",locale_id,"--canonical"])
    projections.append(json.loads(result.stdout))
expect("compat-core-ir-equivalence", lambda: projections[0] == projections[1], True)
source = WORK / "中文 文件.cclng"
source.write_bytes(b"fn main():\n    print(7)\n")
observe("unicode-name-english-body", [exe,"run",source,"--locale","en","--json"])
shell = Path("C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe")
if shell.exists():
    observe("powershell-unicode-path", [shell,"-NoProfile","-File",ROOT/"tools/ccl.ps1","run",source,"--locale","en","--json"])
unknown = WORK / "unknown.txt"
unknown.write_bytes(source.read_bytes())
observe("gap-unknown-extension-accepted", [exe,"check",unknown,"--locale","en","--json"], classification="production-gap")
observe("gap-missing-locale-defaults-english", [exe,"check",source,"--json"], classification="production-gap")
observe("gap-file-directive-ignored", [exe,"check",EXPERIMENT/"fixtures/数组统计.cclng","--json"], 1, "production-gap")
ir = observe("export-full-ir", [exe,"emit-ir",source,"--locale","en"])
ir_path = WORK / "类型化.ccir"
ir_path.write_bytes(ir.stdout.encode())
observe("inspect-ccir", [exe,"check-ir",ir_path,"--json"])
observe("gap-ccir-routed-to-source-parser", [exe,"run",ir_path,"--json"], 1, "production-gap")
source_with_ir_suffix = WORK / "source-content.ccir"
source_with_ir_suffix.write_bytes(source.read_bytes())
observe("gap-ccir-source-content-executes", [exe,"run",source_with_ir_suffix,"--json"], 0, "production-gap")
ir_with_source_suffix = WORK / "ir-content.cclng"
ir_with_source_suffix.write_bytes(ir_path.read_bytes())
observe("gap-cclng-accepted-by-check-ir", [exe,"check-ir",ir_with_source_suffix,"--json"], 0, "production-gap")
project_source = WORK / "project-default.cclng"
project_source.write_bytes((ROOT / "examples/zh-CN/statistics.ccl").read_bytes())
(WORK / "ccl.toml").write_bytes(manifest)
observe("gap-project-default-ignored", [exe,"check",project_source,"--json"], 1, "production-gap")
bom_path = WORK / "bom.cclng"
bom_path.write_bytes(bom+source.read_bytes())
observe("gap-production-bom", [exe,"check",bom_path,"--locale","zh-CN","--json"], 1, "production-gap")
observe("gap-emit-output-option", [exe,"emit-ir",source,"--locale","en","--output",WORK/"output.ccir"], 2, "production-gap")

passed = all(c["passed"] for c in cases) and all(o["observation_verified"] for o in observations)
report = dict(client_date="2026-12-03", scope="candidate policy + unchanged S0 observations, not production D13 integration",
              harness_passed=passed, candidate_policy_cases=cases[:candidate_count],
              production_assertions=cases[candidate_count:], assertion_count=len(cases), production_observations=observations,
              d13_ready_for_acceptance=False, decision_status="Recommended baseline", unicode_database_version=unicodedata.unidata_version,
              editor_validation="JSON, associations and representative regex checks only; no VS Code/Oniguruma/LSP execution",
              full_confusable_profile_implemented=False, manifest_lock_integration_implemented=False,
              fixtures_are_not_resolver_outputs=True,
              compiler_source_changed=False,
              tested_s0_binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),
              candidate_policy_sha256=hashlib.sha256((EXPERIMENT/"policy_probe.py").read_bytes()).hexdigest(),
              editor_manifest_sha256=hashlib.sha256((editor/"package.json").read_bytes()).hexdigest())
(OUT / "policy-probe.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps(dict(harness_passed=passed, candidate_cases=candidate_count,
                     production_assertions=len(cases)-candidate_count, assertion_count=len(cases), observations=len(observations),
                     production_gaps=sum(o["classification"] == "production-gap" for o in observations),
                     failures=[c for c in cases if not c["passed"]], d13_ready_for_acceptance=False),ensure_ascii=False,indent=2))
raise SystemExit(0 if passed else 1)
