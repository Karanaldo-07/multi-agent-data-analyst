"""A closed analytical language. No prompt, cell or header enters the SQL text."""

import difflib
import math
import re
import threading
from functools import lru_cache
from typing import Literal, TypedDict

import duckdb
import pandas as pd
import sqlglot
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field


class Plan(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    op: Literal["sum", "mean", "min", "max", "median", "count", "std"]
    metric: int | None = Field(default=None, ge=0, lt=30)
    group: int | None = Field(default=None, ge=0, lt=30)


class State(TypedDict, total=False):
    df: pd.DataFrame
    question: str
    semantic: bool
    schema: list
    quality: dict
    trace: list
    plan: Plan
    interpretation: str
    sql: str
    rows: list
    verified: bool
    chart: str
    insight: str
    report: str


OPS = {
    "sum": "SUM",
    "mean": "AVG",
    "min": "MIN",
    "max": "MAX",
    "median": "MEDIAN",
    "count": "COUNT",
    "std": "STDDEV_SAMP",
}
ALIASES = {
    "total": "sum",
    "sum": "sum",
    "average": "mean",
    "mean": "mean",
    "lowest": "min",
    "smallest": "min",
    "minimum": "min",
    "min": "min",
    "highest": "max",
    "largest": "max",
    "maximum": "max",
    "max": "max",
    "median": "median",
    "count": "count",
    "how many": "count",
    "standard deviation": "std",
}
EXAMPLES = {
    "sum": "add up all values combined total",
    "mean": "average arithmetic mean of values",
    "min": "smallest value minimum",
    "max": "largest value maximum",
    "median": "middle value median",
    "std": "how spread out standard deviation",
}


@lru_cache
def prototypes():
    from semantic import embed

    return embed(list(EXAMPLES.values()))


def understand(s):
    return {
        "schema": [
            {
                "name": k,
                "type": "number" if pd.api.types.is_numeric_dtype(x) else "text",
                "missing": int(x.isna().sum()),
            }
            for k, x in s["df"].items()
        ]
    }


def quality(s):
    df = s["df"]
    return {
        "quality": dict(
            rows=len(df),
            duplicates=int(df.duplicated().sum()),
            missing=int(df.isna().sum().sum()),
        )
    }


def plan(s):
    text = " ".join(s["question"].lower().strip().rstrip("?").split())
    if (
        len(text) > 150
        or not re.fullmatch(r"[a-z0-9 _]+", text)
        or re.search(
            r"\b(ignore|system|instructions?|select|from|drop|delete|attach|copy|pragma|execute|union|install|load|where|excluding|only|except|greater|less|over|under|filter|and|or|between|for|without|above|below)\b",
            text,
        )
    ):
        raise ValueError(
            "Use one aggregate and optional grouping. No filters or instructions."
        )
    text = re.sub(
        r"^(?:please |what is |show me |show |calculate |give me |find |the )+",
        "",
        text,
    )
    parts = re.split(r"\s+(?:by|per|grouped by)\s+", text)
    if len(parts) > 2:
        raise ValueError("One grouping only")
    labels = [x["name"].lower() for x in s["schema"]]
    fixes = []

    def resolve(key):
        if key in labels:
            return labels.index(key)
        swaps = (
            {key[:j] + key[j + 1] + key[j] + key[j + 2 :] for j in range(len(key) - 1)}
            if len(key) >= 5
            else set()
        )
        near = sorted(
            set(difflib.get_close_matches(key, labels, n=2, cutoff=0.90))
            | swaps.intersection(labels)
        )
        if len(near) != 1:
            raise ValueError("Unknown or ambiguous column: " + key)
        fixes.append(key + " → " + near[0])
        return labels.index(near[0])

    group = resolve(parts[1]) if len(parts) == 2 else None
    head = parts[0]
    prefix = next((k for k in ALIASES if head.startswith(k + " ")), None)
    mode = "Exact grammar"
    if prefix:
        op = ALIASES[prefix]
        key = re.sub("^(of |the )+", "", head[len(prefix) + 1 :])
    elif s.get("semantic"):
        from semantic import embed

        matches = [k for k in labels if head.endswith(" " + k)]
        if len(matches) != 1:
            raise ValueError("End the phrase with one numeric column")
        key = matches[0]
        phrase = head[: -len(key)].strip()
        if len(phrase.split()) > 5:
            raise ValueError("Use a short operation phrase")
        sims = prototypes() @ embed([phrase])[0]
        a, b = sims.argsort()[-2:]
        if sims[b] < 0.39 or sims[b] - sims[a] < 0.055:
            raise ValueError("Uncertain intent. Use an explicit aggregate.")
        op = list(EXAMPLES)[int(b)]
        mode = f"MiniLM suggested {op} (cosine {sims[b]:.2f}). Check intent."
    else:
        raise ValueError(
            "Try total, mean, median, min, max, count or standard deviation."
        )
    metric = (
        None if op == "count" and key in ["rows", "records", "orders"] else resolve(key)
    )
    if op != "count" and s["schema"][metric]["type"] != "number":
        raise ValueError("Metric must be numeric")
    if group is not None and s["df"].iloc[:, group].nunique() > 50:
        raise ValueError("Group by at most 50 values")
    return dict(
        plan=Plan(op=op, metric=metric, group=group),
        interpretation=" · ".join([mode] + fixes),
    )


def compile_query(p):
    if p.metric is None and p.op != "count":
        raise ValueError("Missing metric")
    agg = (
        OPS[p.op] + "(" + ("*" if p.metric is None else f"c{p.metric}") + ") AS answer"
    )
    if p.group is None:
        return "SELECT " + agg + " FROM input_data LIMIT 1"
    k = f"c{p.group}"
    return f"SELECT {k} AS segment, {agg} FROM input_data WHERE {k} IS NOT NULL GROUP BY {k} LIMIT 50"


def validate_sql(sql, p):
    if sql != compile_query(p):
        raise ValueError("Unexpected query")
    trees = sqlglot.parse(sql, read="duckdb")
    if (
        len(trees) != 1
        or not isinstance(trees[0], sqlglot.exp.Select)
        or [x.name for x in trees[0].find_all(sqlglot.exp.Table)] != ["input_data"]
    ):
        raise ValueError("Denied query")
    return True


def execute(s):
    p = s["plan"]
    validate_sql(s["sql"], p)
    frame = s["df"].copy(deep=False)
    frame.columns = [f"c{i}" for i in range(len(frame.columns))]
    with duckdb.connect(
        config={
            "enable_external_access": "false",
            "threads": "1",
            "memory_limit": "128MB",
        }
    ) as con:
        con.register("input_data", frame)
        timer = threading.Timer(3, con.interrupt)
        timer.start()
        try:
            values = con.execute(s["sql"]).fetchall()
        finally:
            timer.cancel()
            timer.join()
    rows = [
        dict(
            label=str(r[0]) if len(r) == 2 else "All",
            value=None if r[-1] is None else float(r[-1]),
        )
        for r in values
    ]
    if not rows or any(
        x["value"] is None or not math.isfinite(x["value"]) for x in rows
    ):
        raise ValueError("Not enough nonmissing values in every group")
    return {"rows": sorted(rows, key=lambda x: (-x["value"], x["label"]))}


def verify(s):
    p, df = s["plan"], s["df"]
    groups = (
        df.groupby(df.columns[p.group], dropna=True)
        if p.group is not None
        else [("All", df)]
    )
    expected = {}
    for k, g in groups:
        value = len(g) if p.metric is None else getattr(g.iloc[:, p.metric], p.op)()
        expected[str(k)] = float(value)
    if len(s["rows"]) != len(expected) or not all(
        math.isclose(expected[r["label"]], r["value"], abs_tol=1e-7, rel_tol=1e-8)
        for r in s["rows"]
    ):
        raise ValueError("Independent calculation disagrees. Result withheld.")
    return {"verified": True}


def insight(s):
    rows = s["rows"]
    p = s["plan"]
    name = s["schema"][p.metric]["name"] if p.metric is not None else "rows"
    context = f"{p.op.upper()} of {name}"
    if len(rows) == 1:
        return {"insight": f"{context} · {rows[0]['label']} = {rows[0]['value']:,.3f}"}
    return {
        "insight": f"{context} is highest for {rows[0]['label']} ({rows[0]['value']:,.2f}). The spread across groups is {rows[0]['value'] - rows[-1]['value']:,.2f}."
    }


def report(s):
    return {
        "report": "\n".join(
            [
                s["question"],
                s["interpretation"],
                s["insight"],
                s["sql"],
                "Verified against pandas",
                str(s["quality"]),
                *[f"{x['label']} = {x['value']}" for x in s["rows"]],
            ]
        )
    }


def graph():
    g = StateGraph(State)
    previous = START

    def wrapped(name, fn):
        def node(s):
            return {**fn(s), "trace": s.get("trace", []) + [name]}

        return node

    for name, fn in [
        ("Schema", understand),
        ("Data quality", quality),
        ("Intent", plan),
        ("SQL builder", lambda s: dict(sql=compile_query(s["plan"]))),
        ("SQL guard", lambda s: dict() if validate_sql(s["sql"], s["plan"]) else {}),
        ("Statistics", execute),
        ("Pandas check", verify),
        ("Chart", lambda s: dict(chart="bar" if len(s["rows"]) > 1 else "number")),
        ("Insight", insight),
        ("Report", report),
    ]:
        g.add_node(name, wrapped(name, fn))
        g.add_edge(previous, name)
        previous = name
    g.add_edge(previous, END)
    return g.compile()


workflow = graph()


def analyze(df, question, semantic=False):
    from langsmith import tracing_context

    with tracing_context(enabled=False):
        s = workflow.invoke(dict(df=df, question=question, semantic=semantic))
    s.pop("df")
    s["plan"] = s["plan"].model_dump()
    return s
