"""Candidate source pins. Read only local upstream checkouts. Never import or execute skills."""
from pathlib import Path
import csv
import hashlib
import subprocess
import sys

REF = Path(__file__).resolve().parents[1] / 'skills/references'


def build(bio, dense):
    paths = {'bioSkills': Path(bio), 'K-Dense': Path(dense)}
    lines = []
    for pack, root in paths.items():
        revision = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
        lines.append(f'# {pack} {revision}')
    with (REF / 'skill-index.tsv').open(encoding='utf8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            name, cat, pack = row['name'], row['category'], row['pack']
            root = paths[pack]
            folder = 'skills/' + name if pack == 'K-Dense' else cat + '/' + name.removeprefix('bio-' + cat + '-')
            rel = folder + '/SKILL.md'
            data = subprocess.check_output(['git', '-C', str(root), 'show', 'HEAD:' + rel])
            if not data.startswith(b'---') or (root / rel).read_bytes() != data:
                raise ValueError('Missing front matter or modified checkout: ' + rel)
            lines.append(name + '\t' + hashlib.sha256(data).hexdigest())
    return '\n'.join(lines)


if __name__ == '__main__':
    print(build(*sys.argv[1:]))
