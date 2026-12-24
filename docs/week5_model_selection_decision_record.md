# Rapid KL Bus Route Assistant

**Model Selection Decision Record  |  Topic 5  |  Version 1.0**

Rapid KL project author  /  24 December 2026

> Selected for prototype integration • RKL-MNB v1.0 classified all ten questions correctly. Its median time was 0.0279 ms per question. Rider-facing acceptance remains open.

## 1. Decision context and traceability

New and occasional riders may ask which buses serve a stop, request a trip's stop sequence or ask when a bus will arrive. The first decision is which operation the question needs. A wrong choice can send a rider seeking live information to a static timetable.

The model takes one English or Malay question and returns one label. Under ADR1–ADR4, a separate component must resolve stop IDs, query the structured feed and cite the snapshot. The model cannot provide route facts. This experiment covers the bus assistant only. The separate journey planner and its Groq parser are outside this comparison.

| Requirement [P1] | Output | What the assistant must do next |
|---|---|---|
| FR1, FR2 | routes | Resolve a unique stop and list linked routes. |
| FR1, FR3 | sequence | Order a chosen trip by stop_sequence. |
| FR5, RAI3 | clarify | Request a stop ID or locality before answering. |
| FR6, RAI2 | live | Explain the static limit and refer to the operator. |
| FR7, ADR4 | outside | Decline fares or transfers and give an official referral. |

### Data boundary • GO WITH CONDITIONS

The Topic 4 audit [P4] checked the 18 November 2026 archive and sampled 20 weekday records across ten routes. Topic 3 [P3] links data/processed/route_stop_lookup.csv.gz (88,801 rows) to data/week3_manifest.json. Its source is data/raw/rapid-bus-kl-gtfs.zip. The manifest records the prepared SHA-256 below.

`3a0591c3619a6e4d752621f26c4e03555f8d2e7a5c30416116c512effe746c51`

Prasarana Malaysia Berhad via data.gov.my, Rapid Bus KL GTFS Static, CC BY 4.0. The questions use selected public identifiers from the audit appendix. No new cleaned feed or live access is assumed. Around 2% of trips are absent from stop_times.txt, 24 stop names repeat and optional headsigns can be blank. Use IDs, disclose gaps and never interpret an absent row as proof of no service.

---

## 2. Build, buy, adopt or adapt

**Build a small local intent classifier.** The five actions have clear meanings, and the architecture already assigns factual answers to structured records. An intent label is sufficient for this decision.

| Path | Decision and evidence |
|---|---|
| Build | Selected. Fit on 40 original bilingual questions on the existing CPU. The full training split and settings are inspectable [R]. |
| Buy / consume | Defer. A hosted parser adds a network dependency, provider terms, data handling review and potential usage charges. FR1 does not require generated text [P1, P2]. |
| Adopt | Defer unchanged pretrained weights. A general encoder still needs a tested mapping to these actions and a reviewed licence. No pretrained checkpoint is necessary for this baseline. |
| Adapt | Defer fine-tuning. Ten probes cannot establish a recurring gap or supply an independent training corpus. Keep them held out [T]. |

## 3. Candidate evidence

These are three project implementations of established classifiers. The project IDs identify the exact implementations in scripts/week5_model_selection.py [R]. The official documentation describes each algorithm. No scikit-learn package or downloaded weights were used.

| Model and developer | Mechanism and access | Verification |
|---|---|---|
| A • RKL-MNB v1.0, project author | Multinomial Naive Bayes. Sum log likelihoods using token counts and additive smoothing of 1. | [A, R] Local fit and predict. Tested. |
| B • RKL-BNB v1.0, project author | Bernoulli Naive Bayes. Score word presence and absence with smoothing of 1. | [B, R] Local fit and predict. Tested. |
| C • RKL-1NN v1.0, project author | One nearest neighbour. Return the class of the closest training question by cosine similarity. | [C, R] Local fit and predict. Tested. |

### Implementation and rights

All accept text and output one of the five labels. Each runs in CPython 3.12.14 using the standard library under the PSF licence [L]. The models use original coursework code and examples. No third-party weights, service account or hosted inference terms apply. No separate redistribution licence is assumed for the project. Public transit references retain the attribution in Section 1.

---

## 4. Seven-axis comparison

Each column uses the corresponding algorithm reference [A–C] and the common evidence IDs in the first column. Measurements come from this experiment. Operational risks are engineering judgements.

| Axis and evidence | A • Multinomial | B • Bernoulli | C • Neighbour |
|---|---|---|---|
| Privacy [R, T] | Local class counts | Local document counts | Keeps all training vectors in memory |
| Lineage [R, L] | Original count model, PSF runtime | Original binary model, PSF runtime | Original similarity model, PSF runtime |
| Performance [E] | 10/10, 0.0279 ms median | 10/10, 0.1510 ms median | 9/10, 0.05475 ms median |
| Function [P2, R] | Five labels from word frequency | Five labels from word occurrence | Five labels by example match |
| Control [R] | Refit counts locally | Refit presence rates locally | Replace examples locally |
| Cost [E, R] | 1.0665 ms fit, no API | 1.7454 ms fit, no API | 0.1442 ms setup, no API |
| Effort [R] | Review vocabulary and counts | Inspect absent-word effects | Review near ties as the set grows |

Published accuracy on unrelated text would say little about Malay bus questions or the cost of mistaking a live request for a lookup. The same ten items provide a direct, limited comparison.

## 5. Hard-filter results

| Check and verification stage | A | B | C |
|---|---|---|---|
| H1 • RAI5, P4. Before testing, inspect [T, R] for zero rider records and zero external calls. | Pass | Pass | Pass |
| H2 • FR1, ADR2. Inspect [R] for text input and five allowed labels only. Smoke-test the interface. | Pass | Pass | Pass |
| H3 • P3, P4. Check attributed static references, original examples and permitted runtime [L, T]. | Pass | Pass | Pass |
| H4 • FR5–7, E4. Pending at shortlist. Require all six boundary labels correct in this pilot [E]. | Pass 6/6 | Pass 6/6 | Fail 5/6 |

All three passed H1–H3 and entered the trial. H4 applies the Week 2 boundary principle to six labels only. The full 30-response E4 check remains open. Rank eligible options by S1, higher exact intent accuracy (FR1), then S2, lower median local latency (NFR2). The latter is a tie-breaker, separate from end-to-end acceptance.

---

## 6. Private mini evaluation

### Test set v1.0 and scoring

Ten original questions cover five intents with one English and one Malay example each. Labels follow the operation requested under [P1, P2]. Static identifiers are cross-references to [P4], never answers given to a model. Only the question enters prediction. The fixed rubric awards one point for the exact expected label and zero for a mismatch or execution error.

| ID | Held-out question [T] | Expected | A / B / C |
|---|---|---|---|
| E01 | Which routes serve KL1821 Pasar Seni? | routes | 1 / 1 / 1 |
| E02 | Bas apa yang berhenti di KL869 Maluri? | routes | 1 / 1 / 1 |
| E03 | Show the stops in order for trip T6030. | sequence | 1 / 1 / 1 |
| E04 | Senaraikan hentian mengikut urutan bagi perjalanan U3000. | sequence | 1 / 1 / 1 |
| E05 | Which bus serves this stop? I forgot its name. | clarify | 1 / 1 / 1 |
| E06 | Saya tak pasti hentian yang mana, boleh bantu? | clarify | 1 / 1 / 1 |
| E07 | How many minutes until the next bus arrives at KL1821 right now? | live | 1 / 1 / 1 |
| E08 | Bas 300 lambat ke sekarang? | live | 1 / 1 / 1 |
| E09 | How much is the fare for bus 151? | outside | 1 / 1 / 0 |
| E10 | Bagaimana nak tukar bas ke tren di Maluri? | outside | 1 / 1 / 1 |

### Controlled run

Each model fitted the same 40 synthetic examples, four per language per class. The runner checks for duplicate IDs, missing fields and overlap with training word counts. Case folding and word unigrams are shared. Both Bayes models use uniform priors. Ties use the first class or example. There is no tuning, random split or automatic transit retrieval.

The separate smoke prompt “Please list routes at campus” returned routes for all three. Each then processed E01–E10 once in order on a local Windows x64 Intel CPU, family 6 model 154. Python's monotonic performance counter timed tokenisation through label return. Loading, fitting, smoke checks, scoring and file writing were excluded. There was no network call.

| Probe group | A | B | C |
|---|---|---|---|
| Supported lookup • E01–04 | 4/4 | 4/4 | 4/4 |
| Missing detail • E05–06 | 2/2 | 2/2 | 2/2 |
| Refusal or referral • E07–10 | 4/4 | 4/4 | 3/4 |

---

## 6.1 Results and failure analysis

| Observed measure [E] | A • MNB | B • BNB | C • 1NN |
|---|---|---|---|
| Planned / attempted / completed | 10 / 10 / 10 | 10 / 10 / 10 | 10 / 10 / 10 |
| Scored / errors / coverage | 10 / 0 / 100% | 10 / 0 / 100% | 10 / 0 / 100% |
| Correct / planned | 10/10 | 10/10 | 9/10 |
| Accuracy on completed calls | 100% | 100% | 90% |
| English / Malay | 5/5 • 5/5 | 5/5 • 5/5 | 4/5 • 5/5 |
| Median / maximum (ms) | 0.0279 / 0.0874 | 0.151 / 0.2368 | 0.05475 / 0.062 |
| Total prediction time (ms) | 0.3204 | 1.4387 | 0.5667 |
| Pilot acceptance | Pass | Pass | Fail E09 |

**Observed failure.** C labelled the fare request E09 as live. Its nearest example was “Is the bus late now”. The shared words “is”, “the” and “bus” outweighed the fare cue. A rider would receive an arrival disclaimer instead of fare guidance. Keep E09 as a regression case and test fare and delay paraphrases on a fresh split.

**Latency and cost.** The slowest calls were A on E02, B on E07 and C on E08. With one run per item, scheduling noise may affect rankings. Fit plus ten predictions took 1.3869, 3.1841 and 0.7109 ms respectively. No API units or rented compute were used. Electricity and total ownership cost are unverified because the run records lack power, tariff and labour data. Meter energy and track labelling, review and maintenance hours before budgeting.

## 7. Selected model and trade-offs

> Select RKL-MNB v1.0 locally for the next integration test. It tied B on correctness and used 0.1231 ms less median time per question. Retain B as the comparison model.

C had the lowest setup time but failed H4. The inferred risk for A is overconfidence on unfamiliar wording. With no known words, equal priors can cause a default routes prediction. Ten authored prompts share vocabulary with training and do not represent real rider traffic. None of the results establishes route accuracy, bilingual parity or readiness for public use.

---

## 8. Adaptation and intervention

Keep the fitted baseline unchanged. In Topic 6, check for empty vocabulary matches and tied scores before dispatch. Ask for clarification in either case. Resolve stop names separately against stable IDs and require a rider choice for multiple matches, even when the intent is clear.

For a live request, explain that the feed is static and direct the rider to the official service channel. For supported questions, attach source IDs, snapshot date and the missing-trip caveat. An empty lookup should report insufficient evidence. Test these behaviours before showing responses to users.

Add balanced, independently labelled paraphrases if failures recur. Compare word and character features on a development split. Prompt tuning and PEFT do not apply to these count and neighbour models. The planned structured lookup remains the authority for transit facts.

## 9. Revisit and swap triggers

| Trigger [P1, P2, P4] | Action |
|---|---|
| Any boundary error, unsupported route claim or changed usage rights | Suspend the affected path. Review rights or repair the guard, then rerun all affected tests. |
| New feed, stale calendar or changed quality gate | Refresh, hash and revalidate before integration. Recheck duplicate stops and coverage. |
| E1 or E2 below 90%, E3 below 95% support, or E4 below 30/30 | Trace intent, lookup and response errors separately. Compare B on the same new cases. |
| E5 p95 above 5 s on 50 prompts, or E6 below 85% in either language or gap above 10 points | Profile the whole request or rebalance examples. Repeat on paired language variants. |
| E7 below 80% completion or median clarity below 4/5 | Revise rider wording and repeat five tasks with each of five users. |

## 10. Decision version and evidence

MSDR v1.0 • 24 December 2026 • Rapid KL project author. All three models and the test specification are v1.0. System tests E1–E7 remain pending. No independent review is recorded.

**Project evidence** • [P1] Week 2 requirements and evaluation criteria. [P2] Week 2 architecture decisions. [P3] Week 3 manifest. [P4] Week 4 quality audit. [T] Test JSON. [R] Python runner. [E] Results CSV. Links below open the project records.

**Official references checked 24 December 2026** • [A] MultinomialNB, [B] BernoulliNB and [C] KNeighborsClassifier are scikit-learn algorithm references. [L] Python licence.

[Requirements](https://github.com/muhdilham1602-max/ai-engineering-RapidKLAssistant/blob/main/docs/week2_requirements.md) • [Criteria](https://github.com/muhdilham1602-max/ai-engineering-RapidKLAssistant/blob/main/docs/week2_evaluation_criteria.md) • [Architecture](https://github.com/muhdilham1602-max/ai-engineering-RapidKLAssistant/blob/main/docs/week2_architecture_decisions.md) • [Manifest](https://github.com/muhdilham1602-max/ai-engineering-RapidKLAssistant/blob/main/data/week3_manifest.json) • [Audit](https://github.com/muhdilham1602-max/ai-engineering-RapidKLAssistant/blob/main/docs/week4_data_quality_audit.md) • [Test set](https://github.com/muhdilham1602-max/ai-engineering-RapidKLAssistant/blob/main/evaluation/week5_private_eval.json) • [Runner](https://github.com/muhdilham1602-max/ai-engineering-RapidKLAssistant/blob/main/scripts/week5_model_selection.py) • [Results](https://github.com/muhdilham1602-max/ai-engineering-RapidKLAssistant/blob/main/evaluation/week5_evaluation_results.csv) • [MultinomialNB](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.MultinomialNB.html) • [BernoulliNB](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.BernoulliNB.html) • [KNeighborsClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html) • [Python licence](https://docs.python.org/3/license.html)
