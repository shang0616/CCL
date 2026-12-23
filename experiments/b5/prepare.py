"""Copy the exact B5 source closure to a new local directory without any earlier runs."""
from hashlib import sha256
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'docs/evidence/b5'


def prepare(dest):
    index = json.loads((BASE/'index.json').read_bytes())['sha256']
    inputs = {}
    for phase in ('public-01','minimal'):
        manifest = BASE/phase/'sources.json'
        raw = manifest.read_bytes()
        if sha256(raw).hexdigest()!=index[manifest.relative_to(ROOT).as_posix()]:
            raise ValueError(phase)
        for name,h in json.loads(raw).items():
            if not name.startswith('docs/evidence/b5/') and inputs.setdefault(name,h)!=h:
                raise ValueError(name)
    inputs['experiments/b5/review.py'] = index['experiments/b5/review.py']
    data = {}
    for name,h in inputs.items():
        p = (ROOT/name).resolve(strict=True)
        if p.relative_to(ROOT).as_posix()!=name or not name.startswith(('examples/','experiments/','docs/')):
            raise ValueError(name)
        data[name] = p.read_bytes()
        if sha256(data[name]).hexdigest()!=h:
            raise ValueError(name)
    dest.mkdir(parents=True,exist_ok=False)
    (dest/'target').mkdir()
    for name,content in data.items():
        out = dest/name
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(content)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    label = parser.parse_args().name
    if not label.isascii() or not label.replace('-','').isalnum():
        parser.error('use a new alphanumeric label')
    dest = ROOT/'target'/('b5-repro-'+label)
    prepare(dest)
    print(dest)
