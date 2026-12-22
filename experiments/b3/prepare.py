"""Prepare the exact B3 source set in a fresh local build directory. Does not run it."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'docs/evidence/b3'


def prepare(dest):
    # Copy known workspace files, never execute or extract an archive.
    inputs = json.loads((BASE/'public-01/sources.json').read_bytes())
    review = json.loads((BASE/'index.json').read_bytes())['sha256']
    for path in ('experiments/b3/review.py','docs/evidence/b3/review.json'):
        inputs[path] = review[path]
    sources = {}
    for name, expected in inputs.items():
        path = (ROOT/name).resolve(strict=True)
        if path.relative_to(ROOT).as_posix()!=name or not name.startswith(('docs/','examples/','experiments/')):
            raise ValueError(name)
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=expected:
            raise ValueError(name)
        sources[name] = data
    dest.mkdir(parents=True,exist_ok=False)
    for name,data in sources.items():
        path = dest/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    (dest/'target').mkdir()


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    args = parser.parse_args()
    if not (args.name.isascii() and args.name.replace('-','').isalnum()):
        parser.error('choose a new alphanumeric name')
    folder = ROOT/'target'/('b3-repro-'+args.name)
    prepare(folder)
    print(folder)
