use ccl::{
    compile,
    diagnostic::Span,
    interpreter::{Limits, execute},
    syntax::{self, Expr, ExprKind, Stmt, StmtKind},
};

#[test]
fn left_spines_are_rejected_before_recursive_lowering_or_drop() {
    for n in [1000, 10000, 30000] {
        let source = format!("fn main():\n    print({})\n", vec!["1"; n].join(" + "));
        assert_eq!(compile(&source, "en").unwrap_err().code, "E_AST_DEPTH");
    }
}
#[test]
fn semantic_entry_independently_checks_manually_built_ast() {
    let mut e = Expr {
        kind: ExprKind::Int(1),
        span: Span::default(),
    };
    for _ in 0..70 {
        e = Expr {
            kind: ExprKind::Group(Box::new(e)),
            span: Span::default(),
        };
    }
    let ast = syntax::Ast {
        functions: vec![syntax::Function {
            name: "main".into(),
            params: vec![],
            result: ccl::ir::Type::Unit,
            body: vec![Stmt {
                kind: StmtKind::Expr(e),
                span: Span::default(),
            }],
            span: Span::default(),
        }],
    };
    assert_eq!(
        ccl::semantic::lower(&ast, &syntax::Registry::load("en").unwrap())
            .unwrap_err()
            .code,
        "E_AST_DEPTH"
    );
}
#[test]
fn structural_limit_does_not_change_order_or_reject_flat_arrays() {
    let p = compile(
        &format!(
            "fn main():\n    let a = [{}]\n    print(sum(a))\n",
            vec!["1"; 10000].join(",")
        ),
        "en",
    )
    .unwrap();
    let o = execute(&p, Limits::default());
    assert_eq!(o.output, vec!["10000"]);
    assert!(o.fault.is_none());
    let p = compile("fn main():\n    print(9223372036854775807 + 1 - 1)\n", "en").unwrap();
    assert_eq!(
        execute(&p, Limits::default()).fault.unwrap().code,
        "E_OVERFLOW"
    );
}
#[test]
fn call_budget_cannot_disable_host_stack_protection() {
    let p = compile(
        "fn recur(n: I64) -> I64:\n    return recur(n + 1)\nfn main():\n    print(recur(0))\n",
        "en",
    )
    .unwrap();
    let o = execute(
        &p,
        Limits {
            depth: 100000,
            ..Limits::default()
        },
    );
    assert_eq!(o.fault.unwrap().code, "E_LIMIT_CONFIG");
    assert_eq!(o.stats.live_bytes, 0);
    let o = execute(&p, Limits::default());
    assert_eq!(o.fault.unwrap().code, "E_DEPTH");
    assert_eq!(o.stats.live_buffers, 0);
}
