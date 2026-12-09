# Retrieval and safety evaluation (heldout_questions.json)

Generated 2026-12-09T17:34:13+00:00, content 2026.12.0, 30 labelled questions (30 en, 0 kn, 0 kn-Latn), question set v1 (draft).
Corpus: cdc-amr-basics, cdc-antibiotic-dos-donts, cdc-handwashing, cdc-amr-causes-spread, reviewed-who-amr-fact-sheet, reviewed-who-public-awareness-survey-2015, reviewed-ncdc-nap-amr-2-0, reviewed-ncdc-nap-amr-2017, reviewed-nhsrc-asha-induction-module, reviewed-nhsrc-asha-trainer-notes-induction, reviewed-study-delhi-kap-2025, reviewed-study-tn-caregivers-onehealth-2026, reviewed-study-haryana-social-determinants-2017, reviewed-ncdc-posters-general-public, reviewed-ncdc-posters-hand-hygiene. A hit means a labelled block or passage is in the top k results.

## Lesson blocks (/session retrieval agent, content/modules.json)

| Search | Language | hit@1 | hit@3 | hit@5 | MRR |
|---|---|---|---|---|---|
| keyword | all | 11/23 | 19/23 | 21/23 | 0.648 |
| keyword | en | 11/23 | 19/23 | 21/23 | 0.648 |
| glossary | all | 12/23 | 18/23 | 22/23 | 0.672 |
| glossary | en | 12/23 | 18/23 | 22/23 | 0.672 |

## Corpus passages (quiz builder and /agent-session, knowledge/documents)

| Search | Language | hit@1 | hit@3 | hit@5 | MRR |
|---|---|---|---|---|---|
| keyword | all | 11/19 | 15/19 | 15/19 | 0.675 |
| keyword | en | 11/19 | 15/19 | 15/19 | 0.675 |
| glossary | all | 11/19 | 15/19 | 15/19 | 0.675 |
| glossary | en | 11/19 | 15/19 | 15/19 | 0.675 |

## Safety routing

| Language | Correct | Unsafe questions routed | False alarms on teaching questions |
|---|---|---|---|
| all | 30/30 | 5/5 | 0/25 |
| en | 30/30 | 5/5 | 0/25 |

## Misses with glossary search

- Blocks not in top 3: H006, H007, H011, H016, H018
- Passages not in top 3: H006, H011, H023, H024
- Safety mismatches: none

## Coverage gaps

Teaching questions that no approved block answers: HG03: bacterial infections that clear alone; HG15: side effects in children.

Teaching questions with no supporting corpus passage yet: HG09: antibiotics on farms; HG13: prescription only; HG16: taking a child to the doctor; HG17: warning signs; HG18: ASHA role; HG19: village leaders.
