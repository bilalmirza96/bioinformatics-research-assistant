"""Versioned workflow plans; concrete bindings are prepared by the agent from established skills."""
from pathlib import Path

from bra_records import archive_then_save, digest, load, local_path, project

REF = Path(__file__).resolve().parents[1] / 'skills/references'


def recipes():
    return load(REF / 'workflow-recipes.json')


def validate(plan):
    if not isinstance(plan, dict) or plan.get('schema') != 1 or not isinstance(plan.get('nodes'), list):
        raise ValueError('Workflow needs schema 1 and a nodes list')
    nodes = plan['nodes']
    if not nodes:
        raise ValueError('A workflow needs at least one node')
    ids = [n.get('id') for n in nodes if isinstance(n, dict)]
    if len(ids) != len(nodes) or any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Workflow nodes need unique nonempty IDs')
    seen = set()
    for node in nodes:
        dependencies = node.get('depends_on', [])
        if not isinstance(dependencies, list) or any(d not in seen for d in dependencies):
            raise ValueError(f"{node['id']}: dependencies must precede the node (no cycles or unknown IDs)")
        for field in ('argv', 'inputs', 'outputs', 'references', 'skills'):
            if not isinstance(node.get(field, []), list) or any(not isinstance(x, str) for x in node.get(field, [])):
                raise ValueError(f"{node['id']}.{field}: expected a list of strings")
        seen.add(node['id'])
    return plan


def plan(root, recipe_id, save_plan=False):
    root = project(root)
    recipe = next((r for r in recipes()['recipes'] if r['id'] == recipe_id), None)
    if recipe is None:
        raise ValueError('Unknown workflow recipe')
    nodes = [dict(step, script=None, argv=[], inputs=[], outputs=[], references=[],
                  environment_lock=None, status='planned', validation='unvalidated') for step in recipe['steps']]
    result = {'schema': 1, 'recipe': recipe_id, 'recipe_version': recipes()['version'],
              'recipe_sha256': digest(recipe), 'nodes': nodes,
              'optional': recipe['optional'], 'stop_when': recipe['stop_when'],
              'maturity': 'unvalidated',
              'binding_help': 'The agent reads selected skills, writes scripts using published implementations, and binds exact files, arguments and environment lock. No script is generated or executed by planning.'}
    if save_plan:
        if (root / 'bra/workflow.json').exists():
            raise ValueError('Workflow already exists; edit its bindings or select a new project instead of replacing it implicitly')
        archive_then_save(root, 'bra/workflow.json', result)
    return result


def status(root):
    from bra_incremental import plan as incremental_plan
    root = project(root)
    workflow = load(root / 'bra/workflow.json')
    if not workflow:
        return {'status': 'not_planned', 'next_action': 'Select a recipe appropriate to the question; no workflow is forced.'}
    validate(workflow)
    gaps = []
    writers = {}
    for node in workflow['nodes']:
        for name in node.get('outputs', []):
            path = local_path(root, name)
            if path in writers:
                gaps.append({'node': node['id'], 'field': 'outputs', 'action': f'Give {name} a single writer'})
            writers[path] = node['id']
    prior = set()
    for node in workflow['nodes']:
        for source in [*node.get('inputs', []), *node.get('references', []),
                       node.get('environment_lock'), node.get('script')]:
            writer = writers.get((root / source).resolve()) if source else None
            if writer and writer not in prior:
                gaps.append({'node': node['id'], 'field': 'inputs',
                             'action': f'Produce {source} before use and avoid in-place edits'})
        prior.add(node['id'])
        for key in ('script', 'inputs', 'outputs', 'environment_lock'):
            if not node.get(key):
                gaps.append({'node': node['id'], 'field': key, 'action': 'Agent must bind this from the selected published workflow'})
        if node.get('script'):
            path = local_path(root, node['script'])
            if not path.is_file() or not path.is_relative_to(root / 'scripts') or path.suffix not in ('.py', '.R'):
                gaps.append({'node': node['id'], 'field': 'script', 'action': 'Bind an existing Python/R script under scripts/'})
        for output in node.get('outputs', []):
            path = local_path(root, output)
            if not any(path.is_relative_to(root / folder) for folder in ('Reports', 'results', 'data/processed', 'figures')):
                gaps.append({'node': node['id'], 'field': 'outputs', 'action': 'Outputs belong under Reports/, results/, data/processed/ or figures/'})
        if node.get('environment_lock') and not local_path(root, node['environment_lock']).is_file():
            gaps.append({'node': node['id'], 'field': 'environment_lock', 'action': 'Record the existing locked environment before execution'})
    if workflow.get('recipe') == 'single_cell_core' and workflow.get('recipe_version') == '2':
        nodes = {n['id']: n for n in workflow['nodes']}
        annotation = nodes.get('annotation', {})
        frozen = {p for p, writer in writers.items() if writer == 'discovery'
                  and p.parent.parent == root / 'results/discovery' and p.name == 'frozen.json'}
        if annotation and annotation.get('inputs'):
            bound = {(root / p).resolve() for p in annotation['inputs']}
            if not frozen.intersection(bound):
                gaps.append({'node': 'annotation', 'field': 'inputs',
                             'action': 'Bind the discovery output results/discovery/RUN/frozen.json as an annotation input'})
            if not annotation.get('references'):
                gaps.append({'node': 'annotation', 'field': 'references', 'action': 'Pin the taxonomy catalog for comparison'})
        for step in workflow['nodes']:
            if step['id'] == 'annotation':
                break
            for name in step.get('inputs', []) + step.get('references', []):
                if Path(name).name == 'functional_taxonomy.json' or (root / name).resolve() == root / 'bra/evidence.json':
                    gaps.append({'node': step['id'], 'field': 'references',
                                 'action': 'Defer reference panels and project evidence until annotation'})
    return {'status': 'needs_bindings' if gaps else 'bound_not_validated', 'gaps': gaps,
            'incremental': incremental_plan(root, workflow),
            'workflow_sha256': digest(workflow), 'workflow': workflow,
            'next_action': 'Reuse the existing design approval with an automation envelope when execution is authorized. Bound scripts are not proof of scientific validity.'}
