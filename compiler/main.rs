use ccl::{
    compile,
    diagnostic::{Diagnostic, Span},
    files::{self, Failure},
    interpreter::{Limits, execute_with_input},
    ir,
};
use serde_json::json;
use std::{env, path::PathBuf, process};

struct Options {
    command: String,
    path: PathBuf,
    locale: Option<String>,
    project: Option<PathBuf>,
    no_project: bool,
    legacy_ir: bool,
    canonical: bool,
    output: Option<PathBuf>,
    limits: Limits,
    input: Option<PathBuf>,
}
fn options(args: &[String]) -> Result<Options, String> {
    if args.len() < 2 || !["check", "run", "emit-ir", "check-ir"].contains(&args[0].as_str()) {
        return Err("usage: ccl check|run|emit-ir|check-ir FILE [--input DATA (run only)] [--locale en|zh-CN] [--project PATH|--no-project] [--output FILE.ccir] [--json] [--canonical] [--legacy-ir] [--steps N] [--quota-bytes N] [--depth N] [--output-bytes N] [--fail-allocation N]".into());
    }
    let mut o = Options {
        command: args[0].clone(),
        path: args[1].clone().into(),
        locale: None,
        project: None,
        no_project: false,
        legacy_ir: false,
        canonical: false,
        output: None,
        limits: Limits::default(),
        input: None,
    };
    let mut seen = std::collections::BTreeSet::new();
    let mut i = 2;
    while i < args.len() {
        let flag = args[i].as_str();
        if !seen.insert(flag) {
            return Err(format!("duplicate option / 选项重复: {flag}"));
        }
        match flag {
            "--json" => {}
            "--canonical" => o.canonical = true,
            "--legacy-ir" => o.legacy_ir = true,
            "--no-project" => o.no_project = true,
            _ => {
                i += 1;
                let value = args
                    .get(i)
                    .ok_or_else(|| format!("missing option value / 选项缺值: {flag}"))?;
                match flag {
                    "--locale" => o.locale = Some(value.clone()),
                    "--project" => o.project = Some(value.into()),
                    "--output" => o.output = Some(value.into()),
                    "--input" => o.input = Some(value.into()),
                    "--steps" | "--quota-bytes" | "--depth" | "--output-bytes"
                    | "--fail-allocation" => {
                        let n = value.parse::<usize>().map_err(|_| {
                            format!("invalid numeric option / 数值选项无效: {flag}={value}")
                        })?;
                        match flag {
                            "--steps" => o.limits.steps = n as u64,
                            "--quota-bytes" => o.limits.payload_bytes = n,
                            "--depth" => o.limits.depth = n,
                            "--output-bytes" => o.limits.output_bytes = n,
                            "--fail-allocation" => o.limits.fail_allocation = Some(n),
                            _ => unreachable!(),
                        }
                    }
                    _ => return Err(format!("unknown option / 未知选项: {flag}")),
                }
            }
        }
        i += 1;
    }
    if o.project.is_some() && o.no_project {
        return Err("--project conflicts with --no-project / 项目选项冲突".into());
    }
    if o.input.is_some() && o.command != "run" {
        return Err("--input requires run / 输入绑定仅用于执行".into());
    }
    if o.output.is_some() && o.command != "emit-ir" {
        return Err("--output requires emit-ir / 此输出选项只用于IR导出".into());
    }
    if o.canonical && o.command != "emit-ir" {
        return Err("--canonical requires emit-ir".into());
    }
    if o.legacy_ir && o.command != "check-ir" {
        return Err("--legacy-ir requires check-ir".into());
    }
    if o.command == "check-ir" && (o.locale.is_some() || o.project.is_some() || o.no_project) {
        return Err("Core IR has no source locale selection / IR检查不使用源码语言配置".into());
    }
    Ok(o)
}
fn report(failure: &Failure, machine: bool) -> i32 {
    if machine {
        println!(
            "{}",
            json!({"status":"error","file":failure.path,"diagnostic":failure.diagnostic})
        );
    } else {
        eprintln!(
            "{}",
            failure
                .diagnostic
                .render(&failure.source, &failure.path.to_string_lossy())
        );
    }
    1
}
fn run() -> i32 {
    let args = env::args().skip(1).collect::<Vec<_>>();
    let machine = args.iter().any(|s| s == "--json");
    let o = match options(&args) {
        Ok(o) => o,
        Err(e) => {
            if machine {
                println!(
                    "{}",
                    json!({"status":"error","diagnostic":Diagnostic::new("E_CLI",e,Span::default())})
                );
            } else {
                eprintln!("{e}");
            }
            return 2;
        }
    };
    let kind = match files::validate_kind(&o.path, o.command == "check-ir", o.legacy_ir) {
        Ok(k) => k,
        Err(diagnostic) => {
            return report(
                &Failure {
                    diagnostic,
                    path: o.path.clone(),
                    source: String::new(),
                },
                machine,
            );
        }
    };
    let (program, source) = if o.command == "check-ir" {
        let source = match files::read_utf8(&o.path, files::IR_BYTES) {
            Ok(s) => s,
            Err(e) => return report(&e, machine),
        };
        let view = source.strip_prefix('\u{feff}').unwrap_or(&source);
        let result = serde_json::from_str::<ir::Program>(view)
            .map_err(|e| Diagnostic::new("E_IR", e.to_string(), Span::default()))
            .and_then(|p| {
                ir::verify(&p)?;
                Ok(p)
            });
        match result {
            Ok(p) => (p, source),
            Err(diagnostic) => {
                return report(
                    &Failure {
                        diagnostic,
                        path: o.path.clone(),
                        source,
                    },
                    machine,
                );
            }
        }
    } else {
        let input = match files::load_source(
            &o.path,
            kind,
            o.locale.as_deref(),
            o.project.as_deref(),
            o.no_project,
        ) {
            Ok(s) => s,
            Err(e) => return report(&e, machine),
        };
        if input.locale_origin == "legacy-default" {
            eprintln!(
                "legacy .ccl defaults to en; new .cclng requires locale / 旧后缀兼容默认英文，新源码请明确语言配置"
            );
        }
        match compile(&input.prepared, &input.locale) {
            Ok(p) => (p, input.original),
            Err(diagnostic) => {
                return report(
                    &Failure {
                        diagnostic,
                        path: o.path.clone(),
                        source: input.original,
                    },
                    machine,
                );
            }
        }
    };
    if o.command == "emit-ir" {
        let value = if o.canonical {
            ir::canonical(&program)
        } else {
            serde_json::to_value(&program).expect("IR serializable")
        };
        let text = serde_json::to_string_pretty(&value).expect("IR serializable") + "\n";
        if let Some(path) = o.output {
            if let Err(e) = files::write_ir(&path, text.as_bytes()) {
                return report(&e, machine);
            }
            if machine {
                println!(
                    "{}",
                    json!({"status":"ok","output":path,"canonical":o.canonical})
                );
            } else {
                println!("IR written / IR已写入: {}", path.display());
            }
        } else {
            print!("{text}");
        }
        return 0;
    }
    if o.command == "check" || o.command == "check-ir" {
        if machine {
            println!(
                "{}",
                json!({"status":"ok","schema":program.schema,"functions":program.functions.len()})
            );
        } else {
            println!(
                "OK: {} ({} functions)",
                program.schema,
                program.functions.len()
            );
        }
        return 0;
    }
    let outcome = execute_with_input(&program, o.limits, o.input);
    let code = i32::from(outcome.fault.is_some());
    if machine {
        println!(
            "{}",
            serde_json::to_string(&outcome).expect("outcome serializable")
        );
    } else {
        for line in &outcome.output {
            println!("{line}");
        }
        if let Some(e) = &outcome.fault {
            eprintln!("{}", e.render(&source, &o.path.to_string_lossy()));
        }
        eprintln!(
            "resources: live_buffers={}, live_bytes={}, explicit_copy_elements={}",
            outcome.stats.live_buffers,
            outcome.stats.live_bytes,
            outcome.stats.explicit_copy_elements
        );
    }
    code
}
fn main() {
    process::exit(run());
}
