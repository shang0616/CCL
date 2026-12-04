use crate::diagnostic::{Diagnostic, Span};
use serde::{Deserialize, Serialize};
use std::collections::BTreeSet;

pub const SCHEMA: &str = "ccl.core.s0.v1";
pub const INPUT_REGISTRY: &str = "s0-bound-input-v1";
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Type {
    I64,
    F64,
    Bool,
    Unit,
    Text,
    ArrayI64,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Mode {
    Copy,
    Read,
    Mut,
    Take,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Program {
    pub schema: String,
    pub registry_version: String,
    pub entry: usize,
    pub functions: Vec<Function>,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Function {
    pub display: String,
    pub params: Vec<usize>,
    pub result: Type,
    pub slots: Vec<Slot>,
    pub registers: Vec<Register>,
    pub blocks: Vec<Block>,
    pub fault_cleanup: String,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Slot {
    pub display: String,
    pub ty: Type,
    pub mode: Mode,
    pub mutable: bool,
}
#[derive(Clone, Copy, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Register {
    pub ty: Type,
    pub mode: Mode,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Block {
    pub instructions: Vec<Instruction>,
    pub terminator: Option<Terminator>,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Instruction {
    pub op: Op,
    pub span: Span,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub enum Literal {
    I64(i64),
    F64Bits(u64),
    Bool(bool),
    Text(String),
    Unit,
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub enum Target {
    User(usize),
    Builtin(String),
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub enum Op {
    Constant {
        dst: usize,
        value: Literal,
    },
    Load {
        dst: usize,
        slot: usize,
        mode: Mode,
    },
    Store {
        slot: usize,
        src: usize,
    },
    Array {
        dst: usize,
        items: Vec<usize>,
    },
    Range {
        dst: usize,
        start: usize,
        end: usize,
    },
    Unary {
        dst: usize,
        operator: String,
        value: usize,
    },
    Binary {
        dst: usize,
        operator: String,
        left: usize,
        right: usize,
    },
    Call {
        dst: usize,
        target: Target,
        args: Vec<usize>,
    },
    Drop {
        reg: usize,
    },
    Clear {
        slots: Vec<usize>,
    },
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub enum Terminator {
    Jump(usize),
    Branch {
        condition: usize,
        yes: usize,
        no: usize,
    },
    Return(Option<usize>),
    Unreachable,
}

pub fn builtin_signature(id: &str, types: &[Type]) -> Option<(Vec<(Type, Mode)>, Type)> {
    use Mode::*;
    use Type::*;
    Some(match id {
        "core.input.read_i64" => (vec![], ArrayI64),
        "core.array.len" | "core.array.sum" => (vec![(ArrayI64, Read)], I64),
        "core.array.get" => (vec![(ArrayI64, Read), (I64, Copy)], I64),
        "core.array.set" => (vec![(ArrayI64, Mut), (I64, Copy), (I64, Copy)], Unit),
        "core.array.clone" => (vec![(ArrayI64, Read)], ArrayI64),
        "core.io.print" if types.len() == 1 => (
            vec![(types[0], if types[0] == ArrayI64 { Read } else { Copy })],
            Unit,
        ),
        _ => return None,
    })
}
pub fn result_mode(ty: Type) -> Mode {
    if ty == Type::ArrayI64 {
        Mode::Take
    } else {
        Mode::Copy
    }
}

/// Structural/type/dominance validation. Ownership flow is additionally checked by
/// the source lowerer. External IR is inspectable but deliberately not executable.
pub fn verify(p: &Program) -> Result<(), Diagnostic> {
    let bad = |m: &str| Diagnostic::new("E_IR", m, Span::default());
    if p.schema != SCHEMA || !["s0-v1", INPUT_REGISTRY].contains(&p.registry_version.as_str()) {
        return Err(bad("unknown IR/registry version"));
    }
    if p.entry >= p.functions.len() {
        return Err(bad("invalid entry"));
    }
    if p.functions.len() > 256
        || p.functions
            .iter()
            .any(|f| f.blocks.len() > 4096 || f.slots.len() > 65536 || f.registers.len() > 65536)
    {
        return Err(bad("S0 IR size limit"));
    }
    if !p.functions[p.entry].params.is_empty() || p.functions[p.entry].result != Type::Unit {
        return Err(bad("entry must be () -> Unit"));
    }
    for f in &p.functions {
        if f.blocks.is_empty() || f.fault_cleanup != "reverse_resource_creation" {
            return Err(bad("missing blocks/cleanup contract"));
        }
        if f.slots.iter().any(|s| {
            (s.ty == Type::ArrayI64 && s.mode == Mode::Copy)
                || (s.ty != Type::ArrayI64 && s.mode != Mode::Copy)
        }) {
            return Err(bad("slot capability incompatible with type"));
        }
        if f.params.iter().any(|i| *i >= f.slots.len())
            || f.params.iter().copied().collect::<BTreeSet<_>>().len() != f.params.len()
        {
            return Err(bad("invalid parameters"));
        }
        let mut defs = vec![None; f.registers.len()];
        let mut preds = vec![vec![]; f.blocks.len()];
        let reg = |i: usize| {
            f.registers
                .get(i)
                .copied()
                .ok_or_else(|| bad("invalid register"))
        };
        let slot = |i: usize| f.slots.get(i).ok_or_else(|| bad("invalid slot"));
        for (b, block) in f.blocks.iter().enumerate() {
            for (pos, ins) in block.instructions.iter().enumerate() {
                let dst = match &ins.op {
                    Op::Constant { dst, .. }
                    | Op::Load { dst, .. }
                    | Op::Array { dst, .. }
                    | Op::Range { dst, .. }
                    | Op::Unary { dst, .. }
                    | Op::Binary { dst, .. }
                    | Op::Call { dst, .. } => Some(*dst),
                    _ => None,
                };
                if let Some(d) = dst {
                    reg(d)?;
                    if defs[d].replace((b, pos)).is_some() {
                        return Err(bad("register has multiple static definitions"));
                    }
                }
                match &ins.op {
                    Op::Constant { dst, value } => {
                        let ty = match value {
                            Literal::I64(_) => Type::I64,
                            Literal::F64Bits(_) => Type::F64,
                            Literal::Bool(_) => Type::Bool,
                            Literal::Text(_) => Type::Text,
                            Literal::Unit => Type::Unit,
                        };
                        if reg(*dst)?.ty != ty || reg(*dst)?.mode != Mode::Copy {
                            return Err(bad("constant type"));
                        }
                    }
                    Op::Load { dst, slot: s, mode } => {
                        let s = slot(*s)?;
                        let d = reg(*dst)?;
                        if d.ty != s.ty || d.mode != *mode {
                            return Err(bad("load type/mode"));
                        }
                        if s.ty == Type::ArrayI64 {
                            if *mode == Mode::Copy
                                || (*mode == Mode::Take && s.mode != Mode::Take)
                                || (*mode == Mode::Mut && !s.mutable)
                            {
                                return Err(bad("array load capability"));
                            }
                        } else if *mode != Mode::Copy {
                            return Err(bad("scalar load must copy"));
                        }
                    }
                    Op::Store { slot: s, src } => {
                        let s = slot(*s)?;
                        let r = reg(*src)?;
                        if s.ty != r.ty
                            || (s.ty == Type::ArrayI64
                                && (s.mode != Mode::Take || r.mode != Mode::Take))
                        {
                            return Err(bad("store needs matching owned value"));
                        }
                    }
                    Op::Array { dst, items } => {
                        if reg(*dst)?.ty != Type::ArrayI64
                            || reg(*dst)?.mode != Mode::Take
                            || items
                                .iter()
                                .any(|i| reg(*i).map(|r| r.ty != Type::I64).unwrap_or(true))
                        {
                            return Err(bad("array type"));
                        }
                    }
                    Op::Range { dst, start, end } => {
                        if reg(*dst)?.ty != Type::ArrayI64
                            || reg(*dst)?.mode != Mode::Take
                            || reg(*start)?.ty != Type::I64
                            || reg(*end)?.ty != Type::I64
                        {
                            return Err(bad("range type"));
                        }
                    }
                    Op::Unary {
                        dst,
                        operator,
                        value,
                    } => {
                        let a = reg(*value)?.ty;
                        let d = reg(*dst)?.ty;
                        if !((operator == "not" && a == Type::Bool && d == a)
                            || (operator == "-" && matches!(a, Type::I64 | Type::F64) && d == a))
                        {
                            return Err(bad("unary type/operator"));
                        }
                    }
                    Op::Binary {
                        dst,
                        operator,
                        left,
                        right,
                    } => {
                        let a = reg(*left)?.ty;
                        let b = reg(*right)?.ty;
                        let d = reg(*dst)?.ty;
                        let compare =
                            ["==", "!=", "<", "<=", ">", ">="].contains(&operator.as_str());
                        let arithmetic = ["+", "-", "*", "/", "%"].contains(&operator.as_str());
                        if a != b
                            || (compare
                                && (!matches!(a, Type::I64 | Type::F64 | Type::Bool)
                                    || d != Type::Bool))
                            || (arithmetic && (!matches!(a, Type::I64 | Type::F64) || d != a))
                            || (!compare && !arithmetic)
                        {
                            return Err(bad("binary type/operator"));
                        }
                    }
                    Op::Call { dst, target, args } => {
                        let types = args
                            .iter()
                            .map(|a| reg(*a).map(|r| r.ty))
                            .collect::<Result<Vec<_>, _>>()?;
                        let (params, result) = match target {
                            Target::User(i) => {
                                let callee =
                                    p.functions.get(*i).ok_or_else(|| bad("unknown function"))?;
                                (
                                    callee
                                        .params
                                        .iter()
                                        .map(|s| {
                                            callee
                                                .slots
                                                .get(*s)
                                                .map(|p| (p.ty, p.mode))
                                                .ok_or_else(|| bad("invalid callee parameter"))
                                        })
                                        .collect::<Result<Vec<_>, _>>()?,
                                    callee.result,
                                )
                            }
                            Target::Builtin(id) => {
                                if id == "core.input.read_i64"
                                    && p.registry_version != INPUT_REGISTRY
                                {
                                    return Err(bad("host input requires its versioned registry"));
                                }
                                builtin_signature(id, &types)
                                    .ok_or_else(|| bad("unknown builtin"))?
                            }
                        };
                        if params.len() != args.len()
                            || reg(*dst)?.ty != result
                            || reg(*dst)?.mode != result_mode(result)
                        {
                            return Err(bad("call signature/result"));
                        }
                        for (a, (ty, mode)) in args.iter().zip(params) {
                            let r = reg(*a)?;
                            if r.ty != ty
                                || (mode == Mode::Take && r.mode != Mode::Take)
                                || (mode == Mode::Mut && r.mode != Mode::Mut)
                                || (mode == Mode::Read
                                    && !matches!(r.mode, Mode::Read | Mode::Take))
                            {
                                return Err(bad("call argument type/capability"));
                            }
                        }
                    }
                    Op::Drop { reg: r } => {
                        reg(*r)?;
                    }
                    Op::Clear { slots } => {
                        for s in slots {
                            slot(*s)?;
                        }
                    }
                }
            }
            let successors = match block
                .terminator
                .as_ref()
                .ok_or_else(|| bad("unterminated block"))?
            {
                Terminator::Jump(t) => vec![*t],
                Terminator::Branch { condition, yes, no } => {
                    if reg(*condition)?.ty != Type::Bool {
                        return Err(bad("non-Bool branch"));
                    }
                    vec![*yes, *no]
                }
                Terminator::Return(value) => {
                    if let Some(r) = value {
                        let r = reg(*r)?;
                        if r.ty != f.result || (r.ty == Type::ArrayI64 && r.mode != Mode::Take) {
                            return Err(bad("return type/capability"));
                        }
                    } else if f.result != Type::Unit {
                        return Err(bad("missing return value"));
                    }
                    vec![]
                }
                Terminator::Unreachable => vec![],
            };
            for t in successors {
                if t >= f.blocks.len() {
                    return Err(bad("invalid branch target"));
                }
                preds[t].push(b);
            }
        }
        let mut reachable = BTreeSet::from([0]);
        loop {
            let before = reachable.len();
            for (b, pr) in preds.iter().enumerate() {
                if pr.iter().any(|p| reachable.contains(p)) {
                    reachable.insert(b);
                }
            }
            if before == reachable.len() {
                break;
            }
        }
        let mut dom = vec![reachable.clone(); f.blocks.len()];
        dom[0] = BTreeSet::from([0]);
        loop {
            let old = dom.clone();
            for &b in &reachable {
                if b == 0 {
                    continue;
                }
                let mut d = reachable.clone();
                for pr in &preds[b] {
                    if reachable.contains(pr) {
                        d = d.intersection(&old[*pr]).copied().collect();
                    }
                }
                d.insert(b);
                dom[b] = d;
            }
            if old == dom {
                break;
            }
        }
        for &b in &reachable {
            for (pos, ins) in f.blocks[b].instructions.iter().enumerate() {
                for r in uses(&ins.op) {
                    let Some((db, dp)) = defs.get(r).copied().flatten() else {
                        return Err(bad("use without definition"));
                    };
                    if (db == b && dp >= pos) || (db != b && !dom[b].contains(&db)) {
                        return Err(bad("definition does not dominate use"));
                    }
                }
            }
            let uses = match f.blocks[b].terminator.as_ref().unwrap() {
                Terminator::Branch { condition, .. } => vec![*condition],
                Terminator::Return(Some(r)) => vec![*r],
                _ => vec![],
            };
            for r in uses {
                let Some((db, _)) = defs.get(r).copied().flatten() else {
                    return Err(bad("terminator undefined value"));
                };
                if !dom[b].contains(&db) {
                    return Err(bad("terminator dominance"));
                }
            }
        }
    }
    Ok(())
}
fn uses(op: &Op) -> Vec<usize> {
    match op {
        Op::Store { src, .. } => vec![*src],
        Op::Array { items, .. } => items.clone(),
        Op::Range { start, end, .. } => vec![*start, *end],
        Op::Unary { value, .. } => vec![*value],
        Op::Binary { left, right, .. } => vec![*left, *right],
        Op::Call { args, .. } => args.clone(),
        Op::Drop { reg } => vec![*reg],
        _ => vec![],
    }
}

pub fn canonical(program: &Program) -> serde_json::Value {
    fn strip(v: &mut serde_json::Value) {
        match v {
            serde_json::Value::Object(map) => {
                map.remove("span");
                map.remove("display");
                for v in map.values_mut() {
                    strip(v);
                }
            }
            serde_json::Value::Array(a) => {
                for v in a {
                    strip(v);
                }
            }
            _ => {}
        }
    }
    let mut value = serde_json::to_value(program).expect("IR serializable");
    strip(&mut value);
    value
}
