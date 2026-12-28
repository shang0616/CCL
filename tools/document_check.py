"""Read-only v2 governance, tracked local links and archive integrity. Run inside a full clone."""
import argparse
from pathlib import Path
import hashlib
import json
import posixpath
import re
import subprocess
import sys
from urllib.parse import unquote

import traceability

ROOT = Path(__file__).resolve().parents[1]
BASE = "e1c1fc88af74ab24a7c1e5b2fc79c973ae9c3b056da2f43f02442ca42e6d0a2f"
HISTORY = "docs/history/v1/manifest.json"
ENTRY = {"AGENTS.md", "README.md", "SPEC.md", "docs/planning/current.md"}
SNAPSHOTS = ("docs/evidence/experience-recovery/eol-review-01/before/",
             "docs/evidence/experience-attribution/prior-review-source/",
             "docs/evidence/e1-v0.1/freeze/inputs/")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def resolve(origin, target):
    path = unquote(target.partition("#")[0].strip("<>"))
    if not path:
        return origin
    return posixpath.normpath(posixpath.join(posixpath.dirname(origin), path))


def original(name):
    if name == "docs/evidence/m0/as-run/m0.md.txt":
        return "docs/planning/m0.md"
    if name == "docs/evidence/m0/as-run/SPEC.md.txt":
        return "SPEC.md"
    for prefix in SNAPSHOTS:
        if name.startswith(prefix):
            return name[len(prefix):]
    if name.startswith("docs/evidence/") and "/prior-review-source/" in name:
        return name.split("/prior-review-source/")[1].removesuffix(".txt")
    if name.startswith("docs/evidence/") and "/snapshot/docs/cognition/" in name:
        return "docs/cognition/" + posixpath.basename(name)
    return name


def check_links(name, text, available, headings):
    count = 0
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if "://" in target or target.startswith("mailto:"):
            continue
        dest = resolve(name, target)
        count += 1
        if dest not in available:
            raise ValueError(f"{name}: untracked or missing link {target}")
        anchor = unquote(target.partition("#")[2])
        if anchor and dest.endswith(".md") and anchor.casefold() not in headings(dest):
            raise ValueError(f"{name}: missing heading {target}")
    return count


def check_archive(info, names):
    if info["revision"] != BASE or info["status"] != "ARCHIVE_ONLY":
        raise ValueError("incorrect v1 archive identity or authority")
    # Match both the original Git blob and the working file, even for relocated copies.
    tree = git("ls-tree", "-rz", BASE, "--", "docs", "AGENTS.md", "README.md", "SPEC.md",
               "CCL_语言与编译器技术规范_v0.1.md", "CCL_文件命名与扩展名规范_v0.1.md")
    blobs = {}
    evidence_count = 0
    for row in tree.split("\0"):
        if not row:
            continue
        meta, path = row.split("\t", 1)
        if path.startswith("docs/evidence/"):
            evidence_count += 1
        else:
            blobs[path] = meta.split()[-1]
    if set(blobs) != set(info["files"]):
        raise ValueError("incomplete archive manifest")
    for source, item in info["files"].items():
        path = item["path"]
        if path not in names:
            raise ValueError(f"archive file missing from index: {path}")
        data = (ROOT / path).read_bytes()
        header = f"blob {len(data)}\0".encode()
        if (hashlib.sha256(data).hexdigest() != item["sha256"]
                or hashlib.sha256(header + data).hexdigest() != blobs[source]):
            raise ValueError(f"v1 digest mismatch: {source}")
    redirects = {p for p in blobs if p.endswith(".md") and p not in ENTRY
                 and p != "docs/traceability/requirements.md" and p != info["files"][p]["path"]
                 and p not in info["reading_copies"]}
    if redirects != set(info["redirects"]):
        raise ValueError("missing archive redirects")
    for name in redirects:
        stub = (ROOT / name).read_text("utf-8")
        targets = {resolve(name, t) for t in re.findall(r"\]\(([^)]+)\)", stub)}
        if "ARCHIVE_ONLY" not in stub or not {"SPEC.md", info["files"][name]["path"]} <= targets:
            raise ValueError(f"wrong archive redirect: {name}")
    for name in info["reading_copies"]:
        text = (ROOT / name).read_text("utf-8")
        links = {resolve(name, t) for t in re.findall(r"\]\(([^)]+)\)", text)}
        if "ARCHIVE_ONLY" not in text or info["files"][name]["path"] not in links:
            raise ValueError(f"missing archive reader attribution: {name}")
    assets = (ROOT / "docs/history/local-assets.md").read_text("utf-8")
    for name, item in info["local_only"].items():
        path = ROOT / name
        sha = item["sha256"]
        section = assets.partition("### " + item["anchor"] + "\n")[2].split("### ")[0]
        if name not in section or (sha and sha not in section):
            raise ValueError(f"unindexed local reference: {name}")
        if path.exists():
            actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
            if actual != sha:
                raise ValueError(f"local archive drift: {name}")
    if git("rev-parse", BASE + ":docs/evidence").strip() != info["evidence_tree"]:
        raise ValueError("wrong evidence tree")
    # A later batch can add files. Deletions, replacement and staged edits are all checked.
    for mode in ([], ["--cached"]):
        changed = git("diff", *mode, "--no-renames", "--name-only", "-z",
                      "--diff-filter=DMRTXUB", BASE, "--", "docs/evidence")
        if changed:
            raise ValueError("v1 evidence drift: " + changed.split("\0")[0])
    return evidence_count


def include_inputs(names, require_tracked):
    # Only inputs already verified against the versioned source map may be drafts.
    pending = sorted(set(traceability.input_files()) - names)
    if pending and require_tracked:
        raise ValueError("untracked v2 inputs: " + ", ".join(pending))
    return pending


def check_entry(name, text, redirects):
    if ("第二代" not in text or (name != "SPEC.md" and "SPEC.md" not in text)
            or any(old in text for old in redirects)):
        raise ValueError(f"entry must refer to v2 only: {name}")
    if name in ("AGENTS.md", "docs/planning/current.md"):
        versions = re.findall(r"技术规范 v([0-9.]+)\]\((?:\.\./)*SPEC\.md\)", text)
        if versions != [traceability.VERSION]:
            raise ValueError(f"stale or ambiguous active specification: {name}")
    if name == "AGENTS.md" and f"{traceability.IDS[0]}–{traceability.IDS[-1]}" not in text:
        raise ValueError("active goal range mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-tracked", action="store_true",
                        help="release check: require all current v2 inputs in the Git index")
    options = parser.parse_args()
    if not (ROOT / ".git").exists():
        raise ValueError("full Git checkout required")
    traceability.check()
    names = set(git("ls-files", "-z").split("\0")) - {""}
    info = json.loads((ROOT / HISTORY).read_text("utf-8"))
    count = check_archive(info, names)
    pending = include_inputs(names, options.require_tracked)
    names.update(pending)
    for name in ENTRY:
        text = (ROOT / name).read_text("utf-8")
        check_entry(name, text, info["redirects"])
    dirs = {"."}
    for name in names:
        folder = posixpath.dirname(name)
        while folder and folder not in dirs:
            dirs.add(folder)
            folder = posixpath.dirname(folder)
    files = {p: entry["path"] for p, entry in info["files"].items()}
    available = dirs | names
    missing = git("ls-files", "--deleted", "-z").split("\0")[0]
    if missing:
        raise ValueError("tracked file missing: " + missing)
    links = 0
    originals = {archived: source for source, archived in files.items()}
    with_local = available | set(info["local_only"])
    for path in sorted(names):
        if not path.endswith((".md", ".md.txt")):
            continue
        name = originals.get(path, original(path))
        archived = path in originals or name != path

        def headings(dest):
            source = files.get(dest, dest) if archived else dest
            content = (ROOT / source).read_text("utf-8-sig")
            return {re.sub(r"[^\w\- ]", "", s).replace(" ", "-").casefold()
                    for s in re.findall(r"^#+ (.+)$", content, re.M)}

        links += check_links(name, (ROOT / path).read_text("utf-8-sig"),
                             with_local if path in originals and name in info["reading_copies"] else available,
                             headings)
    print(json.dumps(dict(version=traceability.VERSION, goals=len(traceability.IDS), verified_goals=0,
                          archive_files=len(files), baseline_evidence_files=count, pending_inputs=pending,
                          local_links=links, local_assets_found=sum((ROOT / p).exists() for p in info["local_only"]),
                          passed=True)))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
