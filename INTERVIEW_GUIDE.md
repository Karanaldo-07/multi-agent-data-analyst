# Multi-agent data analyst with independent result checks · interview practice

## 30 seconds

Ask a constrained question about a spreadsheet and inspect the calculation, group totals and verification evidence before quoting an answer. Matched 14 of 14 development questions, including ten grammar cases and four MiniLM paraphrases. The first run missed a transposed column name. The corrected plan reports its substitution. In the fixture, East contributed 960 of 2,120 sales units. Inspect interpretation and missing counts before acting. Two engines can agree on the answer to a misinterpreted question.

## Two-minute walkthrough

Answer constrained natural-language questions with audited read-only SQL and independent verification. Original MIT-licensed benchmark with ten invented order lines, four fields and no blanks. Fourteen annotated questions have hand-calculated answers. The optional semantic route uses the [Apache-2.0 MiniLM ONNX encoder](https://huggingface.co/Xenova/all-MiniLM-L6-v2) from a pinned revision. No customer data or hosted inference is needed. Source files stay local. Avoid private uploads on shared machines.

LangGraph coordinates ten specialist steps. A grammar handles explicit aggregates. Optional CPU MiniLM matches short operation phrases to six prototypes and abstains below a similarity or margin threshold. This is a frozen encoder plus deterministic tools. There are no autonomous generative agents. The planner binds a metric and an optional grouping by position. SQLGlot validates a canonical SELECT. DuckDB executes it without external access. pandas recomputes each group before publishing a chart and text summary. A failed comparison withholds the answer.

Matched 14 of 14 development questions, including ten grammar cases and four MiniLM paraphrases. The first run missed a transposed column name. The corrected plan reports its substitution. In the fixture, East contributed 960 of 2,120 sales units. Inspect interpretation and missing counts before acting. Two engines can agree on the answer to a misinterpreted question. Small in-design benchmark. The score cannot establish general question answering ability. One aggregate, at most one grouping and no row filters or joins. External LLM paths are absent. Generated explanations use templates. The three-second interrupt is a soft SQL limit, separate from parsing and inference. Intended for local use without hostile public traffic.

I would open the application and demonstrate the following workflow. Start with Total Sales by Region. Enable the optional encoder for combined units. The benchmark command downloads about 24 MB of weights. For network-free grammar mode, install packages, skip pipeline.py and leave MiniLM unchecked. Use a CSV or first worksheet of a values-only XLSX up to 2 MB, 10,000 rows and 30 columns. Use unique short alphanumeric headers. POST /schema accepts a file. POST /analyze accepts file, question and semantic as form fields. Without a file the sample is used. History holds ten answers in page memory.

## Trace the implementation

CSV or XLSX → Schema and quality → Intent and plan → SQL validator → DuckDB → pandas check → Report

- `source.py` prepares a reproducible input for the pipeline.
- `pipeline.py` builds [report.json](report.json). agents.py defines graph nodes and the query boundary.
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

## Questions to answer at the keyboard

**1. What decision does the application support?**

Answer constrained natural-language questions with audited read-only SQL and independent verification.

**2. Where does the evidence come from?**

Original MIT-licensed benchmark with ten invented order lines, four fields and no blanks. Fourteen annotated questions have hand-calculated answers. The optional semantic route uses the [Apache-2.0 MiniLM ONNX encoder](https://huggingface.co/Xenova/all-MiniLM-L6-v2) from a pinned revision. No customer data or hosted inference is needed. Source files stay local. Avoid private uploads on shared machines.

**3. How does a raw observation reach the screen?**

CSV or XLSX → Schema and quality → Intent and plan → SQL validator → DuckDB → pandas check → Report. The UI reads the generated report through /report.

**4. Why use a separate pipeline?**

A dashboard interaction should not trigger a new download or change the benchmark. The saved report gives everyone the same starting point.

**5. How can you detect an upstream change?**

Compare the input provenance, schema, row counts and release identifiers before re-running. Review changes to report.json before accepting them.

**6. Why use FastAPI and Plotly together?**

FastAPI provides a typed HTTP boundary and a local JavaScript bundle. Plotly lets the reader inspect points without rerunning Python.

**7. Where is the AI component?**

A pretrained encoder maps a short phrase to a normalized vector and compares it with operation examples.

**8. Is this a generative model?**

No. The model encodes text and never writes executable SQL. The report uses deterministic templates.

**9. What makes the graph useful?**

Each step receives typed state and appends a trace. Verification separates calculation from presentation.

**10. How do you prevent cells from issuing instructions?**

Cell values only enter the registered table. Only a short operator phrase is passed to the encoder.

**11. How are column names protected?**

The planner maps known headers to internal positions such as c2. Raw input never becomes a SQL fragment.

**12. What happens to an unknown header?**

The planner can correct a single high-similarity match or adjacent transposition. It rejects ambiguous matches.

**13. Can callers submit SQL?**

No. The SQL guard requires equality with the compiled plan and checks the statement and source table.

**14. How do you bound work?**

File and sheet limits, at most 50 groups, one DuckDB thread, a memory budget and a timer limit ordinary workloads.

**15. How are missing values handled?**

Numeric aggregates skip nulls. Count rows counts every row. Missing group keys are omitted and the profile reports missing cells.

**16. How does the verifier work?**

It recomputes the same plan in pandas and compares keyed values with absolute and relative tolerances.

**17. What causes abstention?**

A low cosine score or narrow gap between the best two semantic matches makes the operation uncertain.

**18. Why retain duplicate rows?**

Identical transactions can be valid. Flagging possible duplicates is safer than silently deleting them.

**19. What did the measured run show?**

Matched 14 of 14 development questions, including ten grammar cases and four MiniLM paraphrases. The first run missed a transposed column name. The corrected plan reports its substitution.

**20. What would you tell a stakeholder?**

In the fixture, East contributed 960 of 2,120 sales units. Inspect interpretation and missing counts before acting. Two engines can agree on the answer to a misinterpreted question.

**21. What restricts generalization?**

Small in-design benchmark. The score cannot establish general question answering ability. One aggregate, at most one grouping and no row filters or joins. External LLM paths are absent. Generated explanations use templates. The three-second interrupt is a soft SQL limit, separate from parsing and inference. Intended for local use without hostile public traffic.

**22. What alternative would you try?**

Collect independent questions with ambiguous names, measure abstention and require user confirmation when inferred intent differs from exact grammar.

**23. How do you verify a change?**

Run pytest, rebuild the report and compare both totals and denominators against the committed result. Change the expected sum in a test and observe how an incorrect answer is caught.

**24. How do you know the demo is using your new result?**

Restart the process, download /report and compare it with report.json. Compare count rows and count units on a CSV with blank values.

## Reproduce

From a clean checkout in Windows PowerShell, use Python 3.12 and run these commands in order.

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --port 8000
```

Install uv first or use `python -m venv .venv` with Python 3.12 instead of line one. On Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. Open [the dashboard](http://127.0.0.1:8000) and [interactive API docs](http://127.0.0.1:8000/docs). Stop with Ctrl+C. The report is included for quick viewing. Run the pipeline before testing all features. Rebuild from the repository root. Restart the server after rebuilding.
