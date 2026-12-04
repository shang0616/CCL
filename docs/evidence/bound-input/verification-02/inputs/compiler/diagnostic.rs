use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Span {
    pub start: usize,
    pub end: usize,
}

#[derive(Clone, Debug, Serialize)]
pub struct InputLocation {
    pub file: Option<String>,
    pub line: Option<usize>,
}

#[derive(Clone, Debug, Serialize)]
pub struct Diagnostic {
    pub code: String,
    pub message: String,
    pub span: Span,
    pub trace: Vec<Span>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub input: Option<InputLocation>,
}

impl Diagnostic {
    pub fn new(code: &str, message: impl Into<String>, span: Span) -> Self {
        Self {
            code: code.into(),
            message: message.into(),
            span,
            trace: vec![],
            input: None,
        }
    }
    pub fn render(&self, source: &str, path: &str) -> String {
        let offset = self.span.start.min(source.len());
        let prefix = source.get(..offset).unwrap_or("");
        let line = prefix.bytes().filter(|b| *b == b'\n').count() + 1;
        let start = prefix.rfind('\n').map_or(0, |n| n + 1);
        let column_text = source.get(start..offset).unwrap_or("");
        let column_text = if start == 0 {
            column_text.strip_prefix('\u{feff}').unwrap_or(column_text)
        } else {
            column_text
        };
        let col = column_text.chars().count() + 1;
        let text = source.lines().nth(line - 1).unwrap_or("");
        let text = if line == 1 {
            text.strip_prefix('\u{feff}').unwrap_or(text)
        } else {
            text
        };
        let mut result = format!(
            "{path}:{line}:{col}: error[{}]: {}\n  {text}\n  {}^",
            self.code,
            self.message,
            " ".repeat(col.saturating_sub(1))
        );
        for site in self.trace.iter().rev() {
            let n = source
                .get(..site.start)
                .unwrap_or("")
                .bytes()
                .filter(|b| *b == b'\n')
                .count()
                + 1;
            result.push_str(&format!("\n  called from / 调用于 {path}:{n}"));
        }
        if let Some(input) = &self.input {
            if let Some(file) = &input.file {
                result.push_str(&format!("\n  data file / 数据文件: {file}"));
                if let Some(line) = input.line {
                    result.push_str(&format!("; data line / 数据行: {line}"));
                }
            }
        }
        result
    }
}
