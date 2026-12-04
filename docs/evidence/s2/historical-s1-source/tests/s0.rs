use ccl::{
    compile,
    interpreter::{Limits, Outcome, execute},
    ir,
};
use std::{fs, path::PathBuf};

fn example(locale: &str, name: &str) -> String {
    fs::read_to_string(
        PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("examples")
            .join(locale)
            .join(format!("{name}.ccl")),
    )
    .unwrap()
}
fn run(source: &str) -> Outcome {
    let p = compile(source, "en").unwrap_or_else(|e| panic!("{}", e.render(source, "test.ccl")));
    execute(&p, Limits::default())
}
fn output(source: &str, expected: &[&str]) {
    let o = run(source);
    assert!(o.fault.is_none(), "{:?}", o.fault);
    assert_eq!(o.output, expected);
    assert_eq!(o.stats.live_buffers, 0);
    assert_eq!(o.stats.live_bytes, 0);
}
fn reject(source: &str, code: &str) {
    let e = compile(source, "en").unwrap_err();
    assert_eq!(e.code, code, "{}", e.message);
}
fn fault(source: &str, code: &str) {
    let o = run(source);
    assert_eq!(o.fault.as_ref().unwrap().code, code);
    assert_eq!(o.stats.live_buffers, 0);
    assert_eq!(o.stats.live_bytes, 0);
}

#[test]
fn bilingual_samples_run_and_canonicalize() {
    for (name, expected) in [
        ("statistics", vec!["5050", "2550", "100"]),
        ("reuse", vec!["6", "12", "3"]),
        ("mutation", vec!["[2, 3, 4]", "9"]),
        ("new-data", vec!["[2, 4, 6]", "[1, 2, 3]", "6"]),
        ("consumption", vec!["6", "15", "9"]),
        ("repair", vec!["[3, 2, 3]"]),
        (
            "ranges",
            vec!["5050", "2550", "0", "0", "0", "0", "9223372036854775806"],
        ),
        ("gcd", vec!["6", "7"]),
        ("pipeline", vec!["[1, 3, 5, 7]", "12", "[0, 1, 2, 3]"]),
    ] {
        let en = compile(&example("en", name), "en").unwrap();
        let zh = compile(&example("zh-CN", name), "zh-CN").unwrap();
        assert_eq!(ir::canonical(&en), ir::canonical(&zh), "{name}");
        for p in [en, zh] {
            let o = execute(&p, Limits::default());
            assert!(o.fault.is_none(), "{name}: {:?}", o.fault);
            assert_eq!(o.output, expected, "{name}");
            assert_eq!(o.stats.live_buffers, 0);
        }
    }
}
#[test]
fn ranges_empty_reverse_and_half_open() {
    output(
        "fn main():\n    print(sum(1..100))\n    print(len(5..5))\n    print(len(8..2))\n    print(sum(-2..3))\n",
        &["4950", "0", "0", "0"],
    );
}
#[test]
fn range_even_boundary() {
    output(
        "fn main():\n    var total = 0\n    for i in 1..100:\n        if i % 2 == 0:\n            total = total + i\n    print(total)\n",
        &["2450"],
    );
}
#[test]
fn prime_count_is_nontrivial() {
    output(
        "fn prime(x: I64) -> Bool:\n    if x < 2:\n        return false\n    var divisor = 2\n    while divisor * divisor <= x:\n        if x % divisor == 0:\n            return false\n        divisor = divisor + 1\n    return true\n\nfn main():\n    var count = 0\n    for x in 0..101:\n        if prime(x):\n            count = count + 1\n    print(count)\n",
        &["25"],
    );
}
#[test]
fn readonly_does_not_copy_payload() {
    let o = run(&example("en", "reuse"));
    assert_eq!(o.stats.allocations, 1);
    assert_eq!(o.stats.explicit_copy_elements, 0);
    assert_eq!(o.stats.freed_buffers, 1);
}
#[test]
fn explicit_clone_preserves_original() {
    let s = "fn main():\n    let data = [1, 2]\n    var copy = clone(data)\n    set(mut copy, 0, 9)\n    print(data)\n    print(copy)\n";
    output(s, &["[1, 2]", "[9, 2]"]);
    let o = run(s);
    assert_eq!(o.stats.explicit_copy_elements, 2);
}
#[test]
fn implicit_deep_copy_is_rejected() {
    reject(
        "fn main():\n    let data = [1]\n    let other = data\n",
        "E_MOVE_EXPLICIT",
    );
}
#[test]
fn mutable_call_requires_marker() {
    reject(
        "fn change(mut data: Array<I64>):\n    set(mut data, 0, 1)\n\nfn main():\n    var data = [1]\n    change(data)\n",
        "E_CALL_MODE",
    );
}
#[test]
fn immutable_array_cannot_mutate() {
    reject(
        "fn main():\n    let data = [1]\n    set(mut data, 0, 2)\n",
        "E_MUTABILITY",
    );
}
#[test]
fn consuming_call_requires_explicit_take() {
    reject(
        "fn finish(take data: Array<I64>) -> I64:\n    return sum(data)\n\nfn main():\n    let data = [1]\n    print(finish(data))\n",
        "E_MOVE_EXPLICIT",
    );
}
#[test]
fn readonly_call_rejects_take_marker() {
    reject(
        "fn main():\n    let data = [1]\n    print(sum(take data))\n",
        "E_CALL_MODE",
    );
}
#[test]
fn borrowed_parameter_cannot_be_consumed() {
    reject(
        "fn identity(data: Array<I64>) -> Array<I64>:\n    return take data\n\nfn main():\n    print(0)\n",
        "E_TAKE_BORROWED",
    );
}
#[test]
fn returned_new_owned_array_can_mutate() {
    output(
        "fn copy(data: Array<I64>) -> Array<I64>:\n    return clone(data)\n\nfn main():\n    let data = [1]\n    var result = copy(data)\n    set(mut result, 0, 5)\n    print(sum(data))\n    print(sum(result))\n",
        &["1", "5"],
    );
}
#[test]
fn moved_value_is_unavailable() {
    reject(
        "fn main():\n    let data = [1]\n    let moved = take data\n    print(sum(data))\n",
        "E_MOVED",
    );
}
#[test]
fn moved_var_reinitializes() {
    output(&example("en", "consumption"), &["6", "15", "9"]);
}
#[test]
fn conditional_move_is_conservative() {
    reject(
        "fn main():\n    let data = [1]\n    if true:\n        let moved = take data\n    print(sum(data))\n",
        "E_MOVED",
    );
}
#[test]
fn loop_move_must_restore_outer_value() {
    reject(
        "fn main():\n    var data = [1]\n    for i in 0..2:\n        let moved = take data\n",
        "E_LOOP_MOVE",
    );
}
#[test]
fn loop_move_and_reassign_is_valid() {
    output(
        "fn main():\n    var data = [1]\n    for i in 0..2:\n        let moved = take data\n        print(sum(moved))\n        data = [i]\n    print(sum(data))\n",
        &["1", "0", "1"],
    );
}
#[test]
fn nested_readwrite_is_rejected() {
    reject(&example("en", "borrow-error"), "E_BORROW");
    reject(
        "fn change(mut data: Array<I64>) -> I64:\n    set(mut data, 0, 7)\n    return 1\n\nfn combine(data: Array<I64>, previous: I64) -> I64:\n    return sum(data) + previous\n\nfn main():\n    var data = [1]\n    print(combine(data, change(mut data)))\n",
        "E_BORROW",
    );
}
#[test]
fn overlapping_mut_arguments_are_rejected() {
    reject(
        "fn both(mut a: Array<I64>, mut b: Array<I64>):\n    print(0)\n\nfn main():\n    var data = [1]\n    both(mut data, mut data)\n",
        "E_BORROW",
    );
}
#[test]
fn index_keeps_base_read_borrow() {
    reject(
        "fn change(mut data: Array<I64>) -> I64:\n    set(mut data, 0, 7)\n    return 0\n\nfn main():\n    var data = [1]\n    print(data[change(mut data)])\n",
        "E_BORROW",
    );
}
#[test]
fn evaluation_order_is_left_to_right() {
    output(
        "fn mark(x: I64) -> I64:\n    print(x)\n    return x\n\nfn combine(a: I64, b: I64) -> I64:\n    return a * 10 + b\n\nfn main():\n    print(combine(mark(1), mark(2)))\n",
        &["1", "2", "12"],
    );
}
#[test]
fn scalar_and_boolean_precedence() {
    output(
        "fn main():\n    print(1 + 2 * 3)\n    print((1 + 2) * 3)\n    print((1 < 2) == true)\n    print(not false and true)\n",
        &["7", "9", "true", "true"],
    );
}
#[test]
fn short_circuit_skips_fault() {
    output(
        "fn main():\n    print(false and (1 / 0 == 0))\n    print(true or (1 / 0 == 0))\n",
        &["false", "true"],
    );
}
#[test]
fn same_symbol_aliases_do_not_merge_different_operations() {
    output(
        "fn main():\n    let data = [1, 2, 3]\n    print(len(data))\n    print(length(data))\n    print(sum(data))\n",
        &["3", "3", "6"],
    );
}
#[test]
fn ambiguous_alias_has_precise_location() {
    for locale in ["en", "zh-CN"] {
        let s = example(locale, "alias-error");
        let e = compile(&s, locale).unwrap_err();
        assert_eq!(e.code, "E_ALIAS_AMBIGUOUS");
        assert!(s[e.span.start..].starts_with(if locale == "en" { "process" } else { "处理" }));
        assert!(e.message.contains("map") && e.message.contains("filter"));
    }
}
#[test]
fn integer_faults_are_checked() {
    for expression in [
        "9223372036854775807 + 1",
        "-9223372036854775808 - 1",
        "9223372036854775807 * 2",
        "-(-9223372036854775808)",
        "-9223372036854775808 / -1",
        "-9223372036854775808 % -1",
    ] {
        fault(
            &format!("fn main():\n    print({expression})\n"),
            "E_OVERFLOW",
        );
    }
    fault("fn main():\n    print(1 / 0)\n", "E_DIV_ZERO");
}
#[test]
fn integer_negative_division_and_remainder() {
    output(
        "fn main():\n    print(-7 / 3)\n    print(-7 % 3)\n",
        &["-2", "-1"],
    );
}
#[test]
fn numeric_types_never_silently_convert() {
    reject("fn main():\n    print(1 + 2.0)\n", "E_TYPE");
    reject("fn main():\n    let data = [1, 2.0]\n", "E_TYPE");
    reject("fn main():\n    print(9223372036854775808)\n", "E_LITERAL");
}
#[test]
fn strict_float_rounding_and_order() {
    output(
        "fn main():\n    print((10000000000000000.0 + 1.0) - 10000000000000000.0)\n    print((1.0000000000000002 * 0.9999999999999998) - 1.0)\n    print(-0.0 * 1.0)\n    print(1.0 / 0.0)\n    let value = 0.0 / 0.0\n    print(value == value)\n    print(value != value)\n",
        &["0.0", "0.0", "-0.0", "inf", "false", "true"],
    );
}
#[test]
fn bounds_checked_for_reads_and_writes() {
    for statement in [
        "print(data[-1])",
        "print(data[1])",
        "set(mut data, -1, 0)",
        "set(mut data, 1, 0)",
    ] {
        fault(
            &format!("fn main():\n    var data = [1]\n    {statement}\n"),
            "E_BOUNDS",
        );
    }
}
#[test]
fn cross_call_fault_cleans_every_owner_in_reverse_order() {
    let o = run(&example("en", "fault"));
    assert_eq!(o.fault.as_ref().unwrap().code, "E_DIV_ZERO");
    assert_eq!(o.fault.as_ref().unwrap().trace.len(), 2);
    assert_eq!(o.stats.live_bytes, 0);
    let releases = o
        .stats
        .resource_events
        .iter()
        .filter(|s| s.starts_with("release:"))
        .cloned()
        .collect::<Vec<_>>();
    assert_eq!(releases, vec!["release:2", "release:1"]);
}
#[test]
fn completed_effects_are_not_rolled_back_on_fault() {
    let o = run(
        "fn change(mut data: Array<I64>) -> I64:\n    set(mut data, 0, 8)\n    print(data)\n    return 1 / 0\n\nfn main():\n    var data = [1]\n    print(3)\n    print(change(mut data))\n",
    );
    assert_eq!(o.output, vec!["3", "[8]"]);
    assert_eq!(o.fault.unwrap().code, "E_DIV_ZERO");
    assert_eq!(o.stats.live_buffers, 0);
}
#[test]
fn allocation_failure_injection_cleans_all_successful_allocations() {
    let p=compile("fn copy(data: Array<I64>) -> Array<I64>:\n    return clone(data)\n\nfn main():\n    let data = [1, 2]\n    let copy_data = copy(data)\n    print(sum(copy_data))\n","en").unwrap();
    for nth in 1..=2 {
        let o = execute(
            &p,
            Limits {
                fail_allocation: Some(nth),
                ..Limits::default()
            },
        );
        assert_eq!(o.fault.unwrap().code, "E_ALLOC");
        assert_eq!(o.stats.live_buffers, 0);
        assert_eq!(o.stats.allocations, o.stats.freed_buffers);
    }
}
#[test]
fn moved_argument_is_cleaned_when_later_argument_faults() {
    fault(
        "fn consume(take data: Array<I64>, x: I64):\n    print(x)\n\nfn main():\n    let data = [1]\n    consume(take data, 1 / 0)\n",
        "E_DIV_ZERO",
    );
}
#[test]
fn quota_is_distinct_from_detectable_allocation_failure() {
    let p = compile(
        "fn main():\n    let data = [1]\n    print(sum(data))\n",
        "en",
    )
    .unwrap();
    let o = execute(
        &p,
        Limits {
            payload_bytes: 7,
            ..Limits::default()
        },
    );
    assert_eq!(o.fault.unwrap().code, "E_QUOTA");
    assert_eq!(o.stats.allocations, 0);
    assert_eq!(o.stats.live_bytes, 0);
}
#[test]
fn steps_fault_during_construction_or_clone_does_not_leak() {
    let p = compile(
        "fn main():\n    let data = 0..30\n    let copy = clone(data)\n    print(sum(copy))\n",
        "en",
    )
    .unwrap();
    for steps in 0..110 {
        let o = execute(
            &p,
            Limits {
                steps,
                ..Limits::default()
            },
        );
        assert_eq!(o.stats.live_buffers, 0, "steps={steps}");
        assert_eq!(o.stats.allocations, o.stats.freed_buffers);
    }
}
#[test]
fn consuming_recursion_depth_failure_cleans_owner() {
    let p=compile("fn again(take data: Array<I64>):\n    again(take data)\n\nfn main():\n    let data = [1]\n    again(take data)\n","en").unwrap();
    let o = execute(
        &p,
        Limits {
            depth: 8,
            ..Limits::default()
        },
    );
    assert_eq!(o.fault.unwrap().code, "E_DEPTH");
    assert_eq!(o.stats.live_buffers, 0);
}
#[test]
fn output_budget_fault_is_controlled() {
    let p = compile(
        "fn main():\n    let data = [1, 2, 3]\n    print(data)\n",
        "en",
    )
    .unwrap();
    let o = execute(
        &p,
        Limits {
            output_bytes: 3,
            ..Limits::default()
        },
    );
    assert_eq!(o.fault.unwrap().code, "E_OUTPUT");
    assert_eq!(o.stats.live_buffers, 0);
}
#[test]
fn ir_roundtrip_and_corruption_rejection() {
    let p = compile(&example("en", "statistics"), "en").unwrap();
    let text = serde_json::to_string(&p).unwrap();
    let again: ir::Program = serde_json::from_str(&text).unwrap();
    ir::verify(&again).unwrap();
    assert_eq!(ir::canonical(&p), ir::canonical(&again));
    let mut wrong = p.clone();
    wrong.schema = "future".into();
    assert_eq!(ir::verify(&wrong).unwrap_err().code, "E_IR");
    let mut wrong = p.clone();
    wrong.functions[0].registers[0].ty = ir::Type::ArrayI64;
    assert!(ir::verify(&wrong).is_err());
    let mut value = serde_json::to_value(&p).unwrap();
    value["unknown"] = true.into();
    assert!(serde_json::from_value::<ir::Program>(value).is_err());
}
#[test]
fn ir_unknown_opcode_is_rejected() {
    let p = compile("fn main():\n    print(1)\n", "en").unwrap();
    let s = serde_json::to_string(&p)
        .unwrap()
        .replace("Constant", "InventedCognitionOp");
    assert!(serde_json::from_str::<ir::Program>(&s).is_err());
}
#[test]
fn unicode_nfc_conflicts_are_detected() {
    reject(
        "fn main():\n    let café = 1\n    let cafe\u{301} = 2\n",
        "E_NAME",
    );
}
#[test]
fn invalid_indentation_fullwidth_and_missing_return() {
    reject("fn main():\n\tprint(1)\n", "E_INDENT");
    reject("fn main():\n    print（1）\n", "E_CHARACTER");
    reject(
        "fn value(x: I64) -> I64:\n    if x > 0:\n        return x\n\nfn main():\n    print(1)\n",
        "E_RETURN",
    );
}
#[test]
fn crlf_and_unterminated_final_line() {
    output("fn main():\r\n    print(7)", &["7"]);
}
#[test]
fn parser_depth_limit_is_controlled() {
    let s = format!(
        "fn main():\n    print({}1{})\n",
        "(".repeat(200),
        ")".repeat(200)
    );
    reject(&s, "E_PARSE");
}
#[test]
fn deterministic_malformed_corpus_never_panics() {
    let chars = [
        'a', '函', '0', '(', ')', '[', ']', '\n', ' ', ':', '\t', '-', '\u{202e}',
    ];
    let mut state = 17u64;
    for _ in 0..200 {
        let mut s = String::from("fn main():\n    ");
        for _ in 0..100 {
            state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
            s.push(chars[(state >> 32) as usize % chars.len()]);
        }
        assert!(std::panic::catch_unwind(|| compile(&s, "en")).is_ok());
    }
}

#[test]
fn malformed_callee_parameter_is_rejected_without_panic() {
    let mut p = compile(
        "fn main():\n    helper(1)\n\nfn helper(x: I64):\n    print(x)\n",
        "en",
    )
    .unwrap();
    p.functions[1].params[0] = usize::MAX;
    assert!(
        std::panic::catch_unwind(|| ir::verify(&p))
            .unwrap()
            .is_err()
    );
}
#[test]
fn numeric_separator_rules_are_explicit() {
    output("fn main():\n    print(1_000)\n", &["1000"]);
    for literal in ["1__0", "1_", "1_e2"] {
        reject(&format!("fn main():\n    print({literal})\n"), "E_LITERAL");
    }
}
#[test]
fn empty_i64_arrays_and_grouped_mut_arguments() {
    output(
        "fn main():\n    let empty = []\n    print(sum(empty))\n    print(len(empty))\n    var data = [1]\n    set((mut data), 0, 7)\n    print(data)\n",
        &["0", "0", "[7]"],
    );
}
