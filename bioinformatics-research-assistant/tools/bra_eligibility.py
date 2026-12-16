"""Read-only method eligibility advice. No approvals, execution, or new hard gates."""
import json
from pathlib import Path

import bra_gate as gate
from bra_context import context, read_object


def eligibility(root, module, input_path=None):
    root = Path(root).resolve()
    experiment = context(root)
    intake = read_object(root / 'bra/intake.json')
    inspection = read_object(root / 'bra/inspection.json')
    inputs = inspection.get('inputs', [])
    if not isinstance(inputs, list):
        raise ValueError('inspection.inputs must be a list')
    if input_path is not None:
        inputs = [item for item in inputs if item.get('path') == input_path]
        if not inputs:
            raise ValueError('Selected input is not in bra/inspection.json; use its recorded path')
    ambiguous = len(inputs) > 1
    selected = inputs[0] if len(inputs) == 1 else None
    standards = json.loads((Path(__file__).resolve().parents[1] /
                            'skills/references/eligibility-standards.json').read_text())
    criteria = []
    for name in module.get('input_contract', []):
        evidence = standards['criteria'].get(f"{module['id']}:{name}", {
            'basis': 'unreviewed_module_contract',
            'standard': 'Recorded by the BRA module; no requirement-specific published standard has been reviewed here.',
            'sources': [], 'source_scope': 'Unknown; do not equate the module paper with support for every requirement.',
            'bra_addition': 'Whether this exceeds field practice is not established.',
            'stop_adding_checks_when': 'Check the selected method documentation before adding any stronger condition.'})
        match = next(((kind, m, alt) for pattern, kind, alt in gate.CONTRACT_FACTS
                      for m in [pattern.match(name)] if m), None)
        state, reason = 'not_checked', 'This contract needs review of the selected skill or method documentation.'
        if match:
            n = match[1].groupdict().get('n')
            if selected:
                state, reason = gate._contract_state(match[0], int(n) if n else None, selected, intake)
            else:
                state, reason = 'unknown', ('Choose the intended input; multiple files are recorded.' if ambiguous
                                           else 'No inspected input is recorded; reuse existing metadata where possible.')
        elif selected:
            # Non-mechanical requirements can be sourced in context without inventing an inspector pass.
            key = f"input.{selected.get('path')}.{name}"
            fact = experiment['observations'].get(key)
            if fact and fact['status'] != 'unknown':
                if fact['value'] is False:
                    state, reason = 'absent', f"Context declaration: {fact['source']}"
                elif fact['value']:
                    state, reason = 'declared', f"Context declaration (not independently verified): {fact['source']}"
        if state == 'absent' and evidence['basis'] in ('published_method_requirement', 'workflow_requirement'):
            # An integer-screening failure alone cannot establish normalized versus estimated counts.
            if match and match[0] == 'counts':
                action = 'clarify'
                reason += '; verify provenance and documented import options before ruling out the method'
            else:
                action = 'incompatible'
        elif state in ('unknown', 'not_checked'):
            action = 'clarify' if evidence['basis'] in ('published_method_requirement', 'workflow_requirement') else 'review'
        elif state == 'absent':
            action = 'review'
        else:
            action = 'satisfied_as_recorded'
        criteria.append(dict(evidence, contract=name, state=state, reason=reason, action=action))
    question = read_object(root / 'bra/question.json')
    question_type = question.get('question_type')
    supported = module.get('question_types', [])
    task_fit = ('not_recorded' if not question_type else 'listed' if question_type in supported else 'not_listed')
    status = 'eligible_for_review'
    if any(c['action'] == 'review' or c['basis'] == 'unreviewed_module_contract' for c in criteria) or task_fit != 'listed' or not criteria:
        status = 'review_needed'
    if ambiguous or any(c['action'] == 'clarify' for c in criteria):
        status = 'needs_information'
    if any(c['action'] == 'incompatible' for c in criteria):
        status = 'incompatible'
    if (experiment['conflicts'] or module.get('experimental') or module.get('reference_only')) and status == 'eligible_for_review':
        status = 'review_needed'
    # Explain existing behavior separately; do not silently weaken or extend execution policy.
    legacy = gate.method_input_check(module, [selected] if selected else [], intake)
    questions = [c['reason'] for c in criteria if c['action'] == 'clarify']
    if ambiguous:
        questions.insert(0, 'Which recorded input is intended for this method?')
    return {'schema': 1, 'method': module['id'], 'experimental': module.get('experimental', False),
            'reference_only': module.get('reference_only', False), 'comparison': module.get('comparison'), 'status': status, 'advisory_only': True,
            'input': selected.get('path') if selected else None, 'criteria': criteria,
            'task_fit': {'status': task_fit, 'question_type': question_type, 'catalog_types': supported,
                         'limit': 'Catalog inclusion is a candidate match, not proof of suitability.'},
            'context_conflicts': experiment['conflicts'], 'changed_context_sources': experiment['changed_sources'],
            'questions': list(dict.fromkeys(questions))[:3],
            'existing_execution_check': legacy,
            'standard_review': {'reviewed_on': standards['reviewed_on'], 'scope': standards['scope']},
            'extra_checks': 'No new execution gates or approvals. BRA-specific criteria are identified for review, not promoted to field standards.',
            'limitations': ['No analysis executed; installation and runtime compatibility are not checked.',
                           'Uses existing inspection records; current data bytes and inspection freshness are not revalidated.',
                           'Unreviewed contracts and unknowns are not passes. Existing execution gates still apply.'],
            'next_action': 'Resolve only method-relevant uncertainty; choose the minimum published workflow that answers the approved question.'}
