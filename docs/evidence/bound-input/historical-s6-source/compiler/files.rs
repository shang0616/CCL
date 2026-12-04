//! File kinds, bounded UTF-8 reading and locale policy (RFC 0002 v2).
use crate::diagnostic::{Diagnostic, Span};
use crate::syntax::Registry;
use serde::Deserialize;
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};

pub const SOURCE_BYTES: usize = 1_048_576;
pub const IR_BYTES: usize = 16 * 1_048_576;
pub const MANIFEST_BYTES: usize = 65_536;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Kind {
    Source,
    LegacySource,
    CoreIr,
}
#[derive(Debug)]
pub struct Failure {
    pub diagnostic: Diagnostic,
    pub path: PathBuf,
    pub source: String,
}
impl Failure {
    pub fn new(
        path: &Path,
        source: &str,
        code: &str,
        message: impl Into<String>,
        span: Span,
    ) -> Self {
        Self {
            diagnostic: Diagnostic::new(code, message, span),
            path: path.into(),
            source: source.into(),
        }
    }
}
pub fn kind(path: &Path) -> Result<Kind, Diagnostic> {
    match path
        .extension()
        .and_then(|s| s.to_str())
        .map(str::to_ascii_lowercase)
        .as_deref()
    {
        Some("cclng") => Ok(Kind::Source),
        Some("ccl") => Ok(Kind::LegacySource),
        Some("ccir") => Ok(Kind::CoreIr),
        _ => Err(Diagnostic::new(
            "E_FILETYPE",
            "expected .cclng source or .ccir IR / 无法识别文件类型，请使用.cclng源码或.ccir IR",
            Span::default(),
        )),
    }
}
pub fn validate_kind(path: &Path, ir: bool, legacy_ir: bool) -> Result<Kind, Diagnostic> {
    let recognized = kind(path);
    match recognized {
        Ok(k @ (Kind::Source | Kind::LegacySource)) if !ir => Ok(k),
        Ok(Kind::CoreIr) if ir => Ok(Kind::CoreIr),
        Ok(_) => Err(Diagnostic::new(
            "E_INPUT_KIND",
            "source commands require source; check-ir requires IR / 源码和IR文件不能混用",
            Span::default(),
        )),
        Err(_)
            if ir
                && legacy_ir
                && matches!(
                    path.extension().and_then(|s| s.to_str()),
                    Some("json" | "log")
                ) =>
        {
            Ok(Kind::CoreIr)
        }
        Err(e) => Err(e),
    }
}
pub fn read_utf8(path: &Path, limit: usize) -> Result<String, Failure> {
    let io_error =
        |e: std::io::Error| Failure::new(path, "", "E_IO", e.to_string(), Span::default());
    let file = File::open(path).map_err(io_error)?;
    let mut bytes = Vec::new();
    file.take(limit as u64 + 1)
        .read_to_end(&mut bytes)
        .map_err(io_error)?;
    if bytes.len() > limit {
        return Err(Failure::new(
            path,
            "",
            "E_SOURCE_LIMIT",
            format!("input exceeds {limit} bytes / 输入超过大小上限"),
            Span::default(),
        ));
    }
    String::from_utf8(bytes).map_err(|e| {
        let start = e.utf8_error().valid_up_to();
        let end = start + e.utf8_error().error_len().unwrap_or(1);
        Failure::new(
            path,
            &String::from_utf8_lossy(e.as_bytes()),
            "E_ENCODING",
            "input must be UTF-8 / 文件必须使用UTF-8编码",
            Span { start, end },
        )
    })
}
#[derive(Debug)]
pub struct Metadata {
    pub locale: Option<String>,
    pub value_span: Span,
    pub prepared: String,
}
pub fn metadata(source: &str) -> Result<Metadata, Diagnostic> {
    let bom = if source.starts_with('\u{feff}') { 3 } else { 0 };
    let mut candidates = Vec::new();
    let mut base = bom;
    for (line_no, raw) in source[bom..].split_inclusive('\n').enumerate() {
        let line = raw.trim_end_matches(['\r', '\n']);
        if line
            .trim_start_matches([' ', '\t'])
            .to_ascii_lowercase()
            .starts_with("#!ccl")
        {
            candidates.push((line_no, base, line));
        }
        base += raw.len();
    }
    let mut prepared = source.as_bytes().to_vec();
    let mut locale = None;
    let mut value_span = Span::default();
    if candidates.len() > 1 {
        let (_, start, line) = candidates[1];
        return Err(Diagnostic::new(
            "E_LOCALE_DUPLICATE",
            "only one locale directive / 文件只能有一条语言指令",
            Span {
                start,
                end: start + line.len(),
            },
        ));
    }
    if let Some(&(line_no, start, line)) = candidates.first() {
        let span = Span {
            start,
            end: start + line.len(),
        };
        if line_no != 0 {
            return Err(Diagnostic::new(
                "E_LOCALE_POSITION",
                "locale directive must be on the first line / 语言指令必须位于首行",
                span,
            ));
        }
        let value = line
            .strip_prefix("#!ccl")
            .filter(|s| s.starts_with(' '))
            .and_then(|s| s.trim_start_matches(' ').strip_prefix("locale="))
            .map(|s| s.trim_end_matches([' ', '\t']))
            .filter(|s| !s.is_empty() && s.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-'));
        let Some(value) = value else {
            return Err(Diagnostic::new(
                "E_LOCALE_DIRECTIVE",
                "expected #!ccl locale=en or zh-CN / 语言指令格式错误",
                span,
            ));
        };
        // The tag is the final non-whitespace value, not a substring search.
        let tag_start = start + line.trim_end_matches([' ', '\t']).len() - value.len();
        value_span = Span {
            start: tag_start,
            end: tag_start + value.len(),
        };
        valid_locale(value, value_span)?;
        locale = Some(value.to_string());
        prepared[start..start + line.len()].fill(b' ');
    }
    Ok(Metadata {
        locale,
        value_span,
        prepared: String::from_utf8(prepared).expect("metadata masking preserves UTF-8"),
    })
}
fn valid_locale(value: &str, span: Span) -> Result<(), Diagnostic> {
    Registry::load(value).map(|_| ()).map_err(|_| {
        Diagnostic::new(
            "E_LOCALE_UNKNOWN",
            format!("unknown locale '{value}'; installed en, zh-CN / 未安装该语言包（区分大小写）"),
            span,
        )
    })
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Manifest {
    manifest_version: u32,
    package: Option<Package>,
    source: Option<SourceSection>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Package {
    name: Option<String>,
    version: Option<String>,
    language_version: Option<String>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct SourceSection {
    directory: Option<String>,
    default_locale: Option<toml::Spanned<String>>,
}
fn manifest_locale(path: &Path) -> Result<Option<String>, Failure> {
    let raw = read_utf8(path, MANIFEST_BYTES)?;
    let error = |code: &str, e: toml::de::Error| {
        let span = e.span().map_or(Span::default(), |s| Span {
            start: s.start,
            end: s.end,
        });
        Failure::new(path, &raw, code, e.to_string(), span)
    };
    let _: toml::Value = toml::from_str(&raw).map_err(|e| error("E_MANIFEST_SYNTAX", e))?;
    let manifest: Manifest = toml::from_str(&raw).map_err(|e| error("E_MANIFEST_SCHEMA", e))?;
    if manifest.manifest_version != 1 {
        return Err(Failure::new(
            path,
            &raw,
            "E_MANIFEST_SCHEMA",
            "supported manifest_version = 1 / 不支持此清单版本",
            Span::default(),
        ));
    }
    if let Some(package) = manifest.package {
        let _ = (package.name, package.version);
        if package
            .language_version
            .as_deref()
            .is_some_and(|v| v != "0.1")
        {
            return Err(Failure::new(
                path,
                &raw,
                "E_MANIFEST_SCHEMA",
                "supported language_version = 0.1",
                Span::default(),
            ));
        }
    }
    if let Some(section) = manifest.source {
        let _ = section.directory; // Stored schema only; no module/directory inference.
        if let Some(value) = section.default_locale {
            let range = value.span();
            valid_locale(
                value.get_ref(),
                Span {
                    start: range.start,
                    end: range.end,
                },
            )
            .map_err(|diagnostic| Failure {
                diagnostic,
                path: path.into(),
                source: raw.clone(),
            })?;
            return Ok(Some(value.into_inner()));
        }
    }
    Ok(None)
}
pub fn discover_project(
    input: &Path,
    project: Option<&Path>,
    no_project: bool,
) -> Result<Option<PathBuf>, Failure> {
    if let Some(p) = project {
        return Ok(Some(if p.is_dir() {
            p.join("ccl.toml")
        } else {
            p.into()
        }));
    }
    if no_project {
        return Ok(None);
    }
    let actual = fs::canonicalize(input)
        .map_err(|e| Failure::new(input, "", "E_IO", e.to_string(), Span::default()))?;
    let mut directory = actual.parent();
    while let Some(dir) = directory {
        let candidate = dir.join("ccl.toml");
        if candidate.exists() {
            return Ok(Some(candidate));
        }
        if dir.join(".git").exists() {
            break;
        }
        directory = dir.parent();
    }
    Ok(None)
}
pub struct SourceInput {
    pub original: String,
    pub prepared: String,
    pub locale: String,
    pub locale_origin: &'static str,
}
pub fn load_source(
    path: &Path,
    kind: Kind,
    cli: Option<&str>,
    project: Option<&Path>,
    no_project: bool,
) -> Result<SourceInput, Failure> {
    let original = read_utf8(path, SOURCE_BYTES)?;
    let at_source = |diagnostic| Failure {
        diagnostic,
        path: path.into(),
        source: original.clone(),
    };
    let meta = metadata(&original).map_err(at_source)?;
    if let Some(value) = cli {
        valid_locale(value, Span::default()).map_err(at_source)?;
    }
    let project_path = discover_project(path, project, no_project)?;
    let default = project_path
        .as_deref()
        .map(manifest_locale)
        .transpose()?
        .flatten();
    let (locale, origin) = if let Some(value) = meta.locale {
        if cli.is_some_and(|c| c != value) {
            return Err(at_source(Diagnostic::new(
                "E_LOCALE_CONFLICT",
                format!(
                    "file locale={value}, explicit CLI locale={} / 文件声明与命令行语言冲突",
                    cli.unwrap()
                ),
                meta.value_span,
            )));
        }
        (value, "file")
    } else if let Some(value) = cli {
        (value.into(), "cli")
    } else if let Some(value) = default {
        (value, "project")
    } else if kind == Kind::LegacySource {
        ("en".into(), "legacy-default")
    } else {
        return Err(at_source(Diagnostic::new(
            "E_LOCALE_MISSING",
            "provide #!ccl locale=zh-CN, --locale or ccl.toml / 缺少语言配置，请添加文件首行语言指令、命令行参数或项目默认值",
            Span::default(),
        )));
    };
    Ok(SourceInput {
        original,
        prepared: meta.prepared,
        locale,
        locale_origin: origin,
    })
}
pub fn write_ir(path: &Path, bytes: &[u8]) -> Result<(), Failure> {
    if kind(path).ok() != Some(Kind::CoreIr) {
        return Err(Failure::new(
            path,
            "",
            "E_OUTPUT_KIND",
            "IR output path must end in .ccir / IR输出路径必须以.ccir结尾",
            Span::default(),
        ));
    }
    let mut file = OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|e| {
            let code = if e.kind() == std::io::ErrorKind::AlreadyExists {
                "E_OUTPUT_EXISTS"
            } else {
                "E_IO"
            };
            Failure::new(
                path,
                "",
                code,
                format!("{e} / 不覆盖已有输出文件"),
                Span::default(),
            )
        })?;
    if let Err(e) = file.write_all(bytes).and_then(|_| file.flush()) {
        drop(file);
        let cleanup = fs::remove_file(path).err();
        return Err(Failure::new(
            path,
            "",
            "E_IO",
            format!("{e}; incomplete-output cleanup: {cleanup:?}"),
            Span::default(),
        ));
    }
    Ok(())
}
