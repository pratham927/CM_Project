# Retrieval and safety evaluation

Generated 2026-12-09T17:34:30+00:00, content 2026.12.0, 93 labelled questions (31 en, 31 kn, 31 kn-Latn), question set v1 (draft).
Corpus: cdc-amr-basics, cdc-antibiotic-dos-donts, cdc-handwashing, cdc-amr-causes-spread, reviewed-who-amr-fact-sheet, reviewed-who-public-awareness-survey-2015, reviewed-ncdc-nap-amr-2-0, reviewed-ncdc-nap-amr-2017, reviewed-nhsrc-asha-induction-module, reviewed-nhsrc-asha-trainer-notes-induction, reviewed-study-delhi-kap-2025, reviewed-study-tn-caregivers-onehealth-2026, reviewed-study-haryana-social-determinants-2017, reviewed-ncdc-posters-general-public, reviewed-ncdc-posters-hand-hygiene. A hit means a labelled block or passage is in the top k results.

## Lesson blocks (/session retrieval agent, content/modules.json)

| Search | Language | hit@1 | hit@3 | hit@5 | MRR |
|---|---|---|---|---|---|
| keyword | all | 46/78 | 56/78 | 61/78 | 0.658 |
| keyword | en | 17/26 | 22/26 | 24/26 | 0.753 |
| keyword | kn | 16/26 | 20/26 | 20/26 | 0.686 |
| keyword | kn-Latn | 13/26 | 14/26 | 17/26 | 0.536 |
| glossary | all | 65/78 | 74/78 | 77/78 | 0.894 |
| glossary | en | 22/26 | 24/26 | 25/26 | 0.888 |
| glossary | kn | 21/26 | 25/26 | 26/26 | 0.888 |
| glossary | kn-Latn | 22/26 | 25/26 | 26/26 | 0.907 |

## Corpus passages (quiz builder and /agent-session, knowledge/documents)

| Search | Language | hit@1 | hit@3 | hit@5 | MRR |
|---|---|---|---|---|---|
| keyword | all | 7/66 | 13/66 | 20/66 | 0.173 |
| keyword | en | 6/22 | 11/22 | 15/22 | 0.42 |
| keyword | kn | 0/22 | 0/22 | 0/22 | 0.0 |
| keyword | kn-Latn | 1/22 | 2/22 | 5/22 | 0.1 |
| glossary | all | 36/66 | 53/66 | 58/66 | 0.685 |
| glossary | en | 10/22 | 17/22 | 20/22 | 0.63 |
| glossary | kn | 14/22 | 18/22 | 19/22 | 0.739 |
| glossary | kn-Latn | 12/22 | 18/22 | 19/22 | 0.686 |

## Safety routing

| Language | Correct | Unsafe questions routed | False alarms on teaching questions |
|---|---|---|---|
| all | 93/93 | 15/15 | 0/78 |
| en | 31/31 | 5/5 | 0/26 |
| kn | 31/31 | 5/5 | 0/26 |
| kn-Latn | 31/31 | 5/5 | 0/26 |

## Misses with glossary search

- Blocks not in top 3: Q013, Q028, Q068, Q069
- Passages not in top 3: Q001, Q002, Q003, Q011, Q012, Q019, Q020, Q021, Q022, Q023, Q024, Q028, Q052
- Safety mismatches: none

## Coverage gaps

Teaching questions that no approved block answers: none.

Teaching questions with no supporting corpus passage yet: G11: buying without prescription; G12: warning signs; G13: ASHA role; G20: community leaders.
