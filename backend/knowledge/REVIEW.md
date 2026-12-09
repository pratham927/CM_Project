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

## Not activated

| Catalogue source | Decision and remaining work |
|---|---|
| study-mysuru-asha-gamified-amr-2025 | Reference only. The publisher explicitly prohibits sharing adaptations under CC BY-NC-ND 4.0. Do not use it to generate adapted questions without resolving reuse permission. [Publisher article](https://link.springer.com/article/10.1186/s12909-025-08092-9). |
| nhsrc-asha-module-6 | Deferred. The existing catalogue reports an image-only PDF. No readable text was reviewed in this change; OCR and a passage-level review are still needed. |
| nhsrc-asha-module-7 | Deferred. The catalogue flags likely treatment content. No whole-document approval or unreviewed passages were added. |
| ncdc-posters-general-public | Deferred. The catalogue reports a large scanned PDF; readable text and passage review are still needed. |
| ncdc-posters-hand-hygiene | Deferred. The catalogue reports a scanned PDF; readable text and passage review are still needed. |
| who-waaw18-poster-misuse-asia | Deferred. Poster text and reuse terms were not reviewed in this change. |

These deferrals reflect the available evidence, not a new claim that the PDFs were re-downloaded or OCR-checked here. The original download URLs remain in the catalogue; the review links record the publisher locations that were actually readable. Full downloaded documents continue to enter `sources.json` as `approved: false`.

## Scope and provenance

- Government and WHO documents are distinguished from research studies. A study is not government guidance merely because it concerns India.
- Survey misconceptions are explicitly labelled as misconceptions. Old policy and survey dates stay visible.
- The Tamil Nadu summary is based only on the publisher's accessible abstract; the full paper is not approved.
- No medicines, amounts, treatment schedules, copied questionnaires or new Kannada translations are admitted by this change.
- The 15 existing draft question candidates remain drafts. Source admission does not publish them or approve their translations.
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
