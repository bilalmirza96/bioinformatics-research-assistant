"""Research operations CLI. Read-only by default; execution requires an explicit workflow run --execute."""
import argparse
import json
from pathlib import Path

from bra_records import archive_then_save, load, locked, project

COMMANDS = ('workflow', 'evidence', 'robustness', 'provenance', 'validation', 'maintenance', 'brief', 'memory', 'knowledge', 'discovery')


def brief(root, blind=None):
    root = project(root)
    if blind is None:
        recipe = load(root / 'bra/workflow.json')
        blind = (load(root / 'bra/question.json').get('question_type') == 'cell_state_discovery'
                 or any(n.get('id') == 'discovery' for n in recipe.get('nodes', [])))
    if blind:
        folder = root / 'bra'
        return {'schema': 1, 'mode': 'blind',
                'available': {name: (folder / (name + '.json')).is_file()
                              for name in ('intake', 'question', 'design', 'workflow')},
                'next_action': 'Use label-free inputs under existing approval. Freeze local findings before reference comparison.',
                'limits': 'Record presence only. Prior exposure, authorization and independence are unverified.'}
    from bra_discovery import status as discovery_status
    from bra_memory import recall
    from bra_context import context
    from bra_workflow import status
    from bra_evidence import review
    from bra_maintenance import plan
    experiment = context(root)
    workflow = status(root)
    claims = review(root)
    return {'schema': 1, 'experiment': {'conflicts': experiment['conflicts'],
                                      'changed_sources': experiment['changed_sources'],
                                      'missing_records': experiment['missing_records']},
            'workflow': workflow, 'claims': claims['claims'], 'maintenance': plan(root),
            'memory': recall(root), 'discovery': discovery_status(root),
            'next_action': 'Resolve only uncertainty relevant to the approved question. No command in this brief executes analysis.',
            'readiness': 'Scientific reliability is not inferred from completed paperwork or successful processes.'}


def main(args):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    work = subs.add_parser('workflow')
    work.add_argument('action', choices=('list', 'plan', 'status', 'preview', 'run'))
    work.add_argument('--root', type=Path)
    work.add_argument('--recipe')
    work.add_argument('--save', action='store_true')
    work.add_argument('--execute', action='store_true')
    evidence = subs.add_parser('evidence')
    evidence.add_argument('action', choices=('show', 'put', 'review', 'queries'))
    evidence.add_argument('--root', type=Path, required=True)
    evidence.add_argument('--from', dest='source', type=Path)
    robust = subs.add_parser('robustness')
    robust.add_argument('--root', type=Path, required=True)
    robust.add_argument('--claim')
    robust.add_argument('--save', action='store_true')
    provenance = subs.add_parser('provenance')
    provenance.add_argument('--root', type=Path, required=True)
    provenance.add_argument('--changed', action='append', default=[])
    provenance.add_argument('--verify', action='store_true', help='Read artifact bytes to verify recorded hashes; potentially expensive')
    validation = subs.add_parser('validation')
    validation.add_argument('action', choices=('plan', 'summarize', 'status', 'freeze', 'seal', 'calibrate', 'evaluate'))
    validation.add_argument('--suite', default='phase9', help='Independent evaluation record name')
    validation.add_argument('--root', type=Path, required=True)
    validation.add_argument('--from', dest='source', type=Path)
    validation.add_argument('--save', action='store_true')
    maintenance = subs.add_parser('maintenance')
    maintenance.add_argument('action', choices=('plan', 'record', 'pins-diff', 'scan'))
    maintenance.add_argument('--root', type=Path, required=True)
    maintenance.add_argument('--from', dest='source', type=Path)
    maintenance.add_argument('--before', type=Path)
    maintenance.add_argument('--after', type=Path)
    summary = subs.add_parser('brief')
    mode = summary.add_mutually_exclusive_group()
    mode.add_argument('--blind', action='store_true', default=None, help='Omit prior labels and decisions before discovery')
    mode.add_argument('--full', action='store_false', dest='blind', default=None, help='Include prior decisions after freezing')
    discovery = subs.add_parser('discovery', help='Read discovery and reconciliation status only')
    discovery.add_argument('--root', type=Path, required=True)
    summary.add_argument('--root', type=Path, required=True)
    memory = subs.add_parser('memory')
    memory.add_argument('--root', type=Path, required=True)
    knowledge = subs.add_parser('knowledge')
    knowledge.add_argument('--root', type=Path, required=True)
    knowledge.add_argument('--catalog', type=Path)
    knowledge.add_argument('--focus')
    knowledge.add_argument('--tissue')
    a = parser.parse_args(args)
    try:
        if a.command == 'workflow':
            from bra_workflow import plan, recipes, status
            if a.execute and a.action != 'run':
                parser.error('--execute only applies to workflow run')
            if a.save and a.action != 'plan':
                parser.error('--save only applies to workflow plan')
            if a.action == 'list':
                output = recipes()
            else:
                if a.root is None:
                    parser.error('--root is required')
                if a.action == 'plan':
                    if not a.recipe:
                        parser.error('--recipe is required')
                    if a.save:
                        with locked(project(a.root), 'workflow'):
                            output = plan(a.root, a.recipe, True)
                    else:
                        output = plan(a.root, a.recipe)
                elif a.action == 'status':
                    output = status(a.root)
                else:
                    from bra_automation import run
                    output = run(a.root, execute=a.execute if a.action == 'run' else False)
        elif a.command == 'evidence':
            from bra_evidence import merge, review
            if a.action == 'put':
                if not a.source or not a.source.is_file():
                    parser.error('evidence put requires --from with an existing JSON file')
                output = merge(a.root, load(a.source))
            elif a.action == 'show':
                output = load(project(a.root) / 'bra/evidence.json', {'schema': 1, 'sources': [], 'claims': []})
            elif a.action == 'queries':
                from bra_evidence import queries
                output = queries(a.root)
            else:
                output = review(a.root)
        elif a.command == 'robustness':
            from bra_robustness import plan
            if a.save:
                with locked(project(a.root), 'robustness'):
                    output = plan(a.root, a.claim, True)
            else:
                output = plan(a.root, a.claim)
        elif a.command == 'provenance':
            from bra_provenance import graph, impact
            if a.changed and a.verify:
                parser.error('Use --changed for metadata impact or --verify for byte verification separately')
            output = impact(a.root, a.changed) if a.changed else graph(a.root, a.verify)
        elif a.command == 'validation':
            from bra_validation import plan, summarize
            if a.action not in ('plan', 'summarize'):
                from bra_benchmark import run_stage
                output = run_stage(a.root, a.suite, a.action, a.source)
            elif a.action == 'plan':
                if a.save:
                    with locked(project(a.root), 'validation'):
                        output = plan(a.root, True)
                else:
                    output = plan(a.root)
            else:
                if not a.source or not a.source.is_file():
                    parser.error('validation summarize requires supplied judgments in --from')
                output = summarize(load(a.source))
                if a.save:
                    with locked(project(a.root), 'validation'):
                        archive_then_save(project(a.root), 'bra/validation-summary.json', output)
        elif a.command == 'discovery':
            from bra_discovery import status
            output = status(a.root)
        elif a.command == 'memory':
            from bra_memory import recall
            output = recall(a.root)
        elif a.command == 'knowledge':
            from bra_memory import graph
            output = graph(a.root, a.catalog, a.focus, a.tissue)
        elif a.command == 'maintenance':
            from bra_maintenance import plan, record, pins_diff
            if a.action == 'scan':
                from bra_literature import scan
                output = scan(a.root)
            elif a.action == 'plan':
                output = plan(a.root)
            elif a.action == 'record':
                if not a.source or not a.source.is_file():
                    parser.error('maintenance record requires --from')
                with locked(project(a.root), 'maintenance'):
                    output = record(a.root, load(a.source))
            else:
                if not a.before or not a.after:
                    parser.error('pins-diff requires --before and --after')
                output = pins_diff(a.before, a.after)
        else:
            output = brief(a.root, blind=a.blind)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(output, ensure_ascii=True, allow_nan=False))
    return 0
