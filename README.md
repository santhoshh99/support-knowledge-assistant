# Support Knowledge Assistant (SWYNEX AI Internship, Task 02)

Integrates a retrieval step with a support knowledge base so every answer is constrained to evidence.
All data is **synthetic** (SWYNEX practice data). No credentials, API keys or real customer records are used.

## Workflow (original input -> output)

1. `data/practice-data.csv` (24 rows, 5 fields) is loaded as the knowledge base. Identical rows are de-duplicated, leaving **3 unique records**. `case_id` is kept as text.
2. A question is validated (empty / non-text / over 300 characters is rejected).
3. The question is matched to the knowledge base using TF-IDF cosine similarity (pure Python, no packages).
4. If the best similarity is below `MIN_SCORE` (0.35) the assistant **abstains**. Otherwise it returns the matched record's `reference_answer` and `expected_action` (`answer`, `route to support` or `abstain`), plus the evidence `case_id`.
5. `validate.py` runs all 24 cases in `data/mock-input.json` and 8 extra tests, and saves evidence in `outputs/`.

## Setup and run

Requires Python 3.9+ and nothing else.

```
python3 assistant.py "How do I reset access?"
python3 validate.py
```

## Files

| File | Purpose |
|---|---|
| `assistant.py` | The assistant (load KB, retrieve, constrain answer) |
| `validate.py` | Runs the validation cases |
| `data/` | Original inputs, unmodified copies (practice data, data dictionary, mock input, validation template) |
| `outputs/mock_results.csv` | Result for each of the 24 mock cases |
| `outputs/validation.csv` | Completed validation template (T01-T08: expected, observed, pass/fail, evidence) |
| `outputs/test_log.txt` | Console log of the run |

## Results

- Mock input: 24/24 cases matched the expected action and reference answer.
- Validation tests: 8/8 passed, including a normal case, an empty input, an over-length input (documented constraint), a reworded question, an out-of-scope question and a sensitive request.

## Assumptions and decisions

- The knowledge base is `practice-data.csv` only; no outside data was added.
- Answers come only from the stored `reference_answer`. The assistant never generates new facts.
- An optional LLM rewording step exists (`llm_rephrase`) but is **switched off** by default, so the validated results are fully deterministic and need no API key. If you enable it, its output must still be limited to the retrieved evidence.
- Missing values are not silently replaced: empty input gets an explicit "reject" response.
- The 300-character limit and 0.35 similarity threshold are my own choices, chosen to keep results clear on this small dataset.

## Limitations

- The practice data contains only 3 distinct records (password reset, billing question, unknown request), repeated 8 times. Passing 24/24 mostly shows the pipeline works, not that it generalizes.
- Retrieval is keyword-based. Questions that mean the same thing but share no words with the records (for example, "I can't log in") will abstain.
- The sensitive-request record abstains because the data says so. It is not a real security control.
- There is no conversation memory and no real model reasoning in the default mode.
