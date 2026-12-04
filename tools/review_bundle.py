"""Package review sources and evidence; exclude tools, credentials, Git metadata and binaries."""
from pathlib import Path
import hashlib
import json
import zipfile
import argparse

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "target/review"
DEST.mkdir(parents=True, exist_ok=True)
paths = [p for name in ["compiler", "runtime", "tests", "examples", "locales", "experiments", "benchmarks", "docs", "tools", ".cargo"] for p in (ROOT/name).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
paths += [ROOT/name for name in ["README.md", "SPEC.md", "AGENTS.md", "CCL_语言与编译器技术规范_v0.1.md", "CCL_文件命名与扩展名规范_v0.1.md", "Cargo.toml", "Cargo.lock", "rust-toolchain.toml", ".gitignore", ".gitattributes"]]
parser=argparse.ArgumentParser()
parser.add_argument("--name",default="CCL-S0-review.zip")
options=parser.parse_args()
if Path(options.name).name != options.name or not options.name.endswith(".zip"):
    parser.error("name must be a .zip filename without directories")
archive = DEST / options.name
with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(paths):
        z.write(p,p.relative_to(ROOT))
manifest = dict(archive=str(archive), sha256=hashlib.sha256(archive.read_bytes()).hexdigest(), entries=len(paths), bytes=archive.stat().st_size,
                excludes=[".tools", ".git", "target binaries", "credentials"], scope="source, build recipe, examples, all requested linked review files and actual evidence")
manifest_path=DEST/"bundle-manifest.json" if options.name=="CCL-S0-review.zip" else archive.with_suffix(".manifest.json")
manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
print(json.dumps(manifest,ensure_ascii=False))
