# Lecture 08 answers

## Exercise

### Procedure and decisions

I tested whether the quality gate could detect a change in citation behavior that deterministic tests might miss. I expected citation compliance to decline when I removed the citation instruction from `app/agent.py` in STEP 2 and to recover when I restored the line in STEP 3. I used my English STEP 1 run as the baseline. The Japanese reference measurements in `data/eval/lec08_baseline.json` describe a separate experiment.

Stage 0 ran unit tests without calling the live model and compared configuration fingerprints. Stage 1 generated answers and applied four deterministic rules. Each answer needed a recognized lecture and page citation, a call to `search_materials`, no reported search error, and a citation for the expected lecture. Every case had to pass.

I used the three fixed questions in [the course evaluation set](../../data/eval/lec08_regression.jsonl) to compare the same tasks across runs. The five stages of AI engineering, LoRA training, and the agent loop each target a different lecture, making it possible to check lecture attribution across three topics. The [course protocol](problem.md) defines this small regression set.

| Step / MLflow run | Unit tests | Regression cases passed | Citation rate | Mean latency | Exit code | Decision |
|---|---|---|---|---|---|---|
| STEP 1 / baseline (`ba7537a`) | 77/77 | 3/3 | 100% | 3.3 s | 0 | PASS |
| STEP 2 / `no-citation` | 77/77 | 0/3 | 0% | 15.0 s | 1 | FAIL |
| STEP 3 / `restored` | 77/77 | 3/3 | 100% | 5.7 s | 0 | PASS |

### Recorded conditions and diagnosis

I compared the parameters of all three runs in the MLflow experiment `lec08-gate`. Only the instruction fingerprint changed among the gate's configuration categories. All three runs recorded Git commit `ba7537a`, so the commit alone would have missed the uncommitted edit in STEP 2.

| MLflow parameter | Recorded value across steps 1–3 |
|---|---|
| `model_version` | `gemini-3.5-flash-lite` |
| `instructions_sha` | `28311a20723b` → `189ff346c6ad` → `28311a20723b` |
| `tools_sha` | `e67806e80b63` |
| `index_sha` | `330f1c05596a` |
| `embedding_model` | `gemini-embedding-001 (768 dimensions)` |
| `rag_top_k` | 5 |
| `eval_set` | `data/eval/lec08_regression.jsonl v1` |
| `eval_set_sha` | `842df824d9ab` |
| `judge` | Rule-based checks (no LLM judge) |

The aggregate citation rate followed the PASS → FAIL → PASS pattern, while the search error rate remained 0%. I inspected the traces to distinguish a missing reference from a failed search. For the first two baseline questions, a `GoogleModel.request` initiated a search, `search_materials` returned pages, and a second model request produced the answer. Both the baseline and STEP 2 retrieved Lecture 01 p.34 and Lecture 02 p.52 for their respective questions. For LoRA, the entire set of five retrieved pages was identical across all three runs.

In STEP 2, every answer failed both `citation` and `expected_lecture`. The latter looks for the expected lecture among parsed citations. With no recognized citation, it must fail even if the answer discusses the correct topic. The traces and the recovery after restoration therefore point to a regression in how the model presented evidence. The checks alone cannot determine whether the answers were factually correct.

Matching fingerprints help reproduce the recorded conditions, but generated queries and results can still vary. For example, the agent retrieved different page sets for the Lecture 03 question in steps 1 and 3. Mean latency also differed between those runs despite identical configurations. With one round per condition and no control over service load, I cannot isolate the effect of the instruction on latency.

The run IDs below link the aggregate metrics to individual traces and case results. The execution logs supply test counts and exit codes. MLflow marked all three runs `FINISHED`, including the run that failed the gate.

| Run | MLflow run ID |
|---|---|
| Baseline | `9da939628a344485acc9aba65d2d655a` |
| `no-citation` | `2e5fdbd7f169465894cc957b5aafa9d6` |
| `restored` | `1b7174c7534a4dc3968d14e436b0c249` |

## Homework

### Basic — Evaluation of the fallback model

I changed only `AIE_MODEL` among the configuration inputs and repeated the same questions for three rounds. MLflow recorded the original `instructions_sha` of `28311a20723b` and matching tool, index, and evaluation fingerprints. The comparison uses the recorded `model_version` for each run.

| Metric | STEP 1 · `gemini-3.5-flash-lite` | `backup-model` · `gemini-3.1-flash-lite` |
|---|---|---|
| Cases passed | 3/3 | 8/9 |
| Pass rate | 100% | 88.9% |
| Citation rate | 100% | 88.9% |
| Search error rate | 0% | 0% |
| Model requests per question | 2.33 | 2.00 |
| Mean / median / maximum latency | 3.3 / 2.6 / 5.4 s | 2.7 / 2.5 / 4.1 s |
| Mean input tokens per question | 3,358.7 | 2,234.1 |
| Mean output tokens per question | 232.0 | 225.7 |
| Estimated USD per question | 0.0015876 | 0.0008970 |
| Exit code | 0 | 1 |

I divided each run's token and cost totals by its number of completed answers, including answers that failed a quality check. For `backup-model` (MLflow run `41b91dc69e74405db1f51a545d4177ae`), the nine answers accounted for 20,107 input tokens, 2,031 output tokens, and an estimated USD 0.00807325. These estimates may exclude failed attempts.

The alternative passed 2/3, 3/3, and 3/3 cases across successive rounds. In round 1, `lec02-lora` lacked a citation in a recognized format. The same five pages were retrieved in round 2, when the answer passed. This variation matters for a fallback that must meet the same citation requirements on every request.

The alternative used fewer requests and input tokens per answer. Its mean latency was 0.6 s lower, although the medians differed by only 0.1 s. Automatic retries recovered from HTTP 429 rate limits. The gate times the completed attempt, so the reported latencies exclude time spent waiting between attempts. The 0% search error rate measures tool errors and says little about model availability.

**Fallback decision.** I would retain the alternative for further testing but would not enable automatic fallback. One citation failure was enough to fail the gate. Three repeated questions provide limited evidence about other workloads. Before deployment, I would compare both models over matched rounds on a broader set and measure completion rates and elapsed time including retries.

### Implementation — Citation provenance rule

I changed `app/gate.py` and `tests/test_gate.py`. The function `citation_pages()` reuses the existing `CITATION` parser to extract all recognized primary `(lecture, page)` pairs, including multiple references and lists such as `Lecture 2 · PDF p.51, p.52`. `check_answer()` adds `cited_pages_retrieved`, displayed as **Cited pages**, and evaluates the following condition.

```text
cited_pages ⊆ retrieved_pages
```

A pair keeps page 52 in Lecture 2 distinct from page 52 in Lecture 3. Sets remove duplicates and make order irrelevant. Every recognized pair in the answer must occur among the pages returned for that question. The agent may cite only some of the retrieved pages, but a single unreturned page in a list fails the rule.

`run_case()` applies the same parser to search results and uses the hit's lecture and page metadata when it cannot parse a label. In `Lecture 2 · Japanese source p.52 · translated PDF p.75`, page 52 is primary. Counting the linked page 75 as independently retrieved would allow an unsupported page reference. When the translated PDF is primary, its displayed page 75 takes precedence over an internal page number of 52.

In `tests/test_gate.py`, I checked that retrieving only `(2, 52)` permits p.52 and rejects p.99. I also tested multiple citations, lists with and without missing pages, a different lecture, plain PDF labels, and Japanese and translated labels in both orders. An answer with no recognized citations yields the empty set, a subset of every retrieved set. The original `citation` rule independently rejects that answer. All four original checks remain active.

| Validation or metric | Result |
|---|---|
| `tests/test_gate.py` | 31/31 passed |
| Full deterministic suite | 99/99 passed |
| `git diff --check` after implementation | Passed |
| MLflow run `new-rule` | 3/3 regression cases PASS |
| Citation / expected-lecture rate | 100% / 100% |
| Search error rate | 0% |
| Model responses / searches per question | 2.33 / 1.33 |
| Mean / median / maximum latency | 11.84 / 9.86 / 15.90 s |
| Input / output tokens | 9711 / 615 |
| Recorded estimated cost | USD 0.0044508 |
| Exit code | 0 |

In the single `new-rule` run (`312688bd328c409f81d6da8ed21e94bf`), an automatic retry recovered from a transient HTTP 503. All three answers passed **Cited pages**. The check uses only the answer and tool results already in memory, so it requires no additional model call. It establishes citation provenance for recognized pairs. A retrieved page can still be irrelevant to the claim it accompanies.

### Advanced — Quality gate in GitHub Actions

I added `.github/workflows/gate.yml` in commit `ae03f17` and configured `GEMINI_API_KEY` separately in GitHub Actions and Codespaces. On a pull request or manual dispatch, the workflow installs dependencies from the lockfile and runs Stage 0. With the Actions secret available, it then runs the full gate. Both commands use `--no-record`, so the workflow logs preserve the CI results.

I tested the workflow in [experimental PR #9](https://github.com/Emma3TC-main/lecture-ai-engineering-2026-en/pull/9), from `lec08-gate-test` into `lec08`. Commit `adbdbf2` removed the citation instruction, and revert commit `e490fbc` restored it.

| CI state | Commit | Stage 0 | Stage 1 | Citation rate | Exit code | Result |
|---|---|---|---|---|---|---|
| Citation regression | `adbdbf2` | 99 tests PASS | 0/3 passed | 0% | 1 | Failed check |
| Restored instruction | `e490fbc` | 99 tests PASS | 3/3 passed | 100% | 0 | Successful check |

In the [failed workflow run](https://github.com/Emma3TC-main/lecture-ai-engineering-2026-en/actions/runs/49194100537), Stage 0 succeeded and Stage 1 completed all three evaluations. The 0% citation rate and exit code 1 identify the intended quality failure. The job reached a decision without an infrastructure interruption.

In the [successful workflow run](https://github.com/Emma3TC-main/lecture-ai-engineering-2026-en/actions/runs/49194539068) after the revert, **Cited pages** passed for all three cases. The search error rate was 0% and mean latency was 6.8 s. An automatic retry recovered from a transient HTTP 503. GitHub confirmed that PR #9 was **closed without merge**.

The failed check exposed the regression before integration. To make a passing result mandatory, I would configure a required status check through branch protection or a ruleset and require CODEOWNERS review for changes to the evaluator, regression data, and workflow. The current workflow warns and skips Stage 1 if `GEMINI_API_KEY` is absent. A policy requiring live evaluation would also need to prevent a skipped evaluation from satisfying the merge requirement. The experiment did not establish that these policies were enabled.

### Technical conclusions and limitations

The clearest diagnostic evidence came from LoRA. The same five pages were available in all three exercise runs, yet citation compliance changed when I removed and restored the instruction. MLflow linked those outputs to the instruction fingerprint and tool traces, making the regression traceable even though the Git commit stayed constant.

The results illustrate two complementary roles for validation in LLMOps. Deterministic tests specify how the evaluator should treat a given answer. Live regression cases reveal whether the model produces an acceptable answer under the recorded conditions. CI brings both results into change review, while a separate semantic assessment would be needed to determine whether the evidence supports each claim.

The three questions demonstrate this workflow on a narrow sample. Variability across fallback rounds and the observed retries show why operational decisions also need repeated measurements of quality, availability, and end-to-end latency.
