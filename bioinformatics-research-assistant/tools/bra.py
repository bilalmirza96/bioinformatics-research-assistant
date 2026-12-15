"""Host-independent discovery. Existing tools keep their arguments and exit codes."""
import argparse
import csv
import hashlib
from functools import lru_cache
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'skills/references'
ROUTER = 'skills/bioinformatics-research-assistant/SKILL.md'
STAGES = ('project-init', 'intake', 'question', 'design', 'analyze', 'survival', 'report', 'resume-project')
TOOLS = {key: 'bra_' + key + '.py' for key in ('gate', 'inspect', 'suggest', 'registry', 'runtime',
                                               'review', 'methods', 'audit', 'watch', 'validation')}
TOOLS['challenge'] = 'evaluation/challenge.py'
PACKS = {'bioSkills': 'BRA_BIOSKILLS_ROOT', 'K-Dense': 'BRA_KDENSE_ROOT'}


@lru_cache(None)
def pins():
    return dict(line.split() for line in (REF / 'skill-pins.tsv').read_text().splitlines()
                if line and not line.startswith('#'))


def resolve(row):
    directory = os.getenv(PACKS[row['pack']])
    p = (Path(directory).expanduser() / row['name'] / 'SKILL.md'
         if directory else Path(row['path']).expanduser())
    name = row['name']
    if directory and not p.is_file():
        cat = row['category']
        folder = Path('skills') / name if row['pack'] == 'K-Dense' else (
            Path(cat) / name.removeprefix('bio-' + cat + '-'))
        p = Path(directory).expanduser() / folder / 'SKILL.md'
    digest = hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
    state = 'missing' if not digest else 'match' if digest == pins().get(name) else 'review'
    return {'pack': row['pack'], 'name': name, 'path': str(p.resolve()), 'available': bool(digest),
            'source': state, 'sha256': digest, 'confidence': 'unknown',
            'limit': 'Only SKILL.md bytes checked. Verify dependencies, examples and scientific fit separately.'}


def main(args):
    if args and args[0] in TOOLS:
        if args[0] == 'gate' and 'approve' in args[1:]:
            sys.exit('Approval requires the original bra_gate.py approve command and the author’s exact words.')
        return subprocess.call([sys.executable, str(ROOT / 'tools' / TOOLS[args[0]]), *args[1:]])
    p = argparse.ArgumentParser(description=__doc__, epilog='Pass through: ' + ', '.join(TOOLS))
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('describe')
    sub.add_parser('doctor')
    sub.add_parser('curate').add_argument('term', nargs='?', default='')
    sub.add_parser('next').add_argument('--root', type=Path, required=True)
    sub.add_parser('stage').add_argument('name', choices=STAGES)
    sub.add_parser('method').add_argument('id')
    sub.add_parser('search').add_argument('term')
    a = p.parse_args(args)
    if a.command == 'next':
        import bra_gate as g
        root = a.root.resolve()
        data = {'confidence': 'unknown', 'action': 'project-init', 'reason': 'Missing project record'}
        if (root / 'bra/project.json').is_file():
            checks = [('intake', g.check_intake), ('question', g.check_question),
                      ('author-question', g.check_question_approval), ('design', g.check_design),
                      ('author-design', g.check_approval), ('freeze', g.freeze_for_status)]
            data = {'action': 'review-runs-and-report', 'confidence': 'unknown', 'warnings': [],
                    'reason': 'Initial checks passed. Run audit for contrast, methods and review status before continuing.'}
            for name, check in checks:
                findings = check(root)
                data['warnings'].extend(findings.warn)
                if findings.hard:
                    data.update(action=name, reason=findings.hard)
                    break
    elif a.command == 'describe':
        data = {'schema': 1, 'root': str(ROOT), 'router': ROUTER, 'stages': STAGES,
                'commands': TOOLS, 'approvals': ['question', 'design'], 'host_guard': 'verify separately'}
    elif a.command == 'stage':
        data = {'router': (ROOT / ROUTER).read_text(encoding='utf8'),
                'decision_guide': (REF / 'decision-guide.md').read_text(encoding='utf8'),
                'instructions': (ROOT / 'skills/internal' / a.name / 'SKILL.md').read_text(encoding='utf8')}
    else:
        with (REF / 'skill-index.tsv').open(encoding='utf8') as f:
            rows = list(csv.DictReader(f, delimiter='\t'))
        if a.command == 'curate':
            cards = json.loads((REF / 'curation.json').read_text(encoding='utf8'))
            index = {r['name']: r for r in rows}
            data = [dict(c, skills=[resolve(index[k]) for k in c['skills']], confidence='unknown',
                         status='published candidate, independent local validation pending')
                    for c in cards if a.term.casefold() in json.dumps(c).casefold()]
        elif a.command == 'doctor':
            from bra_registry import cra_registry_tool
            try:
                registry = str(cra_registry_tool())
            except SystemExit:
                registry = None
            sources = [resolve(r) for r in rows]
            data = {'packs': {k: sum(r['available'] for r in sources if r['pack'] == k) for k in PACKS},
                    'missing': [r['name'] for r in sources if not r['available']],
                    'changed': [r['name'] for r in sources if r['source'] == 'review'],
                    'matching_documents': sum(r['source'] == 'match' for r in sources),
                    'registry_backend': registry, 'host_guard': 'unverified', 'indexed': len(rows)}
        elif a.command == 'search':
            data = [resolve(r) for r in rows if a.term.casefold() in
                    (r['name'] + ' ' + r['description']).casefold()]
        else:
            from bra_gate import load_catalog
            module = load_catalog().get(a.id)
            if not module:
                p.error('Unknown method id')
            data = {'module': module, 'sources': [resolve(r) for r in rows if r['name'] == module.get('pack_skill')],
                    'guidance': (ROOT / 'modules' / a.id / 'MODULE.md').read_text(encoding='utf8'),
                    'validation': 'Check evidence for this task and version before selection.'}
    print(json.dumps(data, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
