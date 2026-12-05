use ccl::{
    bound_input::{BoundInput, MAX_INPUT_BYTES, MAX_INPUT_ELEMENTS},
    compile,
    diagnostic::Span,
    interpreter::{Limits, execute_with_input},
    ir,
};
use std::{
    fs,
    io::Write,
    path::PathBuf,
    sync::atomic::{AtomicU64, Ordering},
    time::{SystemTime, UNIX_EPOCH},
};

fn data(bytes: &[u8]) -> PathBuf {
    static NEXT: AtomicU64 = AtomicU64::new(0);
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("target/bound-input-rust");
    fs::create_dir_all(&root).unwrap();
    let path = root.join(format!(
        "整数 数据-{}-{}-{}.txt",
        std::process::id(),
        NEXT.fetch_add(1, Ordering::Relaxed),
        SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos()
    ));
    let mut file = fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(&path)
        .unwrap();
    file.write_all(bytes).unwrap();
    path
}
fn run(bytes: &[u8], source: &str, limits: Limits) -> ccl::interpreter::Outcome {
    execute_with_input(&compile(source, "en").unwrap(), limits, Some(data(bytes)))
}
const READ: &str =
    "fn main():\n    let data = read_ints()\n    print(sum(data))\n    print(len(data))\n";

#[test]
fn actual_bilingual_program_and_ir_are_equivalent() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("examples/bound-input");
    let zh = compile(
        &fs::read_to_string(root.join("statistics-zh.cclng")).unwrap(),
        "zh-CN",
    )
    .unwrap();
    let en = compile(
        &fs::read_to_string(root.join("statistics-en.cclng")).unwrap(),
        "en",
    )
    .unwrap();
    assert_eq!(ir::canonical(&zh), ir::canonical(&en));
    assert_eq!(en.registry_version, ir::INPUT_REGISTRY);
    for program in [zh, en] {
        let out = execute_with_input(&program, Limits::default(), Some(root.join("numbers.txt")));
        assert!(out.fault.is_none());
        assert_eq!(out.output, ["6", "44", "-5", "20", "2"]);
        assert_eq!(out.stats.explicit_copy_elements, 0);
        assert_eq!(out.stats.live_buffers, 0);
    }
}

#[test]
fn signs_bom_crlf_and_i64_boundaries() {
    let out = run(
        b"\xef\xbb\xbf \t-9223372036854775808\t\r\n+9223372036854775807\r\n-0\r\n",
        READ,
        Limits::default(),
    );
    assert!(out.fault.is_none());
    assert_eq!(out.output, ["-1", "3"]);
    assert_eq!(out.stats.live_bytes, 0);
}

#[test]
fn malformed_data_has_own_line_not_source_line_and_no_partial_array() {
    for (bytes, code, line) in [
        (&b"1\n\xff\n"[..], "E_INPUT_ENCODING", Some(2)),
        (&b"1\n\n2\n"[..], "E_INPUT_LINE", Some(2)),
        (&b"1\n1,000\n"[..], "E_INPUT_LINE", Some(2)),
        (&b"1\n2.0\n"[..], "E_INPUT_LINE", Some(2)),
        (&b"1\n#hi\n"[..], "E_INPUT_LINE", Some(2)),
        (&b"1\n9223372036854775808\n"[..], "E_INPUT_RANGE", Some(2)),
        (&b"1\n-9223372036854775809\n"[..], "E_INPUT_RANGE", Some(2)),
        (&b""[..], "E_INPUT_EMPTY", None),
        (&b"\xef\xbb\xbf"[..], "E_INPUT_EMPTY", None),
        (&b"1\r"[..], "E_INPUT_LINE", Some(1)),
    ] {
        let path = data(bytes);
        let out = execute_with_input(
            &compile(READ, "en").unwrap(),
            Limits::default(),
            Some(path.clone()),
        );
        let error = out.fault.unwrap_or_else(|| {
            panic!(
                "expected {code} for {bytes:?}, current fixture {:?}, path {path:?}, output {:?}",
                fs::read(&path),
                out.output
            )
        });
        assert_eq!(error.code, code);
        assert_eq!(error.input.as_ref().unwrap().line, line);
        assert_eq!(error.span.start, READ.find("read_ints()").unwrap());
        assert_eq!(out.stats.allocation_attempts, 0);
        assert_eq!(out.stats.live_buffers, 0);
        assert!(out.output.is_empty());
    }
}

#[test]
fn repeated_reads_are_owning_independent_arrays_without_clone() {
    let source = "fn main():\n    var a = read_ints()\n    let b = read_ints()\n    set(mut a, 0, 99)\n    print(sum(b))\n    print(sum(a))\n";
    let out = run(b"1\n2\n3\n", source, Limits::default());
    assert!(out.fault.is_none());
    assert_eq!(out.output, ["6", "104"]);
    assert_eq!(out.stats.allocations, 2);
    assert_eq!(out.stats.explicit_copy_elements, 0);
    assert_eq!(out.stats.live_buffers, 0);
}

#[test]
fn raw_snapshot_is_stable_within_one_execution_context() {
    let path = data(b"1\n2\n");
    let mut input = BoundInput::new(Some(path.clone()));
    let first = input.snapshot(Span::default()).unwrap();
    fs::write(&path, b"9\n").unwrap();
    let second = input.snapshot(Span::default()).unwrap();
    assert_eq!(&**first, b"1\n2\n");
    assert!(std::rc::Rc::ptr_eq(&first, &second));
    let mut another = BoundInput::new(Some(path));
    assert_eq!(&**another.snapshot(Span::default()).unwrap(), b"9\n");
}

#[test]
fn byte_and_element_limits_and_valid_maximum() {
    let out = run(&vec![b'0'; MAX_INPUT_BYTES + 1], READ, Limits::default());
    assert_eq!(out.fault.unwrap().code, "E_INPUT_BYTES");
    assert_eq!(out.stats.allocation_attempts, 0);
    let out = run(
        &b"0\n".repeat(MAX_INPUT_ELEMENTS + 1),
        READ,
        Limits::default(),
    );
    assert_eq!(out.fault.unwrap().code, "E_INPUT_ELEMENTS");
    assert_eq!(out.stats.allocation_attempts, 0);
    let out = run(&b"0\n".repeat(MAX_INPUT_ELEMENTS), READ, Limits::default());
    assert!(out.fault.is_none());
    assert_eq!(out.output, ["0", "10000"]);
}

#[test]
fn quota_allocation_and_step_faults_clean_all_owners() {
    for limits in [
        Limits {
            payload_bytes: 23,
            ..Limits::default()
        },
        Limits {
            fail_allocation: Some(1),
            ..Limits::default()
        },
    ] {
        let out = run(b"1\n2\n3\n", READ, limits);
        assert!(matches!(
            out.fault.as_ref().unwrap().code.as_str(),
            "E_QUOTA" | "E_ALLOC"
        ));
        assert_eq!(out.stats.allocations, 0);
        assert_eq!(out.stats.live_buffers, 0);
    }
    let source = "fn main():\n    let owner = [9]\n    let incoming = read_ints()\n    print(sum(incoming))\n";
    let full = run(b"1\n2\n", source, Limits::default());
    for steps in 0..=full.stats.steps + 1 {
        let out = run(
            b"1\n2\n",
            source,
            Limits {
                steps,
                ..Limits::default()
            },
        );
        assert_eq!(out.stats.live_buffers, 0);
        assert_eq!(out.stats.live_bytes, 0);
    }
}

#[test]
fn unbound_and_missing_input_fail_at_read_call() {
    let p = compile(READ, "en").unwrap();
    let out = execute_with_input(&p, Limits::default(), None);
    assert_eq!(out.fault.unwrap().code, "E_INPUT_UNBOUND");
    let path = data(b"1\n");
    fs::remove_file(&path).unwrap();
    let out = execute_with_input(&p, Limits::default(), Some(path));
    assert_eq!(out.fault.unwrap().code, "E_INPUT_IO");
}

#[test]
fn checked_sum_prefix_overflow_is_not_final_sum_or_data_parse_error() {
    let out = run(b"9223372036854775807\n1\n-1\n", READ, Limits::default());
    let error = out.fault.unwrap();
    assert_eq!(error.code, "E_OVERFLOW");
    assert!(error.input.is_none());
    assert!(out.output.is_empty());
    assert_eq!(out.stats.live_buffers, 0);
}

#[test]
fn host_input_ir_cannot_claim_legacy_registry_or_wrong_signature() {
    let mut p = compile(READ, "en").unwrap();
    p.registry_version = "s0-v1".into();
    assert_eq!(ir::verify(&p).unwrap_err().code, "E_IR");
    assert!(compile("fn main():\n    let a = read_ints(1)\n", "en").is_err());
    let old = compile("fn main():\n    print(1)\n", "en").unwrap();
    assert_eq!(old.registry_version, "s0-v1");
}

#[test]
fn input_binding_is_only_a_run_option_not_an_ir_input_path() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    for command in ["check", "emit-ir"] {
        let result = std::process::Command::new(env!("CARGO_BIN_EXE_ccl"))
            .args([
                command,
                "examples/bound-input/statistics-en.cclng",
                "--input",
                "missing.txt",
                "--json",
            ])
            .current_dir(&root)
            .output()
            .unwrap();
        let result: serde_json::Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(result["diagnostic"]["code"], "E_CLI");
    }
}
