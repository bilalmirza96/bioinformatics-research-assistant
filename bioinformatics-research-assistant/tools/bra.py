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
                                               'review', 'methods', 'audit', 'watch')}
TOOLS['lineage-audit'] = 'bra_lineage_audit.py'
TOOLS['split-audit'] = 'bra_split_audit.py'
TOOLS['challenge'] = 'evaluation/challenge.py'
TOOLS['red-team'] = 'bra_redteam.py'
TOOLS['crosscheck'] = 'bra_crosscheck.py'
PACKS = {'bioSkills': 'BRA_BIOSKILLS_ROOT', 'K-Dense': 'BRA_KDENSE_ROOT'}


@lru_cache(None)
def pins():
    return dict(line.split() for line in (REF / 'skill-pins.tsv').read_text().splitlines()
                if line and not line.startswith('#'))


@lru_cache(None)
def linked_roots():
    """Local roots of the linked (non-legacy) packs in packs.json."""
    from build_skill_index import linked_packs
    return {pack['id']: pack['root'] for pack in linked_packs()}


def linked_envs():
    from build_skill_index import linked_packs
    return {pack['id']: pack['env'] for pack in linked_packs()}


@lru_cache(None)
def skill_groups():
    """name -> 'group.subgroup' from the generated skill-groups.tsv."""
    with (REF / 'skill-groups.tsv').open(encoding='utf8') as f:
        return {r['name']: r['group'] + '.' + r['subgroup'] for r in csv.DictReader(f, delimiter='\t')}


def list_groups(target, rows):
    """Three-level view. No target: groups with subgroup counts. GROUP: its subgroups and skill names.
    GROUP.SUBGROUP: each skill resolved (pack, path, availability, pin state)."""
    rules = json.loads((REF / 'skill-groups-rules.json').read_text(encoding='utf8'))['groups']
    where = skill_groups()
    names = {}
    for name, key in where.items():
        names.setdefault(key, []).append(name)
    def count(g, s):
        return len(names.get(g + '.' + s, []))
    if not target:
        return {'groups': [{'id': g['id'], 'name': g['name'],
                            'skills': sum(count(g['id'], s['id']) for s in g['subgroups']),
                            'subgroups': [{'id': g['id'] + '.' + s['id'], 'name': s['name'],
                                           'skills': count(g['id'], s['id'])} for s in g['subgroups']]}
                           for g in rules]}
    gid, _, sid = target.partition('.')
    group = next((g for g in rules if g['id'] == gid), None)
    if not group:
        return None
    if not sid:
        return {'id': gid, 'name': group['name'],
                'subgroups': [{'id': gid + '.' + s['id'], 'name': s['name'],
                               'skills': sorted(names.get(gid + '.' + s['id'], []))} for s in group['subgroups']]}
    sub = next((s for s in group['subgroups'] if s['id'] == sid), None)
    if not sub:
        return None
    index = {r['name']: r for r in rows}
    return {'id': target, 'name': group['name'] + ' > ' + sub['name'],
            'skills': [dict(resolve(index[n]), description=index[n]['description'])
                       for n in sorted(names.get(target, []))]}


def resolve(row):
    if row['pack'] not in PACKS:
        p = linked_roots()[row['pack']] / row['path']
        return _resolved(row, p)
    directory = os.getenv(PACKS[row['pack']])
    p = (Path(directory).expanduser() / row['name'] / 'SKILL.md'
         if directory else Path(row['path']).expanduser())
    name = row['name']
    if not directory and not p.is_absolute():
        # Pack-relative entries must never silently load a skill from the working directory.
        root = Path.home() / '.claude/skills'
        p = root / name / 'SKILL.md'
        if row['pack'] == 'bioSkills' and not p.is_file():
            from build_skill_index import BIOSKILLS
            p = BIOSKILLS / name / 'SKILL.md'
    if directory and not p.is_file():
        cat = row['category']
        folder = Path('skills') / name if row['pack'] == 'K-Dense' else (
            Path(cat) / name.removeprefix('bio-' + cat + '-'))
        p = Path(directory).expanduser() / folder / 'SKILL.md'
    return _resolved(row, p)


def _resolved(row, p):
    name = row['name']
    try:
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        access_error = None
    except OSError as exc:
        digest = None
        access_error = type(exc).__name__
    state = 'missing' if not digest else 'match' if digest == pins().get(name) else 'review'
    return {'pack': row['pack'], 'name': name, 'path': str(p.resolve()), 'available': bool(digest),
            'source': state, 'sha256': digest, 'confidence': 'unknown', 'access_error': access_error,
            'limit': 'Only SKILL.md bytes checked. Verify dependencies, examples and scientific fit separately.'}



def search(rows, term, deep=False, limit=20):
    """Report index coverage separately from file access and scientific suitability."""
    query = term.strip()
    if not query:
        raise ValueError('Search term must not be empty')
    from bra_retrieval import ranked_candidates, normalize
    normalized = (" " + normalize(query) + " ").replace(" cell hint ", " cellhint ").strip()
    if limit < 1:
        raise ValueError('Search limit must be positive')
    matches, retrieval = ranked_candidates(rows, normalized, resolve, deep=deep)
    blocked = [r for r in matches if not r['available']]
    readable = len(matches) - len(blocked)
    partial = readable and not any(r['available'] and not r['unmatched_terms'] for r in matches)
    if not matches:
        status = 'no_matches'
        message = f'No matching established skill found in the index for "{query}".'
        next_action = ('Search synonyms and installed pack contents before concluding coverage is absent; '
                       'report the unresolved gap before proposing a BRA module or published-code fallback.')
    elif not readable:
        status = 'access_blocked'
        message = 'Skill access is blocked: indexed candidates exist, but none of their files can be read.'
        next_action = 'Restore access to the listed paths or configure the pack roots; do not claim no skill exists.'
    elif partial:
        status = 'partial_coverage'
        message = 'Related skills found. No readable candidate covers all search terms or their known aliases.'
        next_action = 'Review unmatched_terms and blocked_paths. Search missing concepts separately and disclose unresolved gaps.'
    elif blocked:
        status = 'partial_access'
        message = 'Candidates found, but skill access is blocked for some matches.'
        next_action = 'Read available candidates, disclose blocked paths, and verify task fit before selection.'
    else:
        status = 'matches_found'
        message = 'Readable skill candidates found; task coverage has not yet been established.'
        next_action = 'Read candidate instructions and verify task fit; review any source marked review before adoption.'
    # Keep gaps visible even when a published implementation is available.
    fallback = None
    if ('cellhint' in normalized.split() or
            any(t in normalized for t in ('cell type harmoniz', 'cell type harmonis',
                                          'cell label harmoniz', 'cell label harmonis'))):
        fallback = 'cellhint'
        next_action += ' After checking skill coverage, see bra.py method cellhint for post-freeze comparison.'
    return {'module_fallback': fallback, 'schema': 2, 'query': query, 'status': status, 'message': message,
            'gap': 'unresolved_coverage' if not matches or partial else 'access' if blocked else None,
            'scope': 'Ranked search of indexed names, descriptions and readable SKILL.md text; optional references.',
            'packs_searched': list(PACKS),
            'indexed_by_pack': {pack: sum(r['pack'] == pack for r in rows) for pack in PACKS},
            'matches': matches[:limit], 'total_matches': len(matches), 'returned_matches': min(limit, len(matches)),
            'retrieval': retrieval, 'blocked_paths': [r['path'] for r in blocked],
            'next_action': next_action, 'confidence': 'unknown'}


def scorer_status():
    """Inspect the optional external reference scorer without importing user code."""
    from bra_s6 import status
    value = os.getenv('BRA_TAXONOMY_SCORER')
    result = {'status': 'not_configured', 'scope': 'Legacy diagnostic only, never executed',
              'setting': 'BRA_TAXONOMY_SCORER', 'sha256': None}
    if value:
        path = Path(value).expanduser()
        result['status'] = 'unavailable'
        try:
            if path.is_file():
                result['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
                result['status'] = 'present_unverified'
        except OSError:
            pass
    return dict(status(), legacy_external=result)


def main(args):
    from bra_operations import COMMANDS
    if args and args[0] in COMMANDS:
        from bra_operations import main as operations_main
        return operations_main(args)
    if args and args[0] in TOOLS:
        if args[0] == 'gate' and 'approve' in args[1:]:
            sys.exit('Approval requires the original bra_gate.py approve command and the author’s exact words.')
        return subprocess.call([sys.executable, str(ROOT / 'tools' / TOOLS[args[0]]), *args[1:]])
    p = argparse.ArgumentParser(description=__doc__, epilog='Pass through: ' + ', '.join(TOOLS) + '. Research operations (each has --help): ' + ', '.join(COMMANDS))
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('describe')
    sub.add_parser('doctor')
    sub.add_parser('experimental', help='List benchmark-only methods and comparators without executing')
    sub.add_parser('curate').add_argument('term', nargs='?', default='')
    sub.add_parser('next').add_argument('--root', type=Path, required=True)
    sub.add_parser('stage').add_argument('name', choices=STAGES)
    taxonomy = sub.add_parser('taxonomy', help='Look up a cell-state record without scoring cells')
    taxonomy.add_argument('term')
    taxonomy.add_argument('--catalog', type=Path)
    taxonomy.add_argument('--root', type=Path, help='Reuse a recorded specimen site from this project')
    taxonomy.add_argument('--tissue', help='Specimen site override for ranking references only')
    method = sub.add_parser('method')
    method.add_argument('id')
    method.add_argument('--root', type=Path, help='Include advisory eligibility from existing project records')
    method.add_argument('--input', help='Recorded inspection input path')
    sub.add_parser('groups', help='List skills by function: group > subgroup > skill').add_argument(
        'target', nargs='?', default='', help='GROUP or GROUP.SUBGROUP (see skill-groups.md)')
    search_parser = sub.add_parser('search')
    search_parser.add_argument('term')
    search_parser.add_argument('--deep', action='store_true', help='Also search bounded references/*.md content')
    search_parser.add_argument('--limit', type=int, default=20)
    ctx = sub.add_parser('context', help='Read or refresh persistent experiment context without running analysis')
    ctx.add_argument('--root', type=Path, required=True)
    ctx.add_argument('--sync', action='store_true', help='Save a snapshot of existing records')
    ctx.add_argument('--from', dest='update', type=Path, help='Merge sourced observations and save')
    eligible = sub.add_parser('eligibility', help='Explain method requirements, gaps and BRA additions; advisory only')
    eligible.add_argument('id')
    eligible.add_argument('--root', type=Path, required=True)
    eligible.add_argument('--input', help='Recorded inspection input path')
    a = p.parse_args(args)
    if a.command == 'context':
        from bra_context import context, read_object
        try:
            if a.update and not a.update.is_file():
                p.error('Context update file does not exist')
            data = context(a.root, read_object(a.update) if a.update else None, save=a.sync or bool(a.update))
        except (ValueError, OSError) as exc:
            p.error(str(exc))
    elif a.command == 'eligibility':
        from bra_gate import load_catalog
        from bra_eligibility import eligibility
        module = load_catalog().get(a.id)
        if not module:
            p.error('Unknown method id; search the skill packs first')
        try:
            data = eligibility(a.root, module, a.input)
        except (ValueError, OSError) as exc:
            p.error(str(exc))
    elif a.command == 'next':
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
                'commands': TOOLS, 'planning_commands': ['context', 'search', 'eligibility', 'method', 'experimental'],
                'research_operations': list(COMMANDS), 'taxonomy': 'skills/internal/taxonomy/SKILL.md',
                'approvals': ['question', 'design'], 'host_guard': 'verify separately'}
    elif a.command == 'experimental':
        from bra_gate import load_catalog
        catalog = load_catalog()
        if not catalog:
            p.error('Cannot read method catalog')
        data = {'mode': 'benchmark_only', 'methods': [m for m in catalog.values() if m.get('experimental')]}
    elif a.command == 'taxonomy':
        from bra_taxonomy import lookup
        data = lookup(a.term, a.catalog, root=a.root, tissue=a.tissue)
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
            resolved = [resolve(r) for r in rows]
            envs = dict(PACKS, **linked_envs())
            available = {k: sum(r['available'] for r in resolved if r['pack'] == k) for k in envs}
            missing = [k for k in envs if not available[k]]
            data = {'reference_scorer': scorer_status(), 'packs': available, 'missing_packs': missing,
                    'configure': {k: envs[k] for k in missing},
                    'missing': [r['name'] for r in resolved if not r['available']],
                    'changed': [r['name'] for r in resolved if r['source'] == 'review'],
                    'changed_documents': sum(r['source'] == 'review' for r in resolved),
                    'matching_documents': sum(r['source'] == 'match' for r in resolved),
                    'registry_backend': registry, 'host_guard': 'unverified', 'indexed': len(rows)}
        elif a.command == 'search':
            try:
                data = search(rows, a.term, deep=a.deep, limit=a.limit)
            except ValueError as exc:
                p.error(str(exc))
            where = skill_groups()
            for m in data['matches']:
                m['group'] = where.get(m['name'])
        elif a.command == 'groups':
            data = list_groups(a.target, rows)
            if data is None:
                p.error('Unknown group: ' + a.target + ' (see skills/references/skill-groups.md)')
        else:
            from bra_gate import load_catalog
            module = load_catalog().get(a.id)
            if not module:
                p.error('Unknown method id')
            data = {'module': module, 'sources': [resolve(r) for r in rows if r['name'] == module.get('pack_skill')],
                    'guidance': (ROOT / 'modules' / a.id / 'MODULE.md').read_text(encoding='utf8'),
                    'validation': 'Check evidence for this task and version before selection.'}
            if module.get('experimental'):
                data['validation'] = 'Experimental comparison only. Preserve reference outputs and test independent data.'
            if module.get('reference_only'):
                data['validation'] += ' Reference only. Check upstream terms. No bundled example.'
            if a.root:
                from bra_eligibility import eligibility
                try:
                    data['eligibility'] = eligibility(a.root, module, a.input)
                except (ValueError, OSError) as exc:
                    p.error(str(exc))
            elif a.input:
                p.error('--input requires --root')
    print(json.dumps(data, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
