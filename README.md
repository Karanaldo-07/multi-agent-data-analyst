# Spreadsheet Analysis with Verified SQL Agents

Ask a constrained question about a spreadsheet and inspect the calculation, group totals and verification evidence before quoting an answer.

**Matched 14 of 14 development questions, including ten grammar cases and four MiniLM paraphrases. The first run missed a transposed column name. The corrected plan reports its substitution.**

![Running dashboard](dashboard.png)

## What the analysis supports

In the fixture, East contributed 960 of 2,120 sales units. Inspect interpretation and missing counts before acting. Two engines can agree on the answer to a misinterpreted question.

## Pipeline

```mermaid
flowchart LR
  N0["CSV or XLSX"] --> N1["Schema and quality"] --> N2["Intent and plan"] --> N3["SQL validator"] --> N4["DuckDB"] --> N5["pandas check"] --> N6["Report"]
```

LangGraph coordinates ten specialist steps. A grammar handles explicit aggregates. Optional CPU MiniLM matches short operation phrases to six prototypes and abstains below a similarity or margin threshold. This is a frozen encoder plus deterministic tools. There are no autonomous generative agents. The planner binds a metric and an optional grouping by position. SQLGlot validates a canonical SELECT. DuckDB executes it without external access. pandas recomputes each group before publishing a chart and text summary. A failed comparison withholds the answer.

**Stack** — Python, LangGraph, DuckDB, pandas, FastAPI, Plotly, Pydantic, SQLGlot, ONNX Runtime, MiniLM, openpyxl.

## Data and attribution

Original synthetic order benchmark and annotated questions · MIT · local uploads only

Original MIT-licensed benchmark with ten invented order lines, four fields and no blanks. Fourteen annotated questions have hand-calculated answers. The optional semantic route uses the [Apache-2.0 MiniLM ONNX encoder](https://huggingface.co/Xenova/all-MiniLM-L6-v2) from a pinned revision. No customer data or hosted inference is needed. Source files stay local. Avoid private uploads on shared machines.

The MIT license applies to original code. Source data, model weights and applicable derivatives retain their own terms. Only use files generated in your own trusted environment.

## Run locally

From a clean checkout in Windows PowerShell, use Python 3.12 and run these commands in order.

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --port 8000
```

Install uv first or use `python -m venv .venv` with Python 3.12 instead of line one. On Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. Open [the dashboard](http://127.0.0.1:8000) and [interactive API docs](http://127.0.0.1:8000/docs). Stop with Ctrl+C. The report is included for quick viewing. Run the pipeline before testing all features. Rebuild from the repository root. Restart the server after rebuilding.

GitHub Actions runs `python pipeline.py` before pytest. The pipeline downloads the pinned pretrained MiniLM encoder and tokenizer, verifies their checksums and evaluates the benchmark. The job checks the generated files and fails if any test skips or if `test_semantic` is missing. To exercise the four semantic queries locally, run the pipeline first with network access. The files under `.cache/` stay on the runner.

Start with Total Sales by Region. Enable the optional encoder for combined units. The benchmark command downloads about 24 MB of weights. For network-free grammar mode, install packages, skip pipeline.py and leave MiniLM unchecked. Use a CSV or first worksheet of a values-only XLSX up to 2 MB, 10,000 rows and 30 columns. Use unique short alphanumeric headers. POST /schema accepts a file. POST /analyze accepts file, question and semantic as form fields. Without a file the sample is used. History holds ten answers in page memory.

## Validation and scope

Local pytest run — 7 passed with warnings treated as errors. Edge was used to exercise the local interface. Hosted checks run separately. Small in-design benchmark. The score cannot establish general question answering ability. One aggregate, at most one grouping and no row filters or joins. External LLM paths are absent. Generated explanations use templates. The three-second interrupt is a soft SQL limit, separate from parsing and inference. Intended for local use without hostile public traffic.

**Next experiment** — Collect independent questions with ambiguous names, measure abstention and require user confirmation when inferred intent differs from exact grammar.

## Repository map

- `source.py` prepares a reproducible input for the pipeline.
- `pipeline.py` builds [report.json](report.json). agents.py defines graph nodes and the query boundary.
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

[Learning path](LEARNING_GUIDE.md) · [Interview practice](INTERVIEW_GUIDE.md) · [Résumé notes](RESUME_GUIDE.md)

[Karan Sampat Bise](https://github.com/Karanaldo-07) · [MIT code license](LICENSE)

**Artificial Intelligence Project** · Personal portfolio work. AI tools supported development and documentation.
