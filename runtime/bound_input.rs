//! RFC 0004: one explicitly host-bound, read-only integer dataset, not general IO.
use crate::diagnostic::{Diagnostic, InputLocation, Span};
use std::{fs::File, io::Read, path::PathBuf, rc::Rc};

pub const MAX_INPUT_BYTES: usize = 1_048_576;
pub const MAX_INPUT_ELEMENTS: usize = 10_000;

pub struct BoundInput {
    path: Option<PathBuf>,
    snapshot: Option<Rc<Vec<u8>>>,
}

impl BoundInput {
    /// Same lazy validation as the file port. The caller transfers ownership
    /// and cannot change the bytes between two reads in one execution.
    pub(crate) fn from_bytes(bytes: Vec<u8>) -> Self {
        Self {
            path: None,
            snapshot: Some(Rc::new(bytes)),
        }
    }

    pub fn new(path: Option<PathBuf>) -> Self {
        Self {
            path,
            snapshot: None,
        }
    }

    pub fn locate(&self, mut error: Diagnostic, line: Option<usize>) -> Diagnostic {
        error.input = Some(InputLocation {
            file: self.path.as_ref().map(|p| p.to_string_lossy().into_owned()),
            line,
        });
        error
    }

    pub fn error(&self, code: &str, message: &str, span: Span, line: Option<usize>) -> Diagnostic {
        self.locate(Diagnostic::new(code, message, span), line)
    }

    pub fn snapshot(&mut self, span: Span) -> Result<Rc<Vec<u8>>, Diagnostic> {
        if let Some(bytes) = &self.snapshot {
            if bytes.len() > MAX_INPUT_BYTES {
                return Err(self.error(
                    "E_INPUT_BYTES",
                    "输入超过1048576字节上限 / input byte limit",
                    span,
                    None,
                ));
            }
            return Ok(Rc::clone(bytes));
        }
        let path = self.path.as_ref().ok_or_else(|| {
            self.error(
                "E_INPUT_UNBOUND",
                "没有绑定输入文件 / no host input bound",
                span,
                None,
            )
        })?;
        let io_error = || {
            self.error(
                "E_INPUT_IO",
                "无法读取绑定的普通数据文件 / cannot read bound regular file",
                span,
                None,
            )
        };
        if !std::fs::metadata(path).map_err(|_| io_error())?.is_file() {
            return Err(io_error());
        }
        let mut file = File::open(path).map_err(|_| io_error())?;
        let mut bytes = Vec::new();
        bytes.try_reserve_exact(MAX_INPUT_BYTES + 1).map_err(|_| {
            self.error(
                "E_ALLOC",
                "输入字节缓冲区分配失败 / input buffer allocation failed",
                span,
                None,
            )
        })?;
        bytes.resize(MAX_INPUT_BYTES + 1, 0);
        let mut used = 0;
        while used < bytes.len() {
            match file.read(&mut bytes[used..]) {
                Ok(0) => break,
                Ok(n) => used += n,
                Err(e) if e.kind() == std::io::ErrorKind::Interrupted => continue,
                Err(_) => return Err(io_error()),
            }
        }
        if used > MAX_INPUT_BYTES {
            return Err(self.error(
                "E_INPUT_BYTES",
                "输入超过1048576字节上限 / input byte limit",
                span,
                None,
            ));
        }
        bytes.truncate(used);
        let bytes = Rc::new(bytes);
        self.snapshot = Some(Rc::clone(&bytes));
        Ok(bytes)
    }

    pub fn validate(&self, bytes: &[u8], span: Span) -> Result<usize, Diagnostic> {
        if let Err(error) = std::str::from_utf8(bytes) {
            let line = bytes[..error.valid_up_to()]
                .iter()
                .filter(|b| **b == b'\n')
                .count()
                + 1;
            return Err(self.error(
                "E_INPUT_ENCODING",
                "数据不是有效UTF-8 / invalid UTF-8 input",
                span,
                Some(line),
            ));
        }
        let mut count = 0;
        for (index, line) in lines(bytes).enumerate() {
            parse_integer(line)
                .map_err(|code| self.error(code, input_message(code), span, Some(index + 1)))?;
            count += 1;
            if count > MAX_INPUT_ELEMENTS {
                return Err(self.error(
                    "E_INPUT_ELEMENTS",
                    "输入超过10000个元素上限 / input element limit",
                    span,
                    Some(index + 1),
                ));
            }
        }
        if count == 0 {
            return Err(self.error(
                "E_INPUT_EMPTY",
                "没有可统计的数据 / no data to summarize",
                span,
                None,
            ));
        }
        Ok(count)
    }
}

pub fn lines(bytes: &[u8]) -> impl Iterator<Item = &[u8]> {
    let bytes = bytes.strip_prefix(&[0xef, 0xbb, 0xbf]).unwrap_or(bytes);
    bytes.split_inclusive(|b| *b == b'\n').map(|line| {
        if let Some(line) = line.strip_suffix(b"\n") {
            line.strip_suffix(b"\r").unwrap_or(line)
        } else {
            line
        }
    })
}

pub fn input_message(code: &str) -> &'static str {
    match code {
        "E_INPUT_RANGE" => "数据整数超出I64范围 / input integer outside I64",
        _ => {
            "数据行须为一个十进制整数，不能留空或含其他内容 / expected one decimal integer per line"
        }
    }
}

pub fn parse_integer(line: &[u8]) -> Result<i64, &'static str> {
    let start = line
        .iter()
        .position(|b| !matches!(*b, b' ' | b'\t'))
        .unwrap_or(line.len());
    let end = line
        .iter()
        .rposition(|b| !matches!(*b, b' ' | b'\t'))
        .map_or(start, |i| i + 1);
    let line = &line[start..end];
    let (negative, digits) = match line.first() {
        Some(b'-') => (true, &line[1..]),
        Some(b'+') => (false, &line[1..]),
        _ => (false, line),
    };
    if digits.is_empty() || !digits.iter().all(u8::is_ascii_digit) {
        return Err("E_INPUT_LINE");
    }
    let limit = if negative {
        (i64::MAX as u64) + 1
    } else {
        i64::MAX as u64
    };
    let mut value = 0u64;
    for digit in digits {
        let digit = u64::from(*digit - b'0');
        if value > (limit - digit) / 10 {
            return Err("E_INPUT_RANGE");
        }
        value = value * 10 + digit;
    }
    Ok(if negative && value == limit {
        i64::MIN
    } else if negative {
        -(value as i64)
    } else {
        value as i64
    })
}
