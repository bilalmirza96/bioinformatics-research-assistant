# Testing BRA decisions

From the plugin directory, run `python3 tools/bra.py challenge`. This checks 30 expected rejections and 10 pass controls across paired contrasts, assay routing, script lint and headline review. Exit status 1 indicates a mismatch or a case error. Failure on a different rule does not satisfy a specific expected rejection.

These are public regression checks built during development. They share a fixture and code paths. Do not treat them as independent observations, a blinded release evaluation, proof of scientific performance or approval for inference. Passing means no hard stop for that check. Warnings and other stages still apply. The public paired fixture is Kang metadata with a documented lane exception. No expression result is reproduced.

## External cases

Have a separate curator freeze a JSON array and keep the answer key apart from the evaluator. Use opaque unique string IDs and synthetic or public metadata only. Leave answers out of the input. Each row has `id`, `kind`, and the following fields.

| kind | Fields and scope |
|---|---|
| contrast | `csv` string following the Kang contrast table format. Uses that fixture's paired ctrl/stim design and minimum of three patients. |
| route | `question` catalog question type and `assay` data type. Tests eligibility of at least one suggestion for review. |
| lint | `text` Python snippet under the paired design. Text is inspected only. |
| headline | `fields` object mapping report headline row names to values. No external validation dataset is declared. |

Use the following commands separately. Save the first output before releasing the key to a reviewer.

```sh
python3 tools/bra.py challenge --cases cases.json > predictions.json
python3 tools/bra.py challenge --score predictions.json --key key.json
```

The curator creates the key from a previously locked answers mapping and the frozen cases. For example, given one case named Q7 expected to fail the pairing rule, use this Python code.

```python
import hashlib, json, pathlib
cases = json.loads(pathlib.Path("cases.json").read_text())
digest = hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest()
key = {"cases_sha256": digest, "answers": {"Q7": "C2"}}
pathlib.Path("key.json").write_text(json.dumps(key))
```

Use `allow` for controls, a specific hard rule such as `C2`, `INELIGIBLE` for assay incompatibility, or `block` only if any hard failure is acceptable. Errors never receive credit. Hashes help detect file mismatches. They do not authenticate a reviewer or protect against deliberate edits. Compare input hashes with an independent clean run. Keep challenge cases used for tuning out of future release evaluations. The runner does not enforce blinding, judge biological truth, or test live agent behavior.
