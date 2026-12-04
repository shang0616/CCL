"""Package review sources and evidence; exclude tools, credentials, Git metadata and binaries."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "target/review"
DEST.mkdir(parents=True, exist_ok=True)
paths = [p for name in ["compiler", "runtime", "tests", "examples", "locales", "experiments", "benchmarks", "docs", "tools", ".cargo"] for p in (ROOT/name).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
paths += [ROOT/name for name in ["README.md", "SPEC.md", "AGENTS.md", "CCL_语言与编译器技术规范_v0.1.md", "Cargo.toml", "Cargo.lock", "rust-toolchain.toml", ".gitignore", ".gitattributes"]]
archive = DEST / "CCL-S0-review.zip"
with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(paths):
        z.write(p,p.relative_to(ROOT))
manifest = dict(archive=str(archive), sha256=hashlib.sha256(archive.read_bytes()).hexdigest(), entries=len(paths), bytes=archive.stat().st_size,
                excludes=[".tools", ".git", "target binaries", "credentials"], scope="source, build recipe, examples, all requested linked review files and actual evidence")
(DEST/"bundle-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
print(json.dumps(manifest,ensure_ascii=False))
