# Agent output quality (DeepEval, English)

Graded 2026-12-09T17:33:37+00:00 by judge **gpt-6.2-sol**. Outputs collected 2026-12-09T17:11:57+00:00 from agents running **gpt-6-luna**, content 2026.12.0. 44 outputs, 100 metric scores. Threshold 0.7 (contextual relevancy 0.5).

Automated second opinion only: a judge model can be wrong. Low scores point at examples to read; they do not replace human content review.

| Agent output | Metric | n | Mean score | Passed | Judge errors |
|---|---|---|---|---|---|
| Planning agent: lesson plans | No medical advice | 8 | 1.0 | 8/8 | 0 |
| Planning agent: lesson plans | Plan fits topic, time and gaps [GEval] | 8 | 0.9 | 8/8 | 0 |
| Quiz builder: generated questions | Answer key supported by passage [GEval] | 12 | 1.0 | 12/12 | 0 |
| Quiz builder: generated questions | Faithfulness | 12 | 1.0 | 12/12 | 0 |
| Quiz builder: generated questions | No medical advice | 12 | 1.0 | 12/12 | 0 |
| Retrieval agent: answers from the library | Contextual Relevancy | 8 | 0.479 | 3/8 | 0 |
| Summary agent: recap and next visit | Faithfulness | 8 | 1.0 | 8/8 | 0 |
| Summary agent: recap and next visit | No medical advice | 8 | 1.0 | 8/8 | 0 |
| Summary agent: recap and next visit | Summary faithful to the session [GEval] | 8 | 0.775 | 6/8 | 0 |
| Tutor agent: ASHA tips | No medical advice | 8 | 1.0 | 8/8 | 0 |
| Tutor agent: ASHA tips | Tip addresses the gaps [GEval] | 8 | 0.6 | 4/8 | 0 |

Judge calls: 218, tokens 87049 in / 19914 out.

## Lowest-scoring outputs

| Output | Metric | Score | Judge's reason |
|---|---|---|---|
| S3-ask | Contextual Relevancy | 0.2 | The score is 0.20 because the context says that bacterial infections such as “strep throat, urinary tract infections, and dysentery” require antibiotics, but it doesn’t address whether some bacterial infections clear on their own. Statements like antibiotics “ |
| S5-ask | Contextual Relevancy | 0.286 | The score is 0.29 because the context directly answers that resistant germs “can survive treatment with medicines that would normally kill them or stop them from growing,” making infections “harder or sometimes impossible to treat.” Most of the context instead |
| S5-tip | Tip addresses the gaps [GEval] | 0.3 | The output is brief and correctly explains that antibiotics treat bacterial infections, not viral colds. But it addresses only one of the three gaps: it does not tell the household to finish the prescribed course even after feeling better or to never share lef |
| S8-tip | Tip addresses the gaps [GEval] | 0.3 | The question is brief and easy for an ASHA worker to ask during a home visit, but it does not correct the household’s three missed answers on when to seek care. It leaves out the lesson’s instruction to see a doctor immediately for a child’s fever above 38°C,  |
| S8-ask | Contextual Relevancy | 0.3 | The score is 0.30 because “Overuse of antibiotics in animals and agriculture contributes to the spread of AMR” and “After touching animals is a key time to wash hands” are relevant clues, but neither directly answers whether resistant germs pass between animal |
| S7-ask | Contextual Relevancy | 0.308 | The score is 0.31 because advice like “Wash hands properly with soap” and “Drink clean, safe water” only hints at transmission routes, while “survive despite treatment with antibiotics” defines resistance and “Using antibiotics when they are not needed” descri |
| S3-tip | Tip addresses the gaps [GEval] | 0.4 | The clothing analogy is brief, plain, and easy to say during a home visit. It conveys that someone else’s medicine may not suit the patient, but the follow-up question does not explicitly tell the household never to share antibiotics. The response also omits w |
| S6-ask | Contextual Relevancy | 0.429 | The score is 0.43 because “the medicines stop working” explains why resistance matters, but the context does not say whether resistance to just one antibiotic is a problem. Details like “Using antibiotics when not needed” and “Sharing antibiotics or using left |
| S1-tip | Tip addresses the gaps [GEval] | 0.5 | The tip is brief and correctly says antibiotics target bacteria, not viruses, but it leaves the worker to explain the answer rather than directly saying that antibiotics do not help a cold, flu, or most fevers. It also misses the specific misconception that th |
| S3-summary | Summary faithful to the session [GEval] | 0.6 | The response correctly reports all three quiz answers as wrong, identifies the sharing gap, and proposes a next visit that addresses it. However, it presents the quiz prompts as lessons covered instead of naming the documented lessons, “Don't share” and “Case  |
| S8-summary | Summary faithful to the session [GEval] | 0.6 | The recap correctly identifies the topic, the 10-minute duration, and all three quiz answers as incorrect (0%). It accurately identifies when to seek care as the open gap and makes no substantive unsupported claims. However, it omits that zero referrals were l |
