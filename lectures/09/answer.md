# Lecture 09 answers

## Environment

- **Environment used —** I ran `open-quri` in GitHub Codespaces using my fork, [`Emma3TC-main/open-quri`](https://github.com/Emma3TC-main/open-quri). I used the local `learning-app` and `demo-api` through `pnpm dev`, with a new thread for every question. These runs did not use the hosted Quri service. Tracing was enabled with `QURI_TRACE=1`.
- **Model used in open-quri (`model=` in the `[versions]` trace line) —** `gemini-3.5-flash-lite`, through the Gemini API, for both Advanced runs and the separate prompt exercise.
- **Course index —** `apps/demo-api/data/index.sqlite`, from the Gemini course index distributed to students. The index fingerprint matched between the two sets of traces.
- **Prompt versions —** `e8bc154203bc` for both Advanced runs; `657aa0594389` after the temporary system-prompt edit in STEP 3.
- **Recorded evidence —** I kept 20 baseline traces in `baseline.jsonl`, 20 variant traces in `variant-topk3.jsonl`, and one STEP 3 trace in `step3-prompt-q11.jsonl`, all under `apps/demo-api/data/experiments/lec09/`. I also saved `step3-q11-before.txt` for the prompt comparison. Their SHA-256 checks passed after the Codespace restart. The code change is available in [commit `f8fddea`](https://github.com/Emma3TC-main/open-quri/commit/f8fddea); the JSONL traces, course index and API credentials were not committed.

## Questions and ratings

I tested the same 20 questions in the same order with both configurations. The **Rating (○ / △ / ×)** column follows the original template and refers to the baseline; the last column shows the result after changing the retrieval limit. I used ○ for a sufficiently correct, supported answer, △ for a useful answer with an important gap in coverage or evidence, and × for an answer that missed essential information or did not answer the question. These are qualitative ratings of the responses and traces, not scores produced by Quri itself.

| # | Question | Rating (○ / △ / ×) | Brief note | Variant rating (○ / △ / ×) |
|---|---|:---:|---|:---:|
| 1 | What is the difference between vector search and keyword search, and when should each be used according to the course materials? | △ | Explains exact-word versus semantic matching, but relies partly on general knowledge rather than a direct course comparison. | △ |
| 2 | According to the Lecture 08 exercise materials, what should I do if the `lec08` Git branch already exists? Should I delete and recreate it? Provide only commands supported by the materials. | ○ | Gives the documented command, `git switch lec08`, without deleting the branch. | ○ |
| 3 | How do the retrieval techniques covered in Lecture 05 and the quality gates introduced in Lecture 08 address different reliability problems in AI applications? Distinguish what each technique can and cannot verify. | △ | Distinguishes retrieving relevant evidence from testing output quality; the variant cites more course material. | ○ |
| 4 | According to Lecture 02, which parameters remain frozen during LoRA fine-tuning, and what does QLoRA add? | ○ | Identifies frozen base weights, trainable LoRA adapters, and the 4-bit quantization used by QLoRA. | ○ |
| 5 | According to Lecture 03, what roles do the system prompt and tool descriptions play in an AI agent? | △ | Explains the two roles correctly, but the trace shows rejected citation evidence. | △ |
| 6 | According to Lecture 04, how do deterministic checks and LLM-based judges differ in evaluation? | ○ | Explains rule-based checks and LLM judges, including the possibility of judge bias. | ○ |
| 7 | According to Lecture 05, compare full-context retrieval, vector search, Tree search, and Graph retrieval. | ○ | Compares all four approaches correctly; one evidence ID was rejected in each run. | ○ |
| 8 | What does the RAG_TOP_K parameter control in the Lecture 05 retrieval exercise? | ○ | Identifies the number of retrieved results and the resulting context/cost trade-off. | ○ |
| 9 | Why should different retrieval strategies use the same document scope when their performance is compared? | △ | Explains why the document scope must be held constant; the baseline did not ground this in course material. | ○ |
| 10 | What is the purpose of building a searchable document index for a RAG system? | △ | Explains the role of a searchable index, though each run had a rejected evidence ID. | △ |
| 11 | According to the Lecture 05 exercise, what are the benefits and limitations of Tree-based document navigation? | × | Baseline missed the relevant Tree details. The variant finds `browse_tree` and `node.content`, but some trade-offs remain inferred. | △ |
| 12 | In the Lecture 05 retrieval comparison, which strategy had the lowest measured latency and which had the lowest estimated generation cost? | × | Baseline could not find the measured figures. The variant correctly reports Graph (3.12 s) and vector search (USD 0.001328). | ○ |
| 13 | According to Lecture 07, what are the differences between object storage and relational databases for AI applications? | ○ | Correctly distinguishes file/object storage from structured application data. | ○ |
| 14 | Which AWS services does Lecture 07 associate with object storage, relational databases, and similarity search? | ○ | Correctly maps the three uses to S3, RDS, and OpenSearch Service. | ○ |
| 15 | Why can an LLM application return HTTP 200 even when its answer violates citation requirements? | △ | Explains why HTTP 200 does not guarantee a valid answer; each run has one rejected evidence ID. | △ |
| 16 | What does the citation provenance validation rule in Lecture 08 verify about cited pages and retrieved pages? | ○ | Correctly checks cited pages against the set of retrieved pages. | ○ |
| 17 | What should the Lecture 08 citation provenance check return if an answer cites page 99 but only page 52 was retrieved? | ○ | Returns `False`, since page 99 was not among the retrieved pages. | ○ |
| 18 | What is the role of MLflow traces when diagnosing a regression in an AI agent? | ○ | Explains how MLflow spans help investigate regressions; the variant also has a rejected evidence ID. | △ |
| 19 | According to Lecture 08, why is passing deterministic unit tests insufficient to prove that a live LLM application satisfies its quality requirements? | △ | Baseline mostly asks guiding questions. The variant directly explains the limits of tests that do not exercise the live model. | ○ |
| 20 | How can the retrieval techniques from Lecture 05 and evaluation practices from Lecture 08 be combined to detect unsupported citations in a RAG application? | × | Baseline misses the relevant course material. The variant asks more questions instead of giving a detection procedure. | × |

### Exercise coverage: STEP 1 and STEP 2

For **STEP 1**, I started the local app, asked Q01, and checked the terminal trace. The baseline run made three retrieval calls and recorded three accepted citations, **6.4 s**, **22,546 input tokens** and **792 output tokens**. I used its `[question]`, `[tool call]`, `[tool return]`, `[answer basis]`, `[citations]`, `[answer]` and `[versions]` entries to follow the answer from search to final response.

For **STEP 2**, I reviewed three different types of question from the baseline set:

| Focus | Question | Rating | What I found |
|---|---|:---:|---|
| Procedure / command | Q02 | ○ | The agent found the Lecture 08 instruction and answered `git switch lec08`. It made one search and kept one citation. |
| Retrieval and explanation | Q11 | × | The answer missed the Tree navigation procedure and had no accepted citations; the trace reported `search_error`. |
| Numerical evidence | Q12 | × | The answer could not find the Lecture 05 comparison table, so it failed to identify the fastest and cheapest strategies. |

These questions are part of the 20-case baseline, not three additional runs. I later reused Q11 for STEP 3 because its `k=3` answer included both retrieved facts and inferred benefits and limitations.

### Failure categories and counts

I assigned one **primary issue** to each non-○ answer, using the answer content and trace as evidence. Some answers had more than one problem; for example, a rejected citation did not necessarily make an otherwise correct comparison wrong. I kept those secondary observations in the question notes rather than counting a case twice.

| Primary issue | Baseline `top-k=5` | Variant `top-k=3` | Cases |
|---|---:|---:|---|
| Partial course grounding / reliance on general knowledge | 3 | 2 | Baseline: Q01, Q03, Q09; variant: Q01, Q11 |
| Rejected citation evidence that limited verifiable provenance | 3 | 4 | Baseline: Q05, Q10, Q15; variant: Q05, Q10, Q15, Q18 |
| Missing course evidence in retrieval or in the answer | 3 | 0 | Baseline: Q11, Q12, Q20 |
| Answer did not directly address the request | 1 | 1 | Baseline: Q19; variant: Q20 |
| **Non-○ cases** | **10** | **7** | |

The main issues were missed retrieval evidence, citations that the application did not accept, and answer-generation behavior. Q20 is a useful example of overlapping issues: the baseline could not establish the relevant material, while the variant still avoided giving the requested procedure. I classified each response by its main observed problem rather than treating all of these as the same failure.

As a separate trace check, the baseline and variant made **44 and 45 retrieval calls** respectively. Accepted citation blocks rose from **19 to 32**, while rejected evidence IDs changed from **4 to 5**. Answers with no accepted citations dropped from **6 to 1**. The model's recorded answer bases were, respectively: `grounded` **15/18**, `mixed` **1/1**, `general_knowledge` **3/1**, and `search_error` **1/0**. Those fields tell me what evidence the application recorded; they do not independently establish the correctness of the answer.

The resulting ratings were **10 ○ / 7 △ / 3 ×** for the baseline and **13 ○ / 6 △ / 1 ×** for the variant.

## Change and comparison

### Advanced: one retrieval change

- **One change I made —** I changed `SqliteKeywordRetriever(_index_conn)` to `SqliteKeywordRetriever(_index_conn, top_k=3)` in `apps/demo-api/src/main.py`, reducing the maximum returned keyword-search blocks from five to three. The vector retriever still used five blocks. I kept the model, index and system prompt unchanged. This is the `open-quri` keyword-retrieval setting, not the separate `RAG_TOP_K` variable from the Lecture 05 exercise. The change is preserved on branch `lec09-keyword-topk3` in [commit `f8fddea`](https://github.com/Emma3TC-main/open-quri/commit/f8fddea).
- **Questions compared —** all 20 questions above, asked verbatim in new threads in each condition. I stored the 40 completed traces separately. One Gemini `503 UNAVAILABLE` request did not produce a completed trace and was retried; it was not counted as a wrong answer.
- **Before —** keyword `k=5`, prompt `e8bc154203bc`. Q11 missed the Tree-specific procedure and Q12 could not find the numerical comparison.
- **After —** keyword `k=3`, with the **same** prompt `e8bc154203bc`. Q11 retrieved the Tree procedure and Q12 found the requested values. The unchanged prompt hash is expected: the prompt was not the variable tested in Advanced.
- **Differences, including lack of change —** the variant used fewer tokens overall but took longer. Q02 stayed correct, Q01 stayed partial and Q20 remained incorrect. Some individual questions used more tokens even with fewer keyword blocks.

### Aggregate measurements: 20 questions per condition

| Metric | Baseline: keyword `k=5` | Variant: keyword `k=3` | Change |
|---|---:|---:|---:|
| Completed answers | 20 | 20 | — |
| Total response time | **80.8 s** | **107.5 s** | **+33.04%** |
| Mean response time | **4.04 s** | **5.375 s** | **+33.04%** |
| Input tokens | **564,690** | **437,083** | **−22.60%** |
| Output tokens | **8,552** | **9,510** | **+11.20%** |
| Total tokens | **573,242** | **446,593** | **−22.09%** |
| Retrieval-tool calls | 44 | 45 | +1 call |
| Ratings ○ / △ / × | 10 / 7 / 3 | 13 / 6 / 1 | Two fewer × answers |

The token reduction was clear in the total: **127,607 fewer input tokens** and **126,649 fewer tokens overall**. However, elapsed time increased by **26.7 s** across the 20 answers. The reduced keyword result set saved tokens overall, but it did not make the responses faster. I therefore report token usage and latency separately rather than describing the change as a general speed improvement.

### Per-question measurements

The table below includes the input-token and elapsed-time figures reported for every matched question. Output-token counts were available for the **two complete sets** and are included in the aggregate table; I have not filled in individual output-token figures that were not separately extracted for this report.

| Case | Input: `k=5` | Input: `k=3` | Input Δ | Time: `k=5` | Time: `k=3` |
|---|---:|---:|---:|---:|---:|
| Q01 | 22,546 | 20,983 | -6.93% | 6.4 s | 6.9 s |
| Q02 | 8,191 | 5,843 | -28.67% | 2.0 s | 2.1 s |
| Q03 | 68,673 | 29,629 | -56.85% | 5.4 s | 9.5 s |
| Q04 | 22,909 | 19,586 | -14.51% | 5.1 s | 6.8 s |
| Q05 | 37,424 | 12,392 | -66.89% | 5.2 s | 5.7 s |
| Q06 | 17,550 | 31,783 | +81.10% | 4.0 s | 7.7 s |
| Q07 | 36,790 | 13,002 | -64.66% | 5.9 s | 6.6 s |
| Q08 | 22,187 | 28,571 | +28.77% | 2.9 s | 4.0 s |
| Q09 | 8,386 | 12,584 | +50.06% | 2.6 s | 5.8 s |
| Q10 | 24,759 | 12,966 | -47.63% | 4.2 s | 6.4 s |
| Q11 | 16,789 | 26,990 | +60.76% | 3.0 s | 9.9 s |
| Q12 | 26,557 | 8,018 | -69.81% | 3.8 s | 3.7 s |
| Q13 | 41,549 | 49,191 | +18.39% | 4.2 s | 6.4 s |
| Q14 | 65,984 | 50,524 | -23.43% | 4.9 s | 3.2 s |
| Q15 | 8,460 | 7,168 | -15.27% | 3.4 s | 3.7 s |
| Q16 | 24,237 | 20,932 | -13.64% | 4.3 s | 3.7 s |
| Q17 | 23,751 | 33,164 | +39.63% | 2.4 s | 3.3 s |
| Q18 | 7,496 | 12,580 | +67.82% | 2.7 s | 4.8 s |
| Q19 | 24,795 | 5,774 | -76.71% | 3.4 s | 2.6 s |
| Q20 | 55,657 | 35,403 | -36.39% | 5.0 s | 4.7 s |

Thirteen questions used fewer input tokens and seven used more. The largest decreases included **Q19 (−76.71%)**, **Q12 (−69.81%)** and **Q05 (−66.89%)**. In contrast, **Q06 (+81.10%)**, **Q18 (+67.82%)** and **Q11 (+60.76%)** used more input tokens. Limiting results per keyword call did not reduce the number of retrieval calls overall (44 versus 45), and the model could still change its search queries and subsequent actions.

### Selected answers: before and after

- **Q11 — Tree navigation.** With `k=5`, the response missed the lecture-specific procedure and received ×. With `k=3`, it described how `browse_tree` follows the lecture/section/page hierarchy, uses first-sentence previews and loads the selected page through `node.content`. I rated it △ because some pros and cons were still inferred rather than clearly established by retrieved material. Input tokens rose **16,789 → 26,990** and time **3.0 → 9.9 s**.
- **Q12 — Measured cost and latency.** The original answer could not locate the comparison. The variant found the table and correctly identified **Graph: 3.12 s** as the lowest measured latency and **vector search: USD 0.001328** as the lowest estimated generation cost. This changed × to ○, with input tokens **26,557 → 8,018** and time **3.8 → 3.7 s**.
- **Q19 — Tests versus live quality.** The baseline largely responded with guiding questions, so I rated it △. The variant explained directly why deterministic or mocked tests cannot establish the quality of live LLM outputs; I rated it ○. Input tokens **24,795 → 5,774**, time **3.4 → 2.6 s**.
- **Q20 — Unsupported citations.** Neither answer supplied the requested method. The baseline suggested the relevant course evidence was unavailable; the variant continued asking the student questions instead of explaining a validation pipeline. Both received ×, despite the input reduction **55,657 → 35,403** (time **5.0 → 4.7 s**).
- **Q02 — Stable control case.** Both runs gave `git switch lec08`, which is the documented way to use an existing branch. Both received ○. This was a useful check that the change did not harm a simple, previously correct procedure answer.

### STEP 3: independent system-prompt exercise

After saving both Advanced datasets, I carried out the prompt exercise separately. I kept keyword `k=3` for the before-and-after prompt comparison, so this result is **not included** in the 20-versus-20 Advanced totals.

I added the required sentence inside `_ANSWER_RULES` in `packages/chat-core/src/quri_chat_core/infrastructure/pydantic_ai_engine.py`:

> Even when the materials support most of the answer, label any step, command, or recommendation that does not appear in the retrieved materials as a general-knowledge supplement.

I then asked **Q11 again, unchanged, in a new thread**.

- **Before — answer and `prompt=` —** with prompt `e8bc154203bc`, the answer described `browse_tree`, the page previews and `node.content`, and explicitly distinguished some inferred benefits/limitations from the documented procedure. The trace recorded **9.9 s**, **26,990 input tokens**, and `answer_basis=grounded`.
- **After — answer and `prompt=` —** with prompt `657aa0594389`, the answer still explained the same Tree procedure and its possible benefits and limitations. It did **not consistently mark the inferred points as general-knowledge supplements**. The trace recorded **6.6 s**, **19,509 input tokens**, **735 output tokens**, and `answer_basis=null`.
- **What changed —** the prompt hash confirms the edit was loaded, but I did not see a clear improvement in the labeling I was testing. The missing `answer_basis` record is a separate issue; `null` means that the declaration was absent, not that the response was necessarily based on general knowledge. One run is also insufficient to credit the faster response to the new sentence.

**STEP 4 — Cleanup.** I restored the temporary prompt edit using `git restore`. The three trace files passed their SHA-256 checks afterward, and the one-line keyword-retrieval change was committed separately as `f8fddea`. I preserved the experimental data locally; the available record does not independently confirm whether `pnpm dev` and the Codespace were finally stopped.

## Homework

- **Level —** Advanced. I completed the Basic evaluation with 20 rated questions and failure-category counts, then ran the one-change comparison required for Advanced.
- **Hypothesis —** reducing the keyword result limit from five to three would reduce the amount of context sent to the model, lowering input-token usage **without increasing × answers**. I kept the vector result limit, model, prompt and index fixed during that comparison.
- **Results —** input tokens fell **564,690 → 437,083 (−22.60%)** and total tokens fell **573,242 → 446,593 (−22.09%)**. Output tokens increased **8,552 → 9,510 (+11.20%)**. Total response time increased **80.8 → 107.5 s (+33.04%)**. The observed ratings changed from **10 ○ / 7 △ / 3 ×** to **13 ○ / 6 △ / 1 ×**. The variant met the token-saving objective without more × ratings in this test, but it did not improve response time.
- **Observations and questions —** Two results stood out: Q11 and Q12 improved despite receiving fewer keyword results per call, while total latency increased. This suggests that retrieval limits alone do not determine the full cost of an agent run. I also found that accepted citations and the `grounded` label must be interpreted alongside the actual response, especially when an answer does not address the question directly. Gemini returned a 503 error during testing; that unsuccessful attempt was excluded from the measurements. Provider load and variation between model runs may still have affected the completed responses. With only one successful run per question and condition, I consider these results exploratory. I did not measure monetary charges; tokens are used here as an indicator of potential generation cost.

For follow-up work, I would repeat the paired evaluation with the order of conditions varied, check whether hybrid retrieval improves evidence coverage, and add an automated test for answers that omit `answer_basis` or fail to answer a direct request. I would also compare the effect of a smaller vector retrieval limit, as a separate change rather than combining it with this experiment.

### Reproducibility notes

The baseline and variant datasets contain the same 20 question texts, in the same order, with matching model, system-prompt and index identifiers. The archived traces remain outside the submitted course repository and can be inspected separately if requested. The `prompt=` identifiers above are 12-character prefixes of the prompt's SHA-256; the values below are full file hashes:

| Trace file | SHA-256 |
|---|---|
| `baseline.jsonl` | `80002b2a35f985af4e74627fb1791428253da320773a4fd39743bb84ce164155` |
| `variant-topk3.jsonl` | `3b47c782f868f2a3e671de567c9c16815d7dece7fb23f0b9d27c3c67371f7afb` |
| `step3-prompt-q11.jsonl` | `d1bdb0e00e4213636fdee087e3f615fe0bef7acad6bb5d9a3fd51e544fec0094` |

The course index and API credentials were not included in the submission.
