"""Package tracked review sources and evidence without sweeping unpublished directories."""
from pathlib import Path
import hashlib
import json
import zipfile
import argparse
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "target/review"
DEST.mkdir(parents=True, exist_ok=True)
# Use only the tracked set. A local research directory may contain unpublished work.
names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8")
paths = [ROOT / name for name in names.split("\0") if name]
parser=argparse.ArgumentParser()
parser.add_argument("--name",default="CCL-v2-review.zip")
options=parser.parse_args()
if Path(options.name).name != options.name or not options.name.endswith(".zip"):
    parser.error("name must be a .zip filename without directories")
archive = DEST / options.name
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(paths):
        z.write(p,p.relative_to(ROOT))
with archive.open("rb") as source:
    digest = hashlib.file_digest(source, "sha256").hexdigest()
manifest = dict(archive=str(archive), sha256=digest, entries=len(paths), bytes=archive.stat().st_size,
                excludes=["untracked files", "Git metadata"], scope="tracked worktree paths only, including archived contracts and evidence")
manifest_path = archive.with_suffix(".manifest.json")
manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
print(json.dumps(manifest,ensure_ascii=False))
