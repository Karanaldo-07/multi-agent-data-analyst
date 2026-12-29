# Learning guide · Spreadsheet Analysis with Verified SQL Agents

Start with Python functions, DataFrame indexing, HTTP and basic probability. Review SQLGlot, ONNX Runtime, MiniLM, openpyxl. Keep a copy of the baseline report before experimenting.

## 1. Understand the observation

Original MIT-licensed benchmark with ten invented order lines, four fields and no blanks. Fourteen annotated questions have hand-calculated answers. The optional semantic route uses the [Apache-2.0 MiniLM ONNX encoder](https://huggingface.co/Xenova/all-MiniLM-L6-v2) from a pinned revision. No customer data or hosted inference is needed. Source files stay local. Avoid private uploads on shared machines.

## 2. Trace the code in execution order

- `source.py` prepares a reproducible input for the pipeline.
- `pipeline.py` builds [report.json](report.json). agents.py defines graph nodes and the query boundary.
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

## 3. Work through the reasoning

LangGraph coordinates ten specialist steps. A grammar handles explicit aggregates. Optional CPU MiniLM matches short operation phrases to six prototypes and abstains below a similarity or margin threshold. This is a frozen encoder plus deterministic tools. There are no autonomous generative agents. The planner binds a metric and an optional grouping by position. SQLGlot validates a canonical SELECT. DuckDB executes it without external access. pandas recomputes each group before publishing a chart and text summary. A failed comparison withholds the answer.

**7. Where is the AI component?**

A pretrained encoder maps a short phrase to a normalized vector and compares it with operation examples.

**8. Is this a generative model?**

No. The model encodes text and never writes executable SQL. The report uses deterministic templates.

**9. What makes the graph useful?**

Each step receives typed state and appends a trace. Verification separates calculation from presentation.

**10. How do you prevent cells from issuing instructions?**

Cell values only enter the registered table. Only a short operator phrase is passed to the encoder.



## 4. Run your own copy

From a clean checkout in Windows PowerShell, use Python 3.12 and run these commands in order.

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --port 8000
```

Install uv first or use `python -m venv .venv` with Python 3.12 instead of line one. On Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. Open [the dashboard](http://127.0.0.1:8000) and [interactive API docs](http://127.0.0.1:8000/docs). Stop with Ctrl+C. The report is included for quick viewing. Run the pipeline before testing all features. Rebuild from the repository root. Restart the server after rebuilding.

Start with Total Sales by Region. Enable the optional encoder for combined units. The benchmark command downloads about 24 MB of weights. For network-free grammar mode, install packages, skip pipeline.py and leave MiniLM unchecked. Use a CSV or first worksheet of a values-only XLSX up to 2 MB, 10,000 rows and 30 columns. Use unique short alphanumeric headers. POST /schema accepts a file. POST /analyze accepts file, question and semantic as form fields. Without a file the sample is used. History holds ten answers in page memory.

## 5. Exercises

1. Change the expected sum in a test and observe how an incorrect answer is caught.
2. Compare count rows and count units on a CSV with blank values.
3. Add a new aggregate in both engines and require agreement before adding a UI example.
4. Collect independent questions with ambiguous names, measure abstention and require user confirmation when inferred intent differs from exact grammar.

## Self-check

- [ ] I can sketch CSV or XLSX → Schema and quality → Intent and plan → SQL validator → DuckDB → pandas check → Report from memory.
- [ ] I can explain the denominator behind this result — Matched 14 of 14 development questions, including ten grammar cases and four MiniLM paraphrases. The first run missed a transposed column name. The corrected plan reports its substitution.
- [ ] I can change one input, predict the direction of the change and test it.
- [ ] I can explain the main caveat in my own words — Small in-design benchmark. The score cannot establish general question answering ability. One aggregate, at most one grouping and no row filters or joins. External LLM paths are absent. Generated explanations use templates. The three-second interrupt is a soft SQL limit, separate from parsing and inference. Intended for local use without hostile public traffic.
