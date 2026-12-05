//! Concrete regressions from U001's actual task difficulties; codes stay stable.
#[test]
fn read_only_call_guides_removal_of_consumption_at_the_call_site() {
    let e=ccl::compile("fn total(a: Array<I64>) -> I64:\n    return sum(a)\nfn main():\n    let data = [1,2,3]\n    print(total(take data))\n","en").unwrap_err();
    assert_eq!(e.code, "E_CALL_MODE");
    assert!(e.message.contains("去掉调用处的‘消费’"));
}
#[test]
fn inconsistent_indent_reports_actual_and_nearby_columns() {
    let e = ccl::compile("fn main():\n    print(1)\n  print(2)\n", "en").unwrap_err();
    assert_eq!(e.code, "E_INDENT");
    assert!(e.message.contains("2个空格"));
    assert!(e.message.contains("4个空格"));
}
#[test]
fn multiple_array_values_have_actionable_s0_guidance() {
    let e = ccl::compile("fn main():\n    let a = [2,4,6],[2,4,6],[1,1,1]\n", "en").unwrap_err();
    assert_eq!(e.code, "E_PARSE");
    assert!(e.message.contains("多次输出请另起行"));
}
