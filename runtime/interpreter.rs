use crate::bound_input::{self, BoundInput};
use crate::diagnostic::{Diagnostic, Span};
use crate::ir::{self, Function, Literal, Mode, Op, Program, Target, Terminator};
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet};
use std::path::PathBuf;
use std::rc::Rc;

pub const MAX_CALL_DEPTH: usize = 64;

#[derive(Clone, Debug)]
pub struct Limits {
    pub steps: u64,
    pub payload_bytes: usize,
    pub depth: usize,
    pub output_bytes: usize,
    pub fail_allocation: Option<usize>,
}
impl Default for Limits {
    fn default() -> Self {
        Self {
            steps: 1_000_000,
            payload_bytes: 8_000_000,
            depth: 64,
            output_bytes: 65_536,
            fail_allocation: None,
        }
    }
}
#[derive(Debug, Default, Serialize)]
pub struct Stats {
    pub steps: u64,
    pub allocation_attempts: usize,
    pub allocations: usize,
    pub live_buffers: usize,
    pub live_bytes: usize,
    pub peak_bytes: usize,
    pub freed_buffers: usize,
    pub explicit_copy_elements: usize,
    pub resource_events: Vec<String>,
}
#[derive(Debug, Serialize)]
pub struct Outcome {
    pub output: Vec<String>,
    pub stats: Stats,
    pub fault: Option<Diagnostic>,
}
#[derive(Debug)]
enum Value {
    I64(i64),
    F64(f64),
    Bool(bool),
    Unit,
    Text(Rc<str>),
    Array { id: usize, mode: Mode },
}
struct Frame {
    slots: Vec<Option<Value>>,
    registers: Vec<Option<Value>>,
}
struct Engine<'a> {
    program: &'a Program,
    heap: BTreeMap<usize, Vec<i64>>,
    next_id: usize,
    limits: Limits,
    stats: Stats,
    output: Vec<String>,
    output_size: usize,
    input: BoundInput,
}

/// Execute compiler-produced IR. Structural verification is repeated here, but
/// importing adversarial IR is not a supported S0 execution interface.
pub fn execute(program: &Program, limits: Limits) -> Outcome {
    execute_with_input(program, limits, None)
}

pub fn execute_with_input(program: &Program, limits: Limits, input: Option<PathBuf>) -> Outcome {
    run_bound(program, limits, BoundInput::new(input))
}

/// Host-owned byte snapshot. Only read_ints can observe it. No path or
/// general IO capability is provided to the program.
pub fn execute_with_snapshot(program: &Program, limits: Limits, bytes: Vec<u8>) -> Outcome {
    run_bound(program, limits, BoundInput::from_bytes(bytes))
}

fn run_bound(program: &Program, limits: Limits, input: BoundInput) -> Outcome {
    if limits.depth > MAX_CALL_DEPTH {
        return Outcome {
            output: vec![],
            stats: Stats::default(),
            fault: Some(Diagnostic::new(
                "E_LIMIT_CONFIG",
                format!(
                    "call depth must be <= {MAX_CALL_DEPTH} in this interpreter / 当前解释器的调用深度上限为{MAX_CALL_DEPTH}"
                ),
                Span::default(),
            )),
        };
    }
    if let Err(fault) = ir::verify(program) {
        return Outcome {
            output: vec![],
            stats: Stats::default(),
            fault: Some(fault),
        };
    }
    let mut e = Engine {
        program,
        heap: BTreeMap::new(),
        next_id: 1,
        limits,
        stats: Stats::default(),
        output: vec![],
        output_size: 0,
        input,
    };
    let fault = e.user_call(program.entry, vec![], 0, Span::default()).err();
    Outcome {
        output: e.output,
        stats: e.stats,
        fault,
    }
}
fn fault(code: &str, msg: &str, span: Span) -> Diagnostic {
    Diagnostic::new(code, msg, span)
}
impl Value {
    fn copy_as(&self, mode: Mode, span: Span) -> Result<Self, Diagnostic> {
        Ok(match self {
            Self::I64(v) => Self::I64(*v),
            Self::F64(v) => Self::F64(*v),
            Self::Bool(v) => Self::Bool(*v),
            Self::Unit => Self::Unit,
            Self::Text(v) => Self::Text(Rc::clone(v)),
            Self::Array { id, .. } if matches!(mode, Mode::Read | Mode::Mut) => {
                Self::Array { id: *id, mode }
            }
            _ => return Err(fault("E_IR_RUNTIME", "invalid ownership copy", span)),
        })
    }
    fn int(&self, span: Span) -> Result<i64, Diagnostic> {
        if let Self::I64(v) = self {
            Ok(*v)
        } else {
            Err(fault("E_IR_RUNTIME", "expected I64", span))
        }
    }
    fn boolean(&self, span: Span) -> Result<bool, Diagnostic> {
        if let Self::Bool(v) = self {
            Ok(*v)
        } else {
            Err(fault("E_IR_RUNTIME", "expected Bool", span))
        }
    }
    fn array(&self, span: Span) -> Result<usize, Diagnostic> {
        if let Self::Array { id, .. } = self {
            Ok(*id)
        } else {
            Err(fault("E_IR_RUNTIME", "expected array", span))
        }
    }
}
impl Frame {
    fn reg(&self, r: usize, span: Span) -> Result<&Value, Diagnostic> {
        self.registers
            .get(r)
            .and_then(Option::as_ref)
            .ok_or_else(|| fault("E_IR_RUNTIME", "uninitialized/consumed register", span))
    }
}
impl Engine<'_> {
    fn tick(&mut self, span: Span) -> Result<(), Diagnostic> {
        if self.stats.steps >= self.limits.steps {
            return Err(fault(
                "E_STEPS",
                "execution budget exhausted / 执行步数预算耗尽",
                span,
            ));
        }
        self.stats.steps += 1;
        Ok(())
    }
    fn event(&mut self, s: String) {
        if self.stats.resource_events.len() < 1024 {
            self.stats.resource_events.push(s);
        }
    }
    fn allocate(&mut self, len: usize, span: Span) -> Result<Value, Diagnostic> {
        self.stats.allocation_attempts += 1;
        let bytes = len.checked_mul(8).ok_or_else(|| {
            fault(
                "E_QUOTA",
                "array size exceeds payload quota / 数组超过配额",
                span,
            )
        })?;
        if bytes
            > self
                .limits
                .payload_bytes
                .saturating_sub(self.stats.live_bytes)
        {
            return Err(fault(
                "E_QUOTA",
                "CCL array payload quota exceeded / CCL 数组数据配额不足",
                span,
            ));
        }
        if self.limits.fail_allocation == Some(self.stats.allocation_attempts) {
            return Err(fault(
                "E_ALLOC",
                "injected detectable allocation failure / 注入的可检测分配失败",
                span,
            ));
        }
        let mut data = Vec::new();
        data.try_reserve_exact(len).map_err(|_| {
            fault(
                "E_ALLOC",
                "detectable payload allocation failure / 可检测的数据分配失败",
                span,
            )
        })?;
        data.resize(len, 0);
        let id = self.next_id;
        self.next_id += 1;
        self.heap.insert(id, data);
        self.stats.allocations += 1;
        self.stats.live_buffers += 1;
        self.stats.live_bytes += bytes;
        self.stats.peak_bytes = self.stats.peak_bytes.max(self.stats.live_bytes);
        self.event(format!("allocate:{id}:{bytes}"));
        Ok(Value::Array {
            id,
            mode: Mode::Take,
        })
    }
    fn release_id(&mut self, id: usize) {
        if let Some(data) = self.heap.remove(&id) {
            self.stats.live_bytes -= data.len() * 8;
            self.stats.live_buffers -= 1;
            self.stats.freed_buffers += 1;
            self.event(format!("release:{id}"));
        }
    }
    fn release(&mut self, v: Value) {
        if let Value::Array {
            id,
            mode: Mode::Take,
        } = v
        {
            self.release_id(id);
        }
    }
    fn put(&mut self, frame: &mut Frame, r: usize, v: Value) {
        if let Some(old) = frame.registers[r].replace(v) {
            self.release(old);
        }
    }
    fn cleanup(&mut self, frame: &mut Frame) {
        let mut ids = BTreeSet::new();
        for v in frame.slots.iter_mut().chain(frame.registers.iter_mut()) {
            if let Some(Value::Array {
                id,
                mode: Mode::Take,
            }) = v.take()
            {
                ids.insert(id);
            }
        }
        for id in ids.into_iter().rev() {
            self.release_id(id);
        }
    }
    fn user_call(
        &mut self,
        id: usize,
        args: Vec<Value>,
        depth: usize,
        site: Span,
    ) -> Result<Value, Diagnostic> {
        let program = self.program;
        let f = &program.functions[id];
        let mut frame = Frame {
            slots: (0..f.slots.len()).map(|_| None).collect(),
            registers: (0..f.registers.len()).map(|_| None).collect(),
        };
        for (slot, value) in f.params.iter().zip(args) {
            frame.slots[*slot] = Some(value);
        }
        let result = if depth >= self.limits.depth {
            Err(fault(
                "E_DEPTH",
                "call depth budget exceeded / 函数调用深度预算耗尽",
                site,
            ))
        } else {
            self.run_frame(f, &mut frame, depth)
        };
        self.cleanup(&mut frame);
        result
    }
    fn run_frame(
        &mut self,
        f: &Function,
        frame: &mut Frame,
        depth: usize,
    ) -> Result<Value, Diagnostic> {
        let mut block = 0;
        loop {
            for ins in &f.blocks[block].instructions {
                let span = ins.span;
                self.tick(span)?;
                match &ins.op {
                    Op::Constant { dst, value } => {
                        let v = match value {
                            Literal::I64(v) => Value::I64(*v),
                            Literal::F64Bits(v) => Value::F64(f64::from_bits(*v)),
                            Literal::Bool(v) => Value::Bool(*v),
                            Literal::Unit => Value::Unit,
                            Literal::Text(v) => Value::Text(Rc::from(v.as_str())),
                        };
                        self.put(frame, *dst, v);
                    }
                    Op::Load { dst, slot, mode } => {
                        let v = if *mode == Mode::Take {
                            frame.slots[*slot]
                                .take()
                                .ok_or_else(|| fault("E_IR_RUNTIME", "moved slot", span))?
                        } else {
                            frame.slots[*slot]
                                .as_ref()
                                .ok_or_else(|| fault("E_IR_RUNTIME", "uninitialized slot", span))?
                                .copy_as(*mode, span)?
                        };
                        self.put(frame, *dst, v);
                    }
                    Op::Store { slot, src } => {
                        let value = frame.registers[*src]
                            .take()
                            .ok_or_else(|| fault("E_IR_RUNTIME", "empty store source", span))?;
                        if let Some(old) = frame.slots[*slot].replace(value) {
                            self.release(old);
                        }
                    }
                    Op::Array { dst, items } => {
                        let value = self.allocate(items.len(), span)?;
                        let id = value.array(span)?;
                        self.put(frame, *dst, value);
                        for (i, r) in items.iter().enumerate() {
                            self.tick(span)?;
                            let v = frame.reg(*r, span)?.int(span)?;
                            self.heap.get_mut(&id).unwrap()[i] = v;
                        }
                    }
                    Op::Range { dst, start, end } => {
                        let a = frame.reg(*start, span)?.int(span)?;
                        let b = frame.reg(*end, span)?.int(span)?;
                        let len = usize::try_from((i128::from(b) - i128::from(a)).max(0)).map_err(
                            |_| fault("E_QUOTA", "range cannot fit payload quota / 范围过大", span),
                        )?;
                        let value = self.allocate(len, span)?;
                        let id = value.array(span)?;
                        self.put(frame, *dst, value);
                        for i in 0..len {
                            self.tick(span)?;
                            self.heap.get_mut(&id).unwrap()[i] = (i128::from(a) + i as i128) as i64;
                        }
                    }
                    Op::Unary {
                        dst,
                        operator,
                        value,
                    } => {
                        let v = match (operator.as_str(), frame.reg(*value, span)?) {
                            ("not", Value::Bool(v)) => Value::Bool(!v),
                            ("-", Value::I64(v)) => {
                                Value::I64(v.checked_neg().ok_or_else(|| {
                                    fault(
                                        "E_OVERFLOW",
                                        "I64 negation overflow / 整数取负溢出",
                                        span,
                                    )
                                })?)
                            }
                            ("-", Value::F64(v)) => Value::F64(-v),
                            _ => return Err(fault("E_IR_RUNTIME", "invalid unary", span)),
                        };
                        self.put(frame, *dst, v);
                    }
                    Op::Binary {
                        dst,
                        operator,
                        left,
                        right,
                    } => {
                        let value = binary(
                            operator,
                            frame.reg(*left, span)?,
                            frame.reg(*right, span)?,
                            span,
                        )?;
                        self.put(frame, *dst, value);
                    }
                    Op::Call { dst, target, args } => {
                        let types = args.iter().map(|r| f.registers[*r].ty).collect::<Vec<_>>();
                        let modes = match target {
                            Target::User(i) => {
                                let g = &self.program.functions[*i];
                                g.params
                                    .iter()
                                    .map(|s| g.slots[*s].mode)
                                    .collect::<Vec<_>>()
                            }
                            Target::Builtin(id) => ir::builtin_signature(id, &types)
                                .unwrap()
                                .0
                                .into_iter()
                                .map(|p| p.1)
                                .collect(),
                        };
                        let mut values = vec![];
                        for (r, mode) in args.iter().zip(modes) {
                            values.push(if mode == Mode::Take {
                                frame.registers[*r].take().ok_or_else(|| {
                                    fault("E_IR_RUNTIME", "empty consumed argument", span)
                                })?
                            } else {
                                frame.reg(*r, span)?.copy_as(mode, span)?
                            });
                        }
                        let result = match target {
                            Target::User(i) => {
                                self.user_call(*i, values, depth + 1, span)
                                    .map_err(|mut e| {
                                        e.trace.push(span);
                                        e
                                    })
                            }
                            Target::Builtin(id) => self.builtin(id, &values, span),
                        };
                        // Fresh temporaries passed by read remain caller-owned until call ends.
                        for r in args {
                            if let Some(v) = frame.registers[*r].take() {
                                self.release(v);
                            }
                        }
                        let value = result?;
                        self.put(frame, *dst, value);
                    }
                    Op::Drop { reg } => {
                        if let Some(v) = frame.registers[*reg].take() {
                            self.release(v);
                        }
                    }
                    Op::Clear { slots } => {
                        let mut owned = vec![];
                        for s in slots {
                            if let Some(v) = frame.slots[*s].take() {
                                owned.push(v);
                            }
                        }
                        owned.sort_by_key(|v| {
                            std::cmp::Reverse(match v {
                                Value::Array {
                                    id,
                                    mode: Mode::Take,
                                } => *id,
                                _ => 0,
                            })
                        });
                        for v in owned {
                            self.release(v);
                        }
                    }
                }
            }
            self.tick(Span::default())?;
            match f.blocks[block].terminator.as_ref().unwrap() {
                Terminator::Jump(b) => block = *b,
                Terminator::Branch { condition, yes, no } => {
                    block = if frame
                        .reg(*condition, Span::default())?
                        .boolean(Span::default())?
                    {
                        *yes
                    } else {
                        *no
                    }
                }
                Terminator::Return(Some(r)) => {
                    return frame.registers[*r].take().ok_or_else(|| {
                        fault("E_IR_RUNTIME", "return unavailable", Span::default())
                    });
                }
                Terminator::Return(None) => return Ok(Value::Unit),
                Terminator::Unreachable => {
                    return Err(fault(
                        "E_IR_RUNTIME",
                        "reached unreachable block",
                        Span::default(),
                    ));
                }
            }
        }
    }
    fn builtin(&mut self, id: &str, args: &[Value], span: Span) -> Result<Value, Diagnostic> {
        if id == "core.input.read_i64" {
            return self.read_input(span);
        }
        if id == "core.io.print" {
            let mut line = String::new();
            let remaining = self.limits.output_bytes.saturating_sub(self.output_size);
            let mut append = |s: &str| -> Result<(), Diagnostic> {
                if line.len() + s.len() + 1 > remaining {
                    return Err(fault(
                        "E_OUTPUT",
                        "output budget exceeded / 输出预算耗尽",
                        span,
                    ));
                }
                line.push_str(s);
                Ok(())
            };
            match &args[0] {
                Value::I64(v) => append(&v.to_string())?,
                Value::F64(v) => append(&format!("{v:?}"))?,
                Value::Bool(v) => append(if *v { "true" } else { "false" })?,
                Value::Text(v) => append(v)?,
                Value::Unit => append("()")?,
                Value::Array { id, .. } => {
                    append("[")?;
                    let len = self.heap[id].len();
                    for i in 0..len {
                        self.tick(span)?;
                        if i > 0 {
                            append(", ")?;
                        }
                        append(&self.heap[id][i].to_string())?;
                    }
                    append("]")?;
                }
            }
            self.output_size += line.len() + 1;
            self.output.push(line);
            return Ok(Value::Unit);
        }
        let array = args[0].array(span)?;
        match id {
            "core.array.len" => Ok(Value::I64(self.heap[&array].len() as i64)),
            "core.array.sum" => {
                let mut total = 0i64;
                for i in 0..self.heap[&array].len() {
                    self.tick(span)?;
                    total = total.checked_add(self.heap[&array][i]).ok_or_else(|| {
                        fault("E_OVERFLOW", "checked sum overflow / 顺序求和溢出", span)
                    })?;
                }
                Ok(Value::I64(total))
            }
            "core.array.get" | "core.array.set" => {
                let index = args[1].int(span)?;
                if index < 0 || index as u128 >= self.heap[&array].len() as u128 {
                    return Err(fault(
                        "E_BOUNDS",
                        "array index outside 0..len / 数组索引越界",
                        span,
                    ));
                }
                if id == "core.array.get" {
                    Ok(Value::I64(self.heap[&array][index as usize]))
                } else {
                    self.heap.get_mut(&array).unwrap()[index as usize] = args[2].int(span)?;
                    Ok(Value::Unit)
                }
            }
            "core.array.clone" => {
                let len = self.heap[&array].len();
                let value = self.allocate(len, span)?;
                let new_id = value.array(span)?;
                let result = (|| {
                    for i in 0..len {
                        self.tick(span)?;
                        let v = self.heap[&array][i];
                        self.heap.get_mut(&new_id).unwrap()[i] = v;
                        self.stats.explicit_copy_elements += 1;
                    }
                    Ok::<_, Diagnostic>(())
                })();
                if let Err(e) = result {
                    self.release(value);
                    return Err(e);
                }
                Ok(value)
            }
            _ => Err(fault("E_IR_RUNTIME", "unknown builtin", span)),
        }
    }

    fn read_input(&mut self, span: Span) -> Result<Value, Diagnostic> {
        let bytes = self.input.snapshot(span)?;
        for _ in bytes.iter() {
            self.tick(span).map_err(|e| self.input.locate(e, None))?;
        }
        let count = self.input.validate(&bytes, span)?;
        let value = self
            .allocate(count, span)
            .map_err(|e| self.input.locate(e, None))?;
        let id = value.array(span)?;
        let filled = (|| {
            for (index, line) in bound_input::lines(&bytes).enumerate() {
                self.tick(span).map_err(|e| self.input.locate(e, None))?;
                let item = bound_input::parse_integer(line).map_err(|code| {
                    self.input.error(
                        code,
                        bound_input::input_message(code),
                        span,
                        Some(index + 1),
                    )
                })?;
                self.heap.get_mut(&id).unwrap()[index] = item;
            }
            Ok::<_, Diagnostic>(())
        })();
        if let Err(error) = filled {
            self.release(value);
            return Err(error);
        }
        Ok(value)
    }
}
fn binary(op: &str, a: &Value, b: &Value, span: Span) -> Result<Value, Diagnostic> {
    let overflow = || {
        fault(
            "E_OVERFLOW",
            "checked I64 operation overflow / 检查型整数运算溢出",
            span,
        )
    };
    let compare = |less: bool, equal: bool, greater: bool| {
        Value::Bool(match op {
            "==" => equal,
            "!=" => !equal,
            "<" => less,
            "<=" => less || equal,
            ">" => greater,
            ">=" => greater || equal,
            _ => false,
        })
    };
    Ok(match (a, b) {
        (Value::I64(a), Value::I64(b)) => match op {
            "+" => Value::I64(a.checked_add(*b).ok_or_else(overflow)?),
            "-" => Value::I64(a.checked_sub(*b).ok_or_else(overflow)?),
            "*" => Value::I64(a.checked_mul(*b).ok_or_else(overflow)?),
            "/" | "%" => {
                if *b == 0 {
                    return Err(fault(
                        "E_DIV_ZERO",
                        "integer division by zero / 整数除零",
                        span,
                    ));
                }
                Value::I64(
                    if op == "/" {
                        a.checked_div(*b)
                    } else {
                        a.checked_rem(*b)
                    }
                    .ok_or_else(overflow)?,
                )
            }
            _ => compare(a < b, a == b, a > b),
        },
        (Value::F64(a), Value::F64(b)) => match op {
            "+" => Value::F64(a + b),
            "-" => Value::F64(a - b),
            "*" => Value::F64(a * b),
            "/" => Value::F64(a / b),
            "%" => Value::F64(a % b),
            _ => compare(a < b, a == b, a > b),
        },
        (Value::Bool(a), Value::Bool(b)) => compare(a < b, a == b, a > b),
        _ => return Err(fault("E_IR_RUNTIME", "invalid binary operands", span)),
    })
}
