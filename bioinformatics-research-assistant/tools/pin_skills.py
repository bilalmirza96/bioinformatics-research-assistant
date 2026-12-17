"""Candidate source pins. Read only local upstream checkouts. Never import or execute skills."""
from pathlib import Path
import csv
import hashlib
import subprocess
import sys

REF = Path(__file__).resolve().parents[1] / 'skills/references'


def build(bio=None, dense=None):
    """Pin every pack. Without bio and dense, pin only the linked packs (keep legacy pins)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_skill_index import linked_packs
    paths = {'bioSkills': Path(bio), 'K-Dense': Path(dense)} if bio and dense else {}
    linked = {pack['id']: pack['root'] for pack in linked_packs()}
    paths.update(linked)
    lines = []
    for pack, root in paths.items():
        revision = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
        lines.append(f'# {pack} {revision}')
    with (REF / 'skill-index.tsv').open(encoding='utf8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            name, cat, pack = row['name'], row['category'], row['pack']
            if pack not in paths:
                continue
            root = paths[pack]
            if pack in linked:
                rel = row['path']
            else:
                folder = 'skills/' + name if pack == 'K-Dense' else cat + '/' + name.removeprefix('bio-' + cat + '-')
                rel = folder + '/SKILL.md'
            data = subprocess.check_output(['git', '-C', str(root), 'show', 'HEAD:' + rel])
            if not data.startswith(b'---') or (root / rel).read_bytes() != data:
                raise ValueError('Missing front matter or modified checkout: ' + rel)
            lines.append(name + '\t' + hashlib.sha256(data).hexdigest())
    return '\n'.join(lines)


def merge_linked():
    """Rewrite skill-pins.tsv: legacy lines kept byte for byte, linked-pack lines replaced."""
    from build_skill_index import linked_packs
    ids = {pack['id'] for pack in linked_packs()}
    prefixes = tuple(pack['prefix'] for pack in linked_packs())
    old = (REF / 'skill-pins.tsv').read_text(encoding='utf8').splitlines()
    keep = [l for l in old if not (l.startswith(prefixes) or
                                   (l.startswith('# ') and l.split()[1] in ids))]
    (REF / 'skill-pins.tsv').write_text('\n'.join(keep + build().splitlines()) + '\n', encoding='utf8')


if __name__ == '__main__':
    if sys.argv[1:] == ['--linked']:
        merge_linked()
    else:
        print(build(*sys.argv[1:]))
