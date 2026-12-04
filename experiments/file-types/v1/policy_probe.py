"""Experimental D02/D13 policy only. Not imported by the CCL compiler."""
import re
import tomllib
import unicodedata
from pathlib import PurePosixPath

LOCALES = {"en", "zh-CN"}  # Installed S0 packs, not all future locales.


class PolicyError(ValueError):
    def __init__(self, code, message, start=0, end=0):
        super().__init__(message)
        self.code, self.start, self.end = code, start, end


def file_kind(path):
    suffix = PurePosixPath(path.replace("\\", "/")).suffix.lower()
    kinds = {".cclng": "source", ".ccir": "core-ir"}
    if suffix not in kinds:
        raise PolicyError("E_FILETYPE", "unknown suffix; no content/locale guessing")
    return kinds[suffix]


def validate_input(command, path):
    expected = "core-ir" if command == "check-ir" else "source"
    if file_kind(path) != expected:
        raise PolicyError("E_INPUT_KIND", "source and Core IR commands require different input kinds")
    return expected


def select_locale(data, cli=None, project=None):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise PolicyError("E_ENCODING", "source must be UTF-8", e.start, e.end) from e
    bom = text.startswith("\ufeff")
    view = text[1:] if bom else text
    lines = view.splitlines(keepends=True)
    candidates = [i for i,line in enumerate(lines) if line.lstrip().lower().startswith("#!ccl")]
    if len(candidates) > 1:
        raise PolicyError("E_LOCALE_DUPLICATE", "only one directive is allowed")
    header = None
    span = None
    if candidates:
        i = candidates[0]
        offset = (3 if bom else 0) + sum(len(s.encode("utf-8")) for s in lines[:i])
        if i != 0:
            raise PolicyError("E_LOCALE_POSITION", "directive must occupy the first line", offset, offset+len(lines[i].encode("utf-8")))
        line = lines[0].rstrip("\r\n")
        match = re.fullmatch(r"#!ccl +locale=([A-Za-z0-9-]+)[ \t]*", line)
        if not match:
            raise PolicyError("E_LOCALE_DIRECTIVE", "expected #!ccl locale=<installed-tag>", offset, offset+len(line.encode("utf-8")))
        header = match[1]
        begin = offset+len(line[:match.start(1)].encode("utf-8"))
        span = {"start": begin, "end": begin+len(header.encode("utf-8"))}
    for value in [header, cli, project]:
        if value is not None and (not isinstance(value, str) or value not in LOCALES):
            raise PolicyError("E_LOCALE_UNKNOWN", "unknown or incorrectly cased installed locale", **(span or {}))
    if header is not None:
        if cli is not None and cli != header:
            raise PolicyError("E_LOCALE_CONFLICT", "explicit CLI locale conflicts with file directive", **span)
        return {"locale": header, "origin": "file", "directive_value_span": span, "bom": bom}
    if cli is not None:
        return {"locale": cli, "origin": "cli", "directive_value_span": None, "bom": bom}
    if project is not None:
        return {"locale": project, "origin": "project", "directive_value_span": None, "bom": bom}
    raise PolicyError("E_LOCALE_MISSING", "provide project default, file directive or explicit CLI locale")


def manifest_default(data):
    """Candidate minimal schema, not CCL package discovery or a full manifest."""
    try:
        value = tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise PolicyError("E_MANIFEST_SYNTAX", "manifest must be valid UTF-8 TOML") from e
    if set(value) - {"manifest_version", "package", "source"} or value.get("manifest_version") != 1:
        raise PolicyError("E_MANIFEST_SCHEMA", "unsupported candidate manifest version/field")
    if not isinstance(value.get("package", {}), dict) or set(value.get("package", {})) - {"name", "version", "language_version"}:
        raise PolicyError("E_MANIFEST_SCHEMA", "unknown candidate package field")
    source = value.get("source", {})
    if not isinstance(source, dict) or set(source) - {"directory", "default_locale"}:
        raise PolicyError("E_MANIFEST_SCHEMA", "unknown candidate source field")
    locale = source.get("default_locale")
    if locale is not None and (not isinstance(locale, str) or locale not in LOCALES):
        raise PolicyError("E_LOCALE_UNKNOWN", "manifest requests an unavailable locale")
    return locale


def path_key(path):
    """Conservative portable project collision key. Never rename the OS path."""
    parts = path.replace("\\", "/").split("/")
    for part in parts:
        if not part or part in (".", "..") or part[-1] in (" ", "."):
            raise PolicyError("E_FILENAME", "invalid or nonportable path component")
        if any(c in '<>:"|?*' or ord(c) < 32 for c in part):
            raise PolicyError("E_FILENAME", "reserved path character")
        stem = part.split(".", 1)[0].upper()
        if stem in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"(?:COM|LPT)[1-9¹²³]", stem):
            raise PolicyError("E_FILENAME", "reserved Windows device basename")
    return "/".join(unicodedata.normalize("NFC", p).casefold() for p in parts)


def collision_check(paths):
    seen = {}
    for original in paths:
        key = path_key(original)
        if key in seen:
            raise PolicyError("E_FILENAME_COLLISION", f"portable identity collision: {seen[key]} / {original}")
        seen[key] = original
    # Representative adversarial skeleton only. This is NOT UTS #39 conformance.
    sketch = str.maketrans({"а":"a", "е":"e", "о":"o", "р":"p", "с":"c", "х":"x"})
    seen = {}
    for original in paths:
        key = path_key(original).translate(sketch)
        if key in seen:
            raise PolicyError("E_FILENAME_CONFUSABLE_PROBE", "representative Latin/Cyrillic filename confusable")
        seen[key] = original
    return True
