use crate::diagnostic::{Diagnostic, Span};
use crate::ir::{
    self, Block, Instruction, Literal, Mode, Op, Program, Register, Slot, Target, Terminator, Type,
};
use crate::syntax::{self, Expr, ExprKind, Registry, Stmt, StmtKind};
use std::collections::BTreeMap;

#[derive(Clone)]
struct Signature {
    params: Vec<(Type, Mode)>,
    result: Type,
}
#[derive(Clone, PartialEq, Eq)]
struct Variable {
    slot: usize,
    live: bool,
}
#[derive(Clone, Default)]
struct Borrow {
    readers: usize,
    writer: bool,
}

pub fn lower(ast: &syntax::Ast, registry: &Registry) -> Result<Program, Diagnostic> {
    syntax::validate_ast(ast)?;
    let mut names = BTreeMap::new();
    let mut signatures = vec![];
    for (i, f) in ast.functions.iter().enumerate() {
        if names.insert(f.name.clone(), i).is_some() {
            return Err(err("E_NAME", "duplicate function / 函数名重复", f.span));
        }
        if registry.aliases.contains_key(&f.name)
            || (f.name != "main" && registry.keywords.values().any(|v| v == &f.name))
        {
            return Err(err(
                "E_NAME",
                "function conflicts with reserved name / 函数名与保留名称冲突",
                f.span,
            ));
        }
        signatures.push(Signature {
            params: f.params.iter().map(|p| (p.ty, p.mode)).collect(),
            result: f.result,
        });
    }
    let entry = *names
        .get("main")
        .ok_or_else(|| err("E_ENTRY", "define main / 请定义主程序", Span::default()))?;
    if !signatures[entry].params.is_empty() || signatures[entry].result != Type::Unit {
        return Err(err(
            "E_ENTRY",
            "entry must be () -> Unit / 主程序不能有参数或返回非空类型",
            ast.functions[entry].span,
        ));
    }
    let mut functions = vec![];
    for f in &ast.functions {
        let mut c = Checker {
            f: ir::Function {
                display: f.name.clone(),
                params: vec![],
                result: f.result,
                slots: vec![],
                registers: vec![],
                blocks: vec![Block {
                    instructions: vec![],
                    terminator: None,
                }],
                fault_cleanup: "reverse_resource_creation".into(),
            },
            current: 0,
            env: BTreeMap::new(),
            scopes: vec![vec![]],
            active: BTreeMap::new(),
            registry,
            names: &names,
            signatures: &signatures,
        };
        for p in &f.params {
            let slot = c.define(&p.name, p.ty, p.mode, p.mode == Mode::Mut, p.span)?;
            c.f.params.push(slot);
        }
        let terminated = c.body(&f.body)?;
        if !terminated {
            if f.result != Type::Unit {
                return Err(err(
                    "E_RETURN",
                    "not all paths return a value / 存在未返回值的路径",
                    f.span,
                ));
            }
            c.term(Terminator::Return(None));
        }
        functions.push(c.f);
    }
    let has_input = functions.iter().any(|f| f.blocks.iter().any(|b| b.instructions.iter().any(|i| matches!(&i.op, Op::Call { target: Target::Builtin(id), .. } if id == "core.input.read_i64"))));
    Ok(Program {
        schema: ir::SCHEMA.into(),
        registry_version: if has_input {
            ir::INPUT_REGISTRY
        } else {
            "s0-v1"
        }
        .into(),
        entry,
        functions,
    })
}
fn err(code: &str, message: impl Into<String>, span: Span) -> Diagnostic {
    Diagnostic::new(code, message, span)
}
struct Checker<'a> {
    f: ir::Function,
    current: usize,
    env: BTreeMap<String, Variable>,
    scopes: Vec<Vec<String>>,
    active: BTreeMap<usize, Borrow>,
    registry: &'a Registry,
    names: &'a BTreeMap<String, usize>,
    signatures: &'a [Signature],
}
impl Checker<'_> {
    fn register(&mut self, ty: Type, mode: Mode) -> usize {
        let id = self.f.registers.len();
        self.f.registers.push(Register { ty, mode });
        id
    }
    fn emit(&mut self, op: Op, span: Span) {
        self.f.blocks[self.current]
            .instructions
            .push(Instruction { op, span });
    }
    fn term(&mut self, t: Terminator) {
        self.f.blocks[self.current].terminator = Some(t);
    }
    fn block(&mut self) -> usize {
        let b = self.f.blocks.len();
        self.f.blocks.push(Block {
            instructions: vec![],
            terminator: None,
        });
        b
    }
    fn ty(&self, r: usize) -> Type {
        self.f.registers[r].ty
    }
    fn expect(&self, r: usize, ty: Type, span: Span) -> Result<(), Diagnostic> {
        if self.ty(r) == ty {
            Ok(())
        } else {
            Err(err(
                "E_TYPE",
                format!("expected {ty:?}, got {:?} / 类型不匹配", self.ty(r)),
                span,
            ))
        }
    }
    fn constant(&mut self, l: Literal, ty: Type, span: Span) -> usize {
        let dst = self.register(ty, Mode::Copy);
        self.emit(Op::Constant { dst, value: l }, span);
        dst
    }
    fn define(
        &mut self,
        name: &str,
        ty: Type,
        mode: Mode,
        mutable: bool,
        span: Span,
    ) -> Result<usize, Diagnostic> {
        if self.env.contains_key(name)
            || self.registry.aliases.contains_key(name)
            || self.registry.keywords.values().any(|k| k == name)
        {
            return Err(err(
                "E_NAME",
                format!("duplicate/reserved name '{name}' / 名称重复或被保留"),
                span,
            ));
        }
        let slot = self.f.slots.len();
        self.f.slots.push(Slot {
            display: name.into(),
            ty,
            mode,
            mutable,
        });
        self.env.insert(name.into(), Variable { slot, live: true });
        self.scopes.last_mut().unwrap().push(name.into());
        Ok(slot)
    }
    fn lookup(&self, name: &str, span: Span) -> Result<Variable, Diagnostic> {
        self.env.get(name).cloned().ok_or_else(|| {
            err(
                "E_NAME",
                format!("unknown name '{name}' / 未找到名称"),
                span,
            )
        })
    }
    fn load(
        &mut self,
        name: &str,
        mode: Mode,
        explicit: bool,
        span: Span,
    ) -> Result<usize, Diagnostic> {
        let var = self.lookup(name, span)?;
        let slot = self.f.slots[var.slot].clone();
        if !var.live {
            return Err(err(
                "E_MOVED",
                format!(
                    "'{name}' was consumed; read-only calls keep the original / 数据‘{name}’已通过‘消费’转交，原名字不能继续读取。若函数只读取数组，请同时去掉函数参数和调用处的‘消费’；确需独立副本时才显式复制"
                ),
                span,
            ));
        }
        let mode = if slot.ty != Type::ArrayI64 {
            if explicit {
                return Err(err(
                    "E_CALL_MODE",
                    "mut/take only apply to arrays / 标量按值复制",
                    span,
                ));
            }
            Mode::Copy
        } else {
            let b = self.active.get(&var.slot).cloned().unwrap_or_default();
            match mode {
                Mode::Take => {
                    if !explicit {
                        return Err(err(
                            "E_MOVE_EXPLICIT",
                            "use 'take data' to move, or clone(data) to copy / 移动请写消费，复制请显式调用复制",
                            span,
                        ));
                    }
                    if slot.mode != Mode::Take {
                        return Err(err(
                            "E_TAKE_BORROWED",
                            "cannot consume a borrowed parameter / 不能消费借用参数",
                            span,
                        ));
                    }
                    if b.writer || b.readers > 0 {
                        return Err(err(
                            "E_BORROW",
                            "cannot move borrowed data / 数据正被借用，不能消费",
                            span,
                        ));
                    }
                    self.env.get_mut(name).unwrap().live = false;
                }
                Mode::Mut => {
                    if !explicit || !slot.mutable {
                        return Err(err(
                            "E_MUTABILITY",
                            "use var and explicit mut argument / 原地修改需要可变绑定及显式可变参数",
                            span,
                        ));
                    }
                    if b.writer || b.readers > 0 {
                        return Err(err(
                            "E_BORROW",
                            "overlapping read/write or write/write arguments / 调用参数借用冲突；先计算读取结果",
                            span,
                        ));
                    }
                    self.active.entry(var.slot).or_default().writer = true;
                }
                Mode::Read | Mode::Copy => {
                    if b.writer {
                        return Err(err(
                            "E_BORROW",
                            "read overlaps an active mutable argument / 读取与已有可变参数冲突；先计算读取结果",
                            span,
                        ));
                    }
                    self.active.entry(var.slot).or_default().readers += 1;
                }
            }
            if mode == Mode::Copy { Mode::Read } else { mode }
        };
        let dst = self.register(slot.ty, mode);
        self.emit(
            Op::Load {
                dst,
                slot: var.slot,
                mode,
            },
            span,
        );
        Ok(dst)
    }
    fn expr(&mut self, e: &Expr, want: Mode) -> Result<usize, Diagnostic> {
        if let ExprKind::Group(inner) = &e.kind {
            return self.expr(inner, want);
        }
        if want == Mode::Mut && !matches!(e.kind, ExprKind::Access(Mode::Mut, _)) {
            return Err(err(
                "E_CALL_MODE",
                "mutable parameter requires mut data / 此函数要修改数组，请在调用处给数组加‘可变’标记，例如 写入项(可变 数据, 索引, 新值)",
                e.span,
            ));
        }
        match &e.kind {
            ExprKind::Int(v) => Ok(self.constant(Literal::I64(*v), Type::I64, e.span)),
            ExprKind::Float(v) => {
                Ok(self.constant(Literal::F64Bits(v.to_bits()), Type::F64, e.span))
            }
            ExprKind::Bool(v) => Ok(self.constant(Literal::Bool(*v), Type::Bool, e.span)),
            ExprKind::Text(v) => Ok(self.constant(Literal::Text(v.clone()), Type::Text, e.span)),
            ExprKind::Name(n) => self.load(n, want, false, e.span),
            ExprKind::Group(inner) => self.expr(inner, want),
            ExprKind::Access(mode, n) => {
                if *mode != want {
                    let message = match (*mode, want) {
                        (Mode::Take, Mode::Read) => {
                            "read-only parameter: remove take at this call / 此参数只读取数组，请去掉调用处的‘消费’，原数据仍可继续使用"
                        }
                        (Mode::Mut, Mode::Read) => {
                            "read-only parameter: remove mut at this call / 此参数只读取数组，请去掉调用处的‘可变’"
                        }
                        _ => {
                            "argument marker differs from parameter mode / 调用标记与参数声明不一致，请检查函数参数和调用处的‘只读/可变/消费’"
                        }
                    };
                    return Err(err("E_CALL_MODE", message, e.span));
                }
                self.load(n, *mode, true, e.span)
            }
            ExprKind::Array(values) => {
                let mut items = vec![];
                for v in values {
                    let r = self.expr(v, Mode::Copy)?;
                    self.expect(r, Type::I64, v.span)?;
                    items.push(r);
                }
                let dst = self.register(Type::ArrayI64, Mode::Take);
                self.emit(Op::Array { dst, items }, e.span);
                Ok(dst)
            }
            ExprKind::Range(a, b) => {
                let start = self.expr(a, Mode::Copy)?;
                self.expect(start, Type::I64, a.span)?;
                let end = self.expr(b, Mode::Copy)?;
                self.expect(end, Type::I64, b.span)?;
                let dst = self.register(Type::ArrayI64, Mode::Take);
                self.emit(Op::Range { dst, start, end }, e.span);
                Ok(dst)
            }
            ExprKind::Index(a, index) => self.call(
                "core.array.get",
                None,
                &[(*a.clone()), (*index.clone())],
                e.span,
            ),
            ExprKind::Unary(op, value) => {
                let r = self.expr(value, Mode::Copy)?;
                let ty = self.ty(r);
                if !(op == "not" && ty == Type::Bool
                    || op == "-" && matches!(ty, Type::I64 | Type::F64))
                {
                    return Err(err(
                        "E_TYPE",
                        "invalid unary operand / 一元操作类型错误",
                        e.span,
                    ));
                }
                let dst = self.register(ty, Mode::Copy);
                self.emit(
                    Op::Unary {
                        dst,
                        operator: op.clone(),
                        value: r,
                    },
                    e.span,
                );
                Ok(dst)
            }
            ExprKind::Binary(op, a, b) if op == "and" || op == "or" => {
                let lhs = self.expr(a, Mode::Copy)?;
                self.expect(lhs, Type::Bool, a.span)?;
                let saved = self.env.clone();
                let rhs_block = self.block();
                let short_block = self.block();
                let join = self.block();
                let slot = self.f.slots.len();
                self.f.slots.push(Slot {
                    display: "$logic".into(),
                    ty: Type::Bool,
                    mode: Mode::Copy,
                    mutable: true,
                });
                let (yes, no) = if op == "and" {
                    (rhs_block, short_block)
                } else {
                    (short_block, rhs_block)
                };
                self.term(Terminator::Branch {
                    condition: lhs,
                    yes,
                    no,
                });
                self.current = rhs_block;
                let rhs = self.expr(b, Mode::Copy)?;
                self.expect(rhs, Type::Bool, b.span)?;
                self.emit(Op::Store { slot, src: rhs }, e.span);
                self.term(Terminator::Jump(join));
                let after = self.env.clone();
                self.env = saved.clone();
                self.current = short_block;
                let r = self.constant(Literal::Bool(op == "or"), Type::Bool, e.span);
                self.emit(Op::Store { slot, src: r }, e.span);
                self.term(Terminator::Jump(join));
                self.env = merge(&saved, &after);
                self.current = join;
                let dst = self.register(Type::Bool, Mode::Copy);
                self.emit(
                    Op::Load {
                        dst,
                        slot,
                        mode: Mode::Copy,
                    },
                    e.span,
                );
                Ok(dst)
            }
            ExprKind::Binary(op, a, b) => {
                let left = self.expr(a, Mode::Copy)?;
                let right = self.expr(b, Mode::Copy)?;
                let ty = self.ty(left);
                let compare = ["==", "!=", "<", "<=", ">", ">="].contains(&op.as_str());
                if ty != self.ty(right)
                    || !matches!(ty, Type::I64 | Type::F64 | Type::Bool)
                    || (ty == Type::Bool && !["==", "!="].contains(&op.as_str()))
                {
                    return Err(err(
                        "E_TYPE",
                        "incompatible operands; no implicit conversions / 操作数类型不兼容，没有隐式转换",
                        e.span,
                    ));
                }
                let result = if compare { Type::Bool } else { ty };
                let dst = self.register(result, Mode::Copy);
                self.emit(
                    Op::Binary {
                        dst,
                        operator: op.clone(),
                        left,
                        right,
                    },
                    e.span,
                );
                Ok(dst)
            }
            ExprKind::Call(name, args) => {
                if let Some(aliases) = self.registry.aliases.get(name) {
                    if aliases.len() != 1 {
                        return Err(err(
                            "E_ALIAS_AMBIGUOUS",
                            format!(
                                "alias '{name}' is ambiguous: {}; S0 does not select by type / 别名有歧义，S0 不按类型猜测",
                                aliases.join(", ")
                            ),
                            e.span,
                        ));
                    }
                    self.call(&aliases[0], None, args, e.span)
                } else if let Some(id) = self.names.get(name) {
                    self.call("", Some(*id), args, e.span)
                } else {
                    Err(err(
                        "E_NAME",
                        format!("unknown function '{name}' / 未找到函数"),
                        e.span,
                    ))
                }
            }
        }
    }
    fn call(
        &mut self,
        id: &str,
        user: Option<usize>,
        args: &[Expr],
        span: Span,
    ) -> Result<usize, Diagnostic> {
        let print = id == "core.io.print";
        let (params, result) = if let Some(u) = user {
            let s = &self.signatures[u];
            (s.params.clone(), s.result)
        } else {
            ir::builtin_signature(id, &[Type::Unit])
                .ok_or_else(|| err("E_CALL", "unsupported builtin / 内建函数尚未实现", span))?
        };
        if params.len() != args.len() {
            return Err(err(
                "E_ARGUMENTS",
                format!(
                    "expected {} arguments, got {} / 参数数量错误",
                    params.len(),
                    args.len()
                ),
                span,
            ));
        }
        let saved_borrows = self.active.clone();
        let mut registers = vec![];
        for (arg, (ty, mode)) in args.iter().zip(params) {
            let r = self.expr(arg, if print { Mode::Read } else { mode })?;
            if !print {
                self.expect(r, ty, arg.span)?;
            }
            registers.push(r);
        }
        let dst = self.register(result, ir::result_mode(result));
        self.emit(
            Op::Call {
                dst,
                target: user
                    .map(Target::User)
                    .unwrap_or_else(|| Target::Builtin(id.into())),
                args: registers,
            },
            span,
        );
        self.active = saved_borrows;
        Ok(dst)
    }
    fn body(&mut self, statements: &[Stmt]) -> Result<bool, Diagnostic> {
        self.scopes.push(vec![]);
        let mut terminal = false;
        for s in statements {
            if terminal {
                return Err(err(
                    "E_UNREACHABLE",
                    "statement after unconditional return / 返回后的语句不可达",
                    s.span,
                ));
            }
            terminal = self.statement(s)?;
        }
        let names = self.scopes.pop().unwrap();
        let mut slots = vec![];
        for n in names.iter().rev() {
            slots.push(self.env.remove(n).unwrap().slot);
        }
        if !terminal && !slots.is_empty() {
            self.emit(
                Op::Clear { slots },
                statements.last().map_or(Span::default(), |s| s.span),
            );
        }
        Ok(terminal)
    }
    fn statement(&mut self, s: &Stmt) -> Result<bool, Diagnostic> {
        match &s.kind {
            StmtKind::Bind {
                name,
                mutable,
                annotation,
                value,
            } => {
                let r = self.expr(value, Mode::Take)?;
                let ty = self.ty(r);
                if let Some(t) = annotation {
                    self.expect(r, *t, s.span)?;
                }
                let slot = self.define(name, ty, ir::result_mode(ty), *mutable, s.span)?;
                self.emit(Op::Store { slot, src: r }, s.span);
            }
            StmtKind::Assign(name, value) => {
                let v = self.lookup(name, s.span)?;
                let slot = self.f.slots[v.slot].clone();
                if !slot.mutable || (slot.ty == Type::ArrayI64 && slot.mode != Mode::Take) {
                    return Err(err(
                        "E_MUTABILITY",
                        "binding cannot be reassigned; use var or set(mut data,...) / 此绑定不能重新赋值",
                        s.span,
                    ));
                }
                let r = self.expr(value, Mode::Take)?;
                self.expect(r, slot.ty, s.span)?;
                self.emit(
                    Op::Store {
                        slot: v.slot,
                        src: r,
                    },
                    s.span,
                );
                self.env.get_mut(name).unwrap().live = true;
            }
            StmtKind::Expr(e) => {
                let r = self.expr(e, Mode::Take)?;
                self.emit(Op::Drop { reg: r }, s.span);
            }
            StmtKind::Return(e) => {
                let r = if let Some(e) = e {
                    let r = self.expr(e, Mode::Take)?;
                    self.expect(r, self.f.result, e.span)?;
                    Some(r)
                } else {
                    if self.f.result != Type::Unit {
                        return Err(err(
                            "E_RETURN",
                            "return value required / 需要返回值",
                            s.span,
                        ));
                    }
                    None
                };
                self.term(Terminator::Return(r));
                return Ok(true);
            }
            StmtKind::If { condition, yes, no } => {
                let r = self.expr(condition, Mode::Copy)?;
                self.expect(r, Type::Bool, condition.span)?;
                let saved = self.env.clone();
                let y = self.block();
                let n = self.block();
                let join = self.block();
                self.term(Terminator::Branch {
                    condition: r,
                    yes: y,
                    no: n,
                });
                self.current = y;
                let yt = self.body(yes)?;
                let ye = self.env.clone();
                if !yt {
                    self.term(Terminator::Jump(join));
                }
                self.env = saved;
                self.current = n;
                let nt = self.body(no)?;
                let ne = self.env.clone();
                if !nt {
                    self.term(Terminator::Jump(join));
                }
                self.current = join;
                if yt && nt {
                    self.term(Terminator::Unreachable);
                    return Ok(true);
                }
                self.env = if yt {
                    ne
                } else if nt {
                    ye
                } else {
                    merge(&ye, &ne)
                };
            }
            StmtKind::While { condition, body } => {
                let head_env = self.env.clone();
                let head = self.block();
                let run = self.block();
                let end = self.block();
                self.term(Terminator::Jump(head));
                self.current = head;
                let r = self.expr(condition, Mode::Copy)?;
                self.expect(r, Type::Bool, condition.span)?;
                let exit_env = self.env.clone();
                self.term(Terminator::Branch {
                    condition: r,
                    yes: run,
                    no: end,
                });
                self.current = run;
                let terminated = self.body(body)?;
                if !terminated {
                    if !same_liveness(&head_env, &self.env) {
                        return Err(err(
                            "E_LOOP_MOVE",
                            "loop must restore outer owned values before repeating / 循环下一次执行前必须恢复外层拥有值",
                            s.span,
                        ));
                    }
                    self.term(Terminator::Jump(head));
                }
                self.env = exit_env;
                self.current = end;
            }
            StmtKind::For {
                name,
                start,
                end,
                body,
            } => {
                let a = self.expr(start, Mode::Copy)?;
                self.expect(a, Type::I64, start.span)?;
                let b = self.expr(end, Mode::Copy)?;
                self.expect(b, Type::I64, end.span)?;
                self.scopes.push(vec![]);
                let slot = self.define(name, Type::I64, Mode::Copy, false, s.span)?;
                self.emit(Op::Store { slot, src: a }, s.span);
                let saved = self.env.clone();
                let head = self.block();
                let run = self.block();
                let done = self.block();
                self.term(Terminator::Jump(head));
                self.current = head;
                let i = self.load(name, Mode::Copy, false, s.span)?;
                let cond = self.register(Type::Bool, Mode::Copy);
                self.emit(
                    Op::Binary {
                        dst: cond,
                        operator: "<".into(),
                        left: i,
                        right: b,
                    },
                    s.span,
                );
                self.term(Terminator::Branch {
                    condition: cond,
                    yes: run,
                    no: done,
                });
                self.current = run;
                let terminal = self.body(body)?;
                if !terminal {
                    if !same_liveness(&saved, &self.env) {
                        return Err(err(
                            "E_LOOP_MOVE",
                            "loop consumes outer value without restoring it / 循环消费外层数据但未恢复",
                            s.span,
                        ));
                    }
                    let i = self.load(name, Mode::Copy, false, s.span)?;
                    let one = self.constant(Literal::I64(1), Type::I64, s.span);
                    let next = self.register(Type::I64, Mode::Copy);
                    self.emit(
                        Op::Binary {
                            dst: next,
                            operator: "+".into(),
                            left: i,
                            right: one,
                        },
                        s.span,
                    );
                    self.emit(Op::Store { slot, src: next }, s.span);
                    self.term(Terminator::Jump(head));
                }
                self.env = saved;
                self.env.remove(name);
                self.scopes.pop();
                self.current = done;
                self.emit(Op::Clear { slots: vec![slot] }, s.span);
            }
        }
        Ok(false)
    }
}
fn merge(
    a: &BTreeMap<String, Variable>,
    b: &BTreeMap<String, Variable>,
) -> BTreeMap<String, Variable> {
    a.iter()
        .map(|(n, v)| {
            let mut v = v.clone();
            v.live &= b.get(n).is_some_and(|r| r.live);
            (n.clone(), v)
        })
        .collect()
}
fn same_liveness(a: &BTreeMap<String, Variable>, b: &BTreeMap<String, Variable>) -> bool {
    a.iter()
        .all(|(n, v)| b.get(n).is_some_and(|r| r.live == v.live))
}
