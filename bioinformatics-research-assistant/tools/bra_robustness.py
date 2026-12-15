"""Targeted robustness suggestions, selected by recorded uncertainty rather than a universal checklist."""
from bra_records import archive_then_save, load, project
from bra_taxonomy_review import check_priority


OPTIONS = {
    'patient_influence': ('Would one biological replicate change the interpretation?',
                          'Inspect contributions; consider leave-one-patient-out only if influential replicates threaten the claim.'),
    'study_transfer': ('Is transfer to a new study part of the intended claim?',
                       'Use a genuinely held-out study and examine overlap before describing external replication.'),
    'annotation_uncertainty': ('Does uncertain cell labeling determine the headline result?',
                             'Preserve unknown labels and compare only the plausible alternative annotations.'),
    'integration_loss': ('Could batch correction remove the biological effect of interest?',
                        'Compare the selected representation with the unintegrated baseline and relevant biology.'),
    'denominator_choice': ('Would another scientifically valid denominator change an abundance claim?',
                          'Compare the relevant denominators, without searching for the most favorable result.'),
    'outcome_leakage': ('Were outcomes used in choosing features, cutoffs or preprocessing?',
                       'Separate discovery and evaluation and keep the existing frozen-feature requirements.'),
    'segmentation_uncertainty': ('Does plausible segmentation variation change the spatial conclusion?',
                                'Assess the downstream effect for justified mask alternatives; do not require every segmentation tool.'),
    'technical_artifact': ('Could the observation arise from assay or processing artifacts?',
                           'Use a relevant technical diagnostic or negative control that discriminates the alternatives.')
}


def plan(root, claim_id=None, save_plan=False):
    root = project(root)
    evidence = load(root / 'bra/evidence.json', {'claims': []})
    claims = [c for c in evidence['claims'] if claim_id is None or c['id'] == claim_id]
    if claim_id and not claims:
        raise ValueError('Unknown claim ID')
    result = []
    for claim in claims:
        uncertainties = claim.get('uncertainties', [])
        if not isinstance(uncertainties, list):
            raise ValueError('Claim uncertainties must be a list')
        choices = []
        for item in uncertainties:
            if not isinstance(item, dict) or item.get('kind') not in OPTIONS:
                choices.append({'status': 'needs_specific_question', 'uncertainty': item,
                                'action': 'Name the decision this uncertainty could change before adding a check'})
                continue
            question, action = OPTIONS[item['kind']]
            priority, selected = check_priority(item)
            choices.append({'kind': item['kind'], 'question': question, 'proposed_check': action,
                            'reason': item.get('reason', ''), 'decision_changed': item.get('decision_changed'),
                            'priority': priority, 'basis_source': item.get('basis_source'),
                            'selected': selected,
                            'basis': 'cited_basis' if priority in ('essential', 'standard') else 'BRA_optional_sensitivity_suggestion',
                            'status': 'planned_not_run' if selected else 'deferred' if priority == 'beyond_standard' else 'skip',
                            'stop_when': 'The stated uncertainty no longer changes the intended conclusion or the finding is appropriately qualified.'})
        result.append({'claim': claim['id'], 'checks': choices,
                       'action': 'Select the smallest informative check and retain unfavorable results.'
                       if any(c.get('selected') for c in choices) else
                       'Clarify only uncertainties that could change the decision.'
                       if any(c['status'] == 'needs_specific_question' for c in choices) else
                       'Stop with the qualified claim. No additional check selected.'})
    output = {'schema': 1, 'claims': result, 'execution': False,
              'policy': 'These suggestions are not universal published requirements. Existing approved design obligations remain separate.'}
    if save_plan:
        archive_then_save(root, 'bra/robustness-plan.json', output)
    return output
