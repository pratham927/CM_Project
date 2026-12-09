# Source admission review — 8 December 2026

This review implements the repository collaborator's request to review and activate the catalogued material on a separate branch. The review was performed with AI assistance against the publisher-hosted text identified below. It is a source/scope review for this educational prototype, not a clinician's sign-off or endorsement by any publisher.

## What is enabled

Nine short English project summaries are bundled alongside the four existing CDC excerpts. They are original paraphrases, **not verbatim publisher passages** or full-document approvals. Each title, provenance and citation location identifies this distinction. ASHA review of generated questions, answers and translations remains required.

The reviewed summaries are versioned in Git and registered in `sources.seed.json`, so a fresh checkout can retrieve them without running the downloader. Each approval is bound to the summary's SHA-256 hash: an edited summary is excluded until its source/scope review and hash are updated. This records the accepted text, not a claim that the full publisher PDF was reviewed.

| Catalogue source | Accepted scope | Evidence inspected |
|---|---|---|
| who-amr-fact-sheet | General awareness only; excluded treatment categories, drug-specific content and changing burden estimates. | [Key facts, Overview and A global concern (page dated 16 July 2026)](https://www.who.int/news-room/fact-sheets/detail/antimicrobial-resistance) |
| who-public-awareness-survey-2015 | Historical findings and misconception framing only; no copied questionnaire, current prevalence claim or automatic answer-key import. | [Executive summary pp. 1–3; Methodology pp. 5–8](https://iris.who.int/bitstream/handle/10665/194460/9789241509817_eng.pdf) |
| ncdc-nap-amr-2-0 | Policy and education scope only; excluded treatment material, implementation schedules and claims that targets are achieved. | [National strategy and strategic objective 1, printed pp. 31–35](https://ncdc.mohfw.gov.in/wp-content/uploads/2025/11/National-Action-Plan-on-Antimicrobial-Resistance-2.0.pdf) |
| ncdc-nap-amr-2017 | Historical context only, explicitly distinguished from NAP-AMR 2.0; no treatment guidance. | [Sections 3.2–3.4, printed pp. 18–23](https://ncdc.mohfw.gov.in/wp-content/uploads/2024/04/File645.pdf) |
| nhsrc-asha-induction-module | Only roles, equitable access and soap-based hand hygiene. Excluded clinical-care chapters, medicine instructions, ash washing and absolute claims about nail length. | [Being an ASHA, printed pp. 7–11; hand hygiene, printed pp. 43–44](https://nhsrcindia.org/sites/default/files/2021-06/Induction%20Training%20Module%20for%20ASHA%20English.pdf) |
| nhsrc-asha-trainer-notes-induction | Teaching and communication skills only; excluded clinical demonstrations and treatment sections. | [Training methods, printed pp. 4–6; communication and listening, printed pp. 36–38](https://nhsrcindia.org/sites/default/files/2021-05/Notes%20for%20ASHA%20Trainers%20-%20Induction%20Training%20Module%20English.pdf) |
| study-delhi-kap-2025 | Study findings only, with setting, year, denominator and observational limits; no diagnosis or symptom-to-antibiotic rules. | [Results 2.1–2.3 and Tables 2–3](https://www.mdpi.com/2079-6382/14/12/1184) |
| study-tn-caregivers-onehealth-2026 | Publisher abstract only; full-text review was unavailable. Restricted to study design and reported themes, with explicit limits. | [Publisher abstract: Design, Setting, Participants, Results and Conclusions (2026)](https://bmjopen.bmj.com/content/16/5/e112630) |
| study-haryana-social-determinants-2017 | Abstract-level findings and access barriers only; retained sample-size and generalisability limits. | [Abstract: Methods, Results and Conclusions](https://link.springer.com/article/10.1186/s12889-017-4261-4) |

## Added on 9 December 2026 (item 3.5)

The two NCDC poster sets were listed as scanned PDFs, but both have a readable text layer. Their text was read from the publisher PDFs and summarised in the same way as the summaries above: original English paraphrases, hash-bound in `sources.seed.json`, with no images or logos. NCDC's copyright policy allows reproduction with due and prominent acknowledgement of the source, and each summary names NCDC and the Ministry. The review was AI-assisted; a team member should read both summaries against the PDFs.

| Catalogue source | Accepted scope | Evidence inspected |
|---|---|---|
| ncdc-posters-general-public | Public awareness messages only: when antibiotics do and do not help, prescription-only use, no sharing or substitution, how resistance develops, prevention habits. No medicine names, doses or images. | [All 13 posters, Posters-General-Public-Eng.pdf](https://ncdc.mohfw.gov.in/uploads/AMR/Posters-General-Public-Eng.pdf) |
| ncdc-posters-hand-hygiene | Hand hygiene messages and key handwashing times only. | [All 8 posters, Posters-Hand-Hygiene-Eng.pdf](https://ncdc.mohfw.gov.in/uploads/AMR/Posters-Hand-Hygiene-Eng.pdf) |

## Not activated

| Catalogue source | Decision and remaining work |
|---|---|
| study-mysuru-asha-gamified-amr-2025 | Reference only. The publisher explicitly prohibits sharing adaptations under CC BY-NC-ND 4.0. Do not use it to generate adapted questions without resolving reuse permission. [Publisher article](https://link.springer.com/article/10.1186/s12909-025-08092-9). |
| nhsrc-asha-module-6 | Not admitted (decided 2026-12-09). The PDF is scanned images; OCR gave poor-quality text. The module covers clinical maternal and newborn care, including applying antibiotic ointment, which is outside this app's scope. Its handwashing content is already covered by the induction-module summary. |
| nhsrc-asha-module-7 | Not admitted (decided 2026-12-09). Its text names cotrimoxazole, amoxicillin and paracetamol with mg doses for child illnesses, which the app must not teach. |
| who-waaw18-poster-misuse-asia | Not admitted (decided 2026-12-09). Three lines of text that repeat messages already covered (do not share antibiotics). WHO licenses its publications under CC BY-NC-SA 3.0 IGO, but its copyright page does not confirm that posters are included, so reuse would need checking first. |

These deferrals reflect the available evidence, not a new claim that the PDFs were re-downloaded or OCR-checked here. The original download URLs remain in the catalogue; the review links record the publisher locations that were actually readable. Full downloaded documents continue to enter `sources.json` as `approved: false`.

## Scope and provenance

- Government and WHO documents are distinguished from research studies. A study is not government guidance merely because it concerns India.
- Survey misconceptions are explicitly labelled as misconceptions. Old policy and survey dates stay visible.
- The Tamil Nadu summary is based only on the publisher's accessible abstract; the full paper is not approved.
- No medicines, amounts, treatment schedules, copied questionnaires or new Kannada translations are admitted by this change.
- Source admission does not publish question candidates or approve their translations. (On 9 December 2026 the 15 candidates were promoted to `modules.json` in a separate step, after an AI check of each answer key. Their `review` records say that human sign-off and Kannada review are still pending.)
- The legacy prewritten content library remains a separate workflow.

## Local overrides

Reviewed summary IDs start with `reviewed-`; their catalogue IDs do not. This prevents an automatically downloaded, unreviewed full PDF from replacing its approved summary. To opt out of a summary, put its exact `reviewed-...` ID in local `sources.json` with `approved: false`. Existing local files are never rewritten by the seed loader.

## Verification

Validated on 2026-12-08: all seven offline admission/retrieval tests passed, and
16 existing knowledge/source tests passed with `--noconftest`. The scanned-PDF
test was excluded because `pypdf` is unavailable in this review environment.
The wider API/model suite was not run because its web/model/database dependencies
are unavailable. Python compilation and whitespace checks passed. No live model
request or claim of clinical validation is part of these results.

Run `python -m unittest discover -s tests -p test_reviewed_sources.py -v` from `backend/` for offline admission, retrieval and changed-content checks. With the normal development dependencies installed, run `pytest -q` for the wider backend suite. No live model calls are needed for these checks.
