use ccl::{
    compile,
    diagnostic::{Diagnostic, Span},
    interpreter::{Limits, execute},
    ir,
};
use serde_json::json;
use std::{env, fs, process};

fn main() {
    process::exit(run());
}
fn run() -> i32 {
    let args = env::args().skip(1).collect::<Vec<_>>();
    if args.len() < 2 || !["check", "run", "emit-ir", "check-ir"].contains(&args[0].as_str()) {
        eprintln!(
            "usage: ccl check|run|emit-ir|check-ir FILE [--locale en|zh-CN] [--json] [--canonical] [--steps N] [--quota-bytes N] [--depth N] [--output-bytes N] [--fail-allocation N]"
        );
        return 2;
    }
    let command = &args[0];
    let path = &args[1];
    let mut locale = "en".to_string();
    let mut machine = false;
    let mut canonical = false;
    let mut limits = Limits::default();
    let mut i = 2;
    while i < args.len() {
        let flag = &args[i];
        if flag == "--json" {
            machine = true;
            i += 1;
            continue;
        }
        if flag == "--canonical" {
            canonical = true;
            i += 1;
            continue;
        }
        if i + 1 >= args.len() {
            eprintln!("missing option value / 选项缺值: {flag}");
            return 2;
        }
        let value = &args[i + 1];
        if flag == "--locale" {
            locale = value.clone();
        } else {
            let Ok(n) = value.parse::<usize>() else {
                eprintln!("invalid numeric option: {value}");
                return 2;
            };
            match flag.as_str() {
                "--steps" => limits.steps = n as u64,
                "--quota-bytes" => limits.payload_bytes = n,
                "--depth" => limits.depth = n,
                "--output-bytes" => limits.output_bytes = n,
                "--fail-allocation" => limits.fail_allocation = Some(n),
                _ => {
                    eprintln!("unknown option: {flag}");
                    return 2;
                }
            }
        }
        i += 2;
    }
    let source = match fs::read_to_string(path) {
        Ok(s) => s,
        Err(e) => {
            eprintln!("{path}: {e}");
            return 2;
        }
    };
    let result = if command == "check-ir" {
        serde_json::from_str::<ir::Program>(&source)
            .map_err(|e| Diagnostic::new("E_IR", e.to_string(), Span::default()))
            .and_then(|p| {
                ir::verify(&p)?;
                Ok(p)
            })
    } else {
        compile(&source, &locale)
    };
    let program = match result {
        Ok(p) => p,
        Err(e) => {
            if machine {
                println!("{}", json!({"status":"error","diagnostic":e}));
            } else {
                eprintln!("{}", e.render(&source, path));
            }
            return 1;
        }
    };
    if command == "emit-ir" {
        let value = if canonical {
            ir::canonical(&program)
        } else {
            serde_json::to_value(&program).unwrap()
        };
        println!("{}", serde_json::to_string_pretty(&value).unwrap());
        return 0;
    }
    if command == "check" || command == "check-ir" {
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
    let outcome = execute(&program, limits);
    let code = if outcome.fault.is_some() { 1 } else { 0 };
    if machine {
        println!("{}", serde_json::to_string(&outcome).unwrap());
    } else {
        for line in &outcome.output {
            println!("{line}");
        }
        if let Some(e) = &outcome.fault {
            eprintln!("{}", e.render(&source, path));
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
