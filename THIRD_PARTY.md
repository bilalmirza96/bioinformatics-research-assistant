# Third-party materials

BRA indexes skills from the external skill projects credited below (list and pins: `bioinformatics-research-assistant/skills/references/packs.json`, `skill-pins.tsv`). The complete packs remain separate installations. The following notices accompany the index. Review each installed skill and its supporting scripts separately.

MIT License

Copyright (c) 2026 GPTomics

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


MIT License

Copyright (c) 2025 K-Dense Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Analysis modules and dependencies

See the [module inventory](bioinformatics-research-assistant/skills/references/methods-catalog.json) for per-module source URLs, retrieval dates, package details and recorded upstream terms. See [OpenEvidence notices](bioinformatics-research-assistant/modules/OpenEvidence-notices.md) for the corresponding examples. The top-level MIT license applies to BRA's own contributions. External software, model weights, examples and data may have separate terms.

Before distribution review in particular the examples and upstream terms recorded for Cell Ranger, SComatic, Cell2Sentence, scPRINT, STATE and CytoTRACE 2. The inventory includes noncommercial and academic-use restrictions and conflicting upstream metadata. This list is a review aid. No third-party model weights, public count matrices or external analysis binaries are bundled in the candidate.

The Python lock lists validation dependencies only. The GEO replay uses separately obtained public inputs credited in the [benchmark report](docs/reviews/phase13.md).


Skill packs added 2026-12-16 (linked, not copied; BRA's index holds each skill's name, path and, where the
licence allows, the first sentence of its description):

- Anthropic, knowledge-work-plugins (bio-research skills) and life-sciences.
  Copyright Anthropic, PBC. Licensed under the Apache License, Version 2.0
  (https://www.apache.org/licenses/LICENSE-2.0). Source: https://github.com/anthropics/knowledge-work-plugins,
  https://github.com/anthropics/life-sciences.
- Google DeepMind, science-skills. Copyright Google LLC. Licensed under the Apache License, Version 2.0
  (https://www.apache.org/licenses/LICENSE-2.0). Each skill's data source has its own terms, listed in the
  pack's SKILL_LICENSES.md. Source: https://github.com/google-deepmind/science-skills.
- OpenAI, plugins/life-science-research. Its manifest states "Proprietary". BRA copies no text from it: the
  index lists skill names and paths only, and the skills are read from the user's own clone.
  Source: https://github.com/openai/plugins.
