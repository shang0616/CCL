use crate::diagnostic::{Diagnostic, Span};
use crate::ir::{Mode, Type};
use serde::Deserialize;
use std::collections::BTreeMap;
use unicode_normalization::UnicodeNormalization;

#[derive(Clone, Deserialize)]
pub struct Registry {
    pub keywords: BTreeMap<String, String>,
    pub aliases: BTreeMap<String, Vec<String>>,
}
impl Registry {
    pub fn load(locale: &str) -> Result<Self, Diagnostic> {
        let data: serde_json::Value =
            serde_json::from_str(include_str!("../locales/registry.json"))
                .expect("bundled registry");
        serde_json::from_value(data.get(locale).cloned().unwrap_or_default()).map_err(|_| {
            Diagnostic::new(
                "E_LOCALE",
                "supported locales / 支持 en, zh-CN",
                Span::default(),
            )
        })
    }
}

#[derive(Clone, Debug)]
enum TokenKind {
    Word(String),
    Number(String),
    Text(String),
    Symbol(String),
    Newline,
    Indent,
    Dedent,
    Eof,
}
#[derive(Clone, Debug)]
struct Token {
    kind: TokenKind,
    span: Span,
}

#[derive(Clone, Debug)]
pub struct Ast {
    pub functions: Vec<Function>,
}
#[derive(Clone, Debug)]
pub struct Function {
    pub name: String,
    pub params: Vec<Param>,
    pub result: Type,
    pub body: Vec<Stmt>,
    pub span: Span,
}
#[derive(Clone, Debug)]
pub struct Param {
    pub name: String,
    pub ty: Type,
    pub mode: Mode,
    pub span: Span,
}
#[derive(Clone, Debug)]
pub struct Expr {
    pub kind: ExprKind,
    pub span: Span,
}
#[derive(Clone, Debug)]
pub enum ExprKind {
    Int(i64),
    Float(f64),
    Bool(bool),
    Text(String),
    Name(String),
    Array(Vec<Expr>),
    Unary(String, Box<Expr>),
    Binary(String, Box<Expr>, Box<Expr>),
    Call(String, Vec<Expr>),
    Index(Box<Expr>, Box<Expr>),
    Range(Box<Expr>, Box<Expr>),
    Access(Mode, String),
    Group(Box<Expr>),
}
#[derive(Clone, Debug)]
pub struct Stmt {
    pub kind: StmtKind,
    pub span: Span,
}
#[derive(Clone, Debug)]
pub enum StmtKind {
    Bind {
        name: String,
        mutable: bool,
        annotation: Option<Type>,
        value: Expr,
    },
    Assign(String, Expr),
    Expr(Expr),
    Return(Option<Expr>),
    If {
        condition: Expr,
        yes: Vec<Stmt>,
        no: Vec<Stmt>,
    },
    While {
        condition: Expr,
        body: Vec<Stmt>,
    },
    For {
        name: String,
        start: Expr,
        end: Expr,
        body: Vec<Stmt>,
    },
}

pub const AST_EXPR_DEPTH: usize = 64;
pub const AST_BLOCK_DEPTH: usize = 64;
pub const AST_NODES: usize = 65_536;

// Iterative validation is independent of parser recursion. In particular, a
// Pratt parser can build an arbitrarily tall left spine with shallow recursion.
pub fn validate_expression(root: &Expr) -> Result<usize, Diagnostic> {
    let mut work = vec![(root, 1usize)];
    let mut nodes = 0;
    while let Some((e, depth)) = work.pop() {
        nodes += 1;
        if depth > AST_EXPR_DEPTH || nodes > AST_NODES {
            return Err(Diagnostic::new(
                "E_AST_DEPTH",
                "expression structure limit; split into variables or a loop / 表达式结构过深或过大，请拆成中间变量或循环",
                e.span,
            ));
        }
        match &e.kind {
            ExprKind::Unary(_, a) | ExprKind::Group(a) => work.push((a, depth + 1)),
            ExprKind::Binary(_, a, b) | ExprKind::Index(a, b) | ExprKind::Range(a, b) => {
                work.push((a, depth + 1));
                work.push((b, depth + 1));
            }
            ExprKind::Call(_, args) | ExprKind::Array(args) => {
                work.extend(args.iter().map(|a| (a, depth + 1)))
            }
            _ => {}
        }
    }
    Ok(nodes)
}
pub fn validate_ast(ast: &Ast) -> Result<(), Diagnostic> {
    let mut nodes = 0;
    let mut work = Vec::new();
    for f in &ast.functions {
        work.extend(f.body.iter().map(|s| (s, 1usize)));
    }
    while let Some((s, depth)) = work.pop() {
        nodes += 1;
        if depth > AST_BLOCK_DEPTH || nodes > AST_NODES {
            return Err(Diagnostic::new(
                "E_AST_DEPTH",
                "AST block/node limit / 语句块结构超过当前实现上限",
                s.span,
            ));
        }
        let mut expressions = Vec::new();
        match &s.kind {
            StmtKind::Bind { value, .. } | StmtKind::Assign(_, value) | StmtKind::Expr(value) => {
                expressions.push(value)
            }
            StmtKind::Return(Some(value)) => expressions.push(value),
            StmtKind::If { condition, yes, no } => {
                expressions.push(condition);
                work.extend(yes.iter().chain(no).map(|s| (s, depth + 1)));
            }
            StmtKind::While { condition, body } => {
                expressions.push(condition);
                work.extend(body.iter().map(|s| (s, depth + 1)));
            }
            StmtKind::For {
                start, end, body, ..
            } => {
                expressions.extend([start, end]);
                work.extend(body.iter().map(|s| (s, depth + 1)));
            }
            StmtKind::Return(None) => {}
        }
        for e in expressions {
            nodes += validate_expression(e)?;
        }
        if nodes > AST_NODES {
            return Err(Diagnostic::new(
                "E_AST_DEPTH",
                "AST node limit / 程序结构超过当前实现上限",
                s.span,
            ));
        }
    }
    Ok(())
}

fn lex(source: &str, registry: &Registry) -> Result<Vec<Token>, Diagnostic> {
    if source.len() > 1_048_576 {
        return Err(Diagnostic::new(
            "E_SOURCE_LIMIT",
            "source exceeds 1 MiB / 源码过大",
            Span::default(),
        ));
    }
    let mut out = Vec::new();
    let mut indents = vec![0usize];
    let (view, mut base) = source
        .strip_prefix('\u{feff}')
        .map_or((source, 0), |s| (s, 3));
    for raw in view.split_inclusive('\n') {
        let line = raw.trim_end_matches(['\n', '\r']);
        let indent = line.bytes().take_while(|b| *b == b' ').count();
        let span = Span {
            start: base,
            end: base + indent,
        };
        if line[indent..].starts_with('\t') {
            return Err(Diagnostic::new(
                "E_INDENT",
                "use spaces, not tabs / 缩进请使用空格",
                span,
            ));
        }
        if line[indent..].is_empty() || line[indent..].starts_with('#') {
            base += raw.len();
            continue;
        }
        if indent > *indents.last().unwrap() {
            if indents.len() >= 64 {
                return Err(Diagnostic::new(
                    "E_DEPTH",
                    "too many nested blocks / 块嵌套过深",
                    span,
                ));
            }
            indents.push(indent);
            out.push(Token {
                kind: TokenKind::Indent,
                span,
            });
        } else {
            let previous_indent = *indents.last().unwrap();
            while indent < *indents.last().unwrap() {
                indents.pop();
                out.push(Token {
                    kind: TokenKind::Dedent,
                    span,
                });
            }
            if indent != *indents.last().unwrap() {
                return Err(Diagnostic::new(
                    "E_INDENT",
                    format!(
                        "inconsistent indentation / 本行开头有{indent}个空格，请与同层语句对齐；附近的有效层级是{}或{previous_indent}个空格",
                        indents.last().unwrap()
                    ),
                    span,
                ));
            }
        }
        let mut i = indent;
        while i < line.len() {
            let ch = line[i..].chars().next().unwrap();
            if ch == '#' {
                break;
            }
            if ch == ' ' {
                i += 1;
                continue;
            }
            let begin = i;
            let kind;
            if ch == '_' || unicode_ident::is_xid_start(ch) {
                i += ch.len_utf8();
                while i < line.len() {
                    let c = line[i..].chars().next().unwrap();
                    if c != '_' && !unicode_ident::is_xid_continue(c) {
                        break;
                    }
                    i += c.len_utf8();
                }
                let n: String = line[begin..i].nfc().collect();
                kind = TokenKind::Word(registry.keywords.get(&n).cloned().unwrap_or(n));
            } else if ch.is_ascii_digit() {
                i += 1;
                while i < line.len() {
                    let b = line.as_bytes()[i];
                    if b.is_ascii_digit() || b == b'_' {
                        i += 1;
                    } else if b == b'.' && !line[i..].starts_with("..") {
                        i += 1;
                    } else if b == b'e' || b == b'E' {
                        i += 1;
                        if i < line.len() && matches!(line.as_bytes()[i], b'+' | b'-') {
                            i += 1;
                        }
                    } else {
                        break;
                    }
                }
                let digits = &line.as_bytes()[begin..i];
                if digits.iter().enumerate().any(|(n, b)| {
                    *b == b'_'
                        && (n == 0
                            || n + 1 == digits.len()
                            || !digits[n - 1].is_ascii_digit()
                            || !digits[n + 1].is_ascii_digit())
                }) {
                    return Err(Diagnostic::new(
                        "E_LITERAL",
                        "numeric separators must be between digits / 数字分隔符必须位于数字之间",
                        Span {
                            start: base + begin,
                            end: base + i,
                        },
                    ));
                }
                kind = TokenKind::Number(line[begin..i].replace('_', ""));
            } else if ch == '"' {
                i += 1;
                let mut value = String::new();
                let mut closed = false;
                while i < line.len() {
                    let c = line[i..].chars().next().unwrap();
                    i += c.len_utf8();
                    if c == '"' {
                        closed = true;
                        break;
                    }
                    if c == '\\' {
                        let c = line[i..].chars().next().ok_or_else(|| {
                            Diagnostic::new("E_STRING", "unfinished escape / 转义未结束", span)
                        })?;
                        i += c.len_utf8();
                        value.push(match c {
                            'n' => '\n',
                            't' => '\t',
                            '"' => '"',
                            '\\' => '\\',
                            _ => {
                                return Err(Diagnostic::new(
                                    "E_STRING",
                                    "unsupported escape / 不支持的转义",
                                    Span {
                                        start: base + i - c.len_utf8(),
                                        end: base + i,
                                    },
                                ));
                            }
                        });
                    } else {
                        value.push(c);
                    }
                }
                if !closed {
                    return Err(Diagnostic::new(
                        "E_STRING",
                        "unclosed string / 字符串未闭合",
                        Span {
                            start: base + begin,
                            end: base + i,
                        },
                    ));
                }
                kind = TokenKind::Text(value);
            } else {
                let two = ["->", "==", "!=", "<=", ">=", ".."]
                    .iter()
                    .find(|s| line[i..].starts_with(**s));
                if let Some(s) = two {
                    i += 2;
                    kind = TokenKind::Symbol((*s).into());
                } else if "()+-*/%=<>:,[]".contains(ch) {
                    i += ch.len_utf8();
                    kind = TokenKind::Symbol(ch.to_string());
                } else {
                    return Err(Diagnostic::new(
                        "E_CHARACTER",
                        "unexpected character; use ASCII punctuation / 请检查全角标点或不可见字符",
                        Span {
                            start: base + i,
                            end: base + i + ch.len_utf8(),
                        },
                    ));
                }
            }
            out.push(Token {
                kind,
                span: Span {
                    start: base + begin,
                    end: base + i,
                },
            });
        }
        out.push(Token {
            kind: TokenKind::Newline,
            span: Span {
                start: base + line.len(),
                end: base + line.len(),
            },
        });
        base += raw.len();
    }
    while indents.len() > 1 {
        indents.pop();
        out.push(Token {
            kind: TokenKind::Dedent,
            span: Span {
                start: source.len(),
                end: source.len(),
            },
        });
    }
    out.push(Token {
        kind: TokenKind::Eof,
        span: Span {
            start: source.len(),
            end: source.len(),
        },
    });
    Ok(out)
}

pub fn parse(source: &str, registry: &Registry) -> Result<Ast, Diagnostic> {
    Parser {
        tokens: lex(source, registry)?,
        pos: 0,
        depth: 0,
    }
    .program()
}
struct Parser {
    tokens: Vec<Token>,
    pos: usize,
    depth: usize,
}
impl Parser {
    fn token(&self) -> &Token {
        &self.tokens[self.pos]
    }
    fn at(&self, s: &str) -> bool {
        matches!(&self.token().kind,TokenKind::Word(w)|TokenKind::Symbol(w) if w==s)
    }
    fn eat(&mut self, s: &str) -> bool {
        if self.at(s) {
            self.pos += 1;
            true
        } else {
            false
        }
    }
    fn error(&self, msg: &str) -> Diagnostic {
        Diagnostic::new("E_PARSE", msg, self.token().span)
    }
    fn need(&mut self, s: &str) -> Result<(), Diagnostic> {
        if self.eat(s) {
            Ok(())
        } else {
            Err(self.error(&format!("expected / 需要 '{s}'")))
        }
    }
    fn name(&mut self) -> Result<String, Diagnostic> {
        if let TokenKind::Word(w) = &self.token().kind {
            let w = w.clone();
            self.pos += 1;
            Ok(w)
        } else {
            Err(self.error("expected name / 需要名称"))
        }
    }
    fn newline(&mut self) -> Result<(), Diagnostic> {
        if matches!(self.token().kind, TokenKind::Newline) {
            self.pos += 1;
            Ok(())
        } else {
            let message = if self.at(",") {
                "one value per statement in S0 / 此处请只写一个值，例如一组数组[2, 4, 6]；多次输出请另起行写输出(...)"
            } else {
                "one statement per line / 每行写一条语句；请检查本行多余的内容"
            };
            Err(self.error(message))
        }
    }
    fn ty(&mut self) -> Result<Type, Diagnostic> {
        if self.eat("Array") {
            self.need("<")?;
            self.need("I64")?;
            self.need(">")?;
            Ok(Type::ArrayI64)
        } else {
            match self.name()?.as_str() {
                "I64" => Ok(Type::I64),
                "F64" => Ok(Type::F64),
                "Bool" => Ok(Type::Bool),
                "Unit" => Ok(Type::Unit),
                _ => Err(self.error("unsupported type in S0 / S0 不支持此类型")),
            }
        }
    }
    fn program(mut self) -> Result<Ast, Diagnostic> {
        let mut functions = vec![];
        while !matches!(self.token().kind, TokenKind::Eof) {
            let span = self.token().span;
            self.need("fn")?;
            let name = self.name()?;
            self.need("(")?;
            let mut params = vec![];
            if !self.at(")") {
                loop {
                    let pspan = self.token().span;
                    let mode = if self.eat("mut") {
                        Mode::Mut
                    } else if self.eat("take") {
                        Mode::Take
                    } else {
                        self.eat("read");
                        Mode::Read
                    };
                    let name = self.name()?;
                    self.need(":")?;
                    let ty = self.ty()?;
                    if ty != Type::ArrayI64 && matches!(mode, Mode::Mut | Mode::Take) {
                        return Err(self
                            .error("mut/take parameters require an array / 此参数模式只用于数组"));
                    }
                    let mode = if ty == Type::ArrayI64 {
                        mode
                    } else {
                        Mode::Copy
                    };
                    params.push(Param {
                        name,
                        ty,
                        mode,
                        span: pspan,
                    });
                    if !self.eat(",") {
                        break;
                    }
                }
            }
            self.need(")")?;
            let result = if self.eat("->") {
                self.ty()?
            } else {
                Type::Unit
            };
            let body = self.block()?;
            functions.push(Function {
                name,
                params,
                result,
                body,
                span,
            });
            if functions.len() > 256 {
                return Err(self.error("too many functions / 函数过多"));
            }
        }
        Ok(Ast { functions })
    }
    fn block(&mut self) -> Result<Vec<Stmt>, Diagnostic> {
        self.need(":")?;
        self.newline()?;
        if !matches!(self.token().kind, TokenKind::Indent) {
            return Err(self.error("expected indented block / 需要缩进块"));
        }
        self.pos += 1;
        let mut statements = vec![];
        while !matches!(self.token().kind, TokenKind::Dedent | TokenKind::Eof) {
            statements.push(self.statement()?);
        }
        if !matches!(self.token().kind, TokenKind::Dedent) {
            return Err(self.error("unclosed block / 块未结束"));
        }
        self.pos += 1;
        Ok(statements)
    }
    fn statement(&mut self) -> Result<Stmt, Diagnostic> {
        let span = self.token().span;
        let kind = if self.at("let") || self.at("var") {
            let mutable = self.eat("var");
            if !mutable {
                self.need("let")?;
            }
            let name = self.name()?;
            let annotation = if self.eat(":") {
                Some(self.ty()?)
            } else {
                None
            };
            self.need("=")?;
            let value = self.expr(0)?;
            self.newline()?;
            StmtKind::Bind {
                name,
                mutable,
                annotation,
                value,
            }
        } else if self.eat("return") {
            let value = if matches!(self.token().kind, TokenKind::Newline) {
                None
            } else {
                Some(self.expr(0)?)
            };
            self.newline()?;
            StmtKind::Return(value)
        } else if self.eat("if") {
            let condition = self.expr(0)?;
            let yes = self.block()?;
            let no = if self.eat("else") {
                self.block()?
            } else {
                vec![]
            };
            StmtKind::If { condition, yes, no }
        } else if self.eat("while") {
            let condition = self.expr(0)?;
            let body = self.block()?;
            StmtKind::While { condition, body }
        } else if self.eat("for") {
            let name = self.name()?;
            self.need("in")?;
            let range = self.expr(0)?;
            let ExprKind::Range(start, end) = range.kind else {
                return Err(self.error("for requires a..b / 遍历需要半开整数范围"));
            };
            let body = self.block()?;
            StmtKind::For {
                name,
                start: *start,
                end: *end,
                body,
            }
        } else {
            let expression = self.expr(0)?;
            if self.eat("=") {
                let ExprKind::Name(name) = expression.kind else {
                    return Err(self.error("assign a variable; set(mut data,index,value) updates arrays / 数组更新请使用写入项"));
                };
                let value = self.expr(0)?;
                self.newline()?;
                StmtKind::Assign(name, value)
            } else {
                self.newline()?;
                StmtKind::Expr(expression)
            }
        };
        Ok(Stmt { kind, span })
    }
    fn expr(&mut self, min: u8) -> Result<Expr, Diagnostic> {
        self.depth += 1;
        if self.depth > 64 {
            return Err(self.error("expression nesting limit / 表达式嵌套过深"));
        }
        let span = self.token().span;
        let mut left = if self.eat("take") {
            Expr {
                kind: ExprKind::Access(Mode::Take, self.name()?),
                span,
            }
        } else if self.eat("mut") {
            Expr {
                kind: ExprKind::Access(Mode::Mut, self.name()?),
                span,
            }
        } else if self.eat("-") {
            if let TokenKind::Number(n) = &self.token().kind {
                let text = format!("-{n}");
                self.pos += 1;
                self.number(&text, span)?
            } else {
                Expr {
                    kind: ExprKind::Unary("-".into(), Box::new(self.expr(7)?)),
                    span,
                }
            }
        } else if self.eat("not") {
            Expr {
                kind: ExprKind::Unary("not".into(), Box::new(self.expr(7)?)),
                span,
            }
        } else if self.eat("(") {
            let e = self.expr(0)?;
            self.need(")")?;
            Expr {
                kind: ExprKind::Group(Box::new(e)),
                span,
            }
        } else if self.eat("[") {
            let mut values = vec![];
            if !self.at("]") {
                loop {
                    values.push(self.expr(0)?);
                    if !self.eat(",") {
                        break;
                    }
                }
            }
            self.need("]")?;
            Expr {
                kind: ExprKind::Array(values),
                span,
            }
        } else {
            let t = self.token().clone();
            self.pos += 1;
            match t.kind {
                TokenKind::Number(n) => self.number(&n, t.span)?,
                TokenKind::Text(t) => Expr {
                    kind: ExprKind::Text(t),
                    span,
                },
                TokenKind::Word(n) => Expr {
                    kind: match n.as_str() {
                        "true" => ExprKind::Bool(true),
                        "false" => ExprKind::Bool(false),
                        _ => ExprKind::Name(n),
                    },
                    span,
                },
                _ => {
                    return Err(Diagnostic::new(
                        "E_PARSE",
                        "expected expression / 需要表达式",
                        t.span,
                    ));
                }
            }
        };
        loop {
            if self.eat("(") {
                let ExprKind::Name(name) = left.kind else {
                    return Err(self.error("only named functions in S0 / S0 只调用命名函数"));
                };
                let mut args = vec![];
                if !self.at(")") {
                    loop {
                        args.push(self.expr(0)?);
                        if !self.eat(",") {
                            break;
                        }
                    }
                }
                self.need(")")?;
                left = Expr {
                    kind: ExprKind::Call(name, args),
                    span,
                };
                validate_expression(&left)?;
                continue;
            }
            if self.eat("[") {
                let index = self.expr(0)?;
                self.need("]")?;
                left = Expr {
                    kind: ExprKind::Index(Box::new(left), Box::new(index)),
                    span,
                };
                validate_expression(&left)?;
                continue;
            }
            let op = match &self.token().kind {
                TokenKind::Symbol(s) | TokenKind::Word(s) => s.clone(),
                _ => break,
            };
            let p = match op.as_str() {
                ".." => 1,
                "or" => 2,
                "and" => 3,
                "==" | "!=" | "<" | "<=" | ">" | ">=" => 4,
                "+" | "-" => 5,
                "*" | "/" | "%" => 6,
                _ => break,
            };
            if p < min {
                break;
            }
            self.pos += 1;
            if p == 4
                && matches!(&left.kind,ExprKind::Binary(o,_,_) if ["==","!=","<","<=",">",">="].contains(&o.as_str()))
            {
                return Err(self.error("group chained comparisons / 比较需明确分组"));
            }
            let right = self.expr(p + 1)?;
            left = Expr {
                kind: if op == ".." {
                    ExprKind::Range(Box::new(left), Box::new(right))
                } else {
                    ExprKind::Binary(op, Box::new(left), Box::new(right))
                },
                span,
            };
            validate_expression(&left)?;
        }
        validate_expression(&left)?;
        self.depth -= 1;
        Ok(left)
    }
    fn number(&self, n: &str, span: Span) -> Result<Expr, Diagnostic> {
        let kind = if n.contains(['.', 'e', 'E']) {
            let value = n.parse::<f64>().map_err(|_| {
                Diagnostic::new("E_LITERAL", "invalid F64 literal / 浮点字面量无效", span)
            })?;
            if !value.is_finite() {
                return Err(Diagnostic::new(
                    "E_LITERAL",
                    "F64 literal outside finite range / 浮点字面量超范围",
                    span,
                ));
            }
            ExprKind::Float(value)
        } else {
            ExprKind::Int(n.parse().map_err(|_| {
                Diagnostic::new("E_LITERAL", "integer outside I64 / 整数字面量超范围", span)
            })?)
        };
        Ok(Expr { kind, span })
    }
}
