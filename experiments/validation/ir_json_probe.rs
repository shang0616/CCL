//! Validation harness for the JSON library's recursive value parser.
//! NOT the typed CCL loader, IR verifier, or an external IR execution interface.
use ccl::{diagnostic::Diagnostic, diagnostic::Span, files};
use serde_json::json;
use std::{env, path::PathBuf, process};

fn main() {
    let path = PathBuf::from(env::args().nth(1).expect("input JSON path required"));
    let result = files::read_utf8(&path, files::IR_BYTES)
        .map_err(|e| e.diagnostic)
        .and_then(|s| {
            serde_json::from_str::<serde_json::Value>(&s)
                .map(|_| ())
                .map_err(|e| Diagnostic::new("E_IR", e.to_string(), Span::default()))
        });
    let diagnostic = result.err();
    println!(
        "{}",
        json!({"probe":"generic serde_json::Value; not CCL typed loader", "diagnostic":diagnostic})
    );
    process::exit(i32::from(diagnostic.is_some()));
}
