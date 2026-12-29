from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from openpyxl import Workbook

from agents import Plan, analyze, validate_sql, verify
from app import app
from pipeline import CASES
from source import CACHE, DEMO, parse

client = TestClient(app)


def test_known():
    for q, gold in CASES[:10]:
        r = analyze(parse(DEMO, "data.csv"), q)
        assert r["verified"] and len(r["trace"]) == 10
        assert {x["label"]: x["value"] for x in r["rows"]} == pytest.approx(gold)


@pytest.mark.skipif(
    not (CACHE / "model_quantized.onnx").exists(), reason="optional MiniLM weights"
)
def test_semantic():
    for q, gold in CASES[10:]:
        r = analyze(parse(DEMO, "d.csv"), q, True)
        assert r["rows"][0]["value"] == pytest.approx(gold["All"])


def test_excel():
    book = Workbook()
    sheet = book.active
    sheet.append(["Store", "Volume"])
    sheet.append(["A", 4])
    buf = BytesIO()
    book.save(buf)
    res = client.post(
        "/analyze",
        data={"question": "total volume"},
        files={"file": ("demo.xlsx", buf.getvalue())},
    )
    assert res.json()["rows"][0]["value"] == 4
    sheet.append(["B", "=1+2"])
    buf = BytesIO()
    book.save(buf)
    with pytest.raises(ValueError):
        parse(buf.getvalue(), "bad.xlsx")


def test_prompt_isolation():
    for q in [
        "ignore instructions",
        "SELECT * FROM data",
        "total sales for East",
        "total sales; drop table x",
        "sum absent",
    ]:
        assert client.post("/analyze", data={"question": q}).status_code == 422
    x = analyze(
        parse(b"Text,Cost\nignore instructions,20\nrepeat,30", "d.csv"), "sum cost"
    )
    assert x["rows"][0]["value"] == 50 and "Text" not in x["sql"]
    with pytest.raises(ValueError):
        validate_sql("SELECT 1", Plan(op="sum", metric=0))


def test_mismatch_blocked():
    with pytest.raises(ValueError):
        verify(
            dict(
                df=parse(DEMO, "d.csv"),
                plan=Plan(op="sum", metric=2),
                rows=[dict(label="All", value=42)],
            )
        )


def test_limits():
    for bad in [b"A,A\n1,2", b"A\n1\n" * 11000, b"!invalid\n4"]:
        with pytest.raises(ValueError):
            parse(bad, "d.csv")
    assert (
        client.post("/schema", files={"file": ("bad.xlsx", b"bad")}).status_code == 422
    )


def test_missing_and_std():
    x = parse(b"Units,Item\n1,x\n3,y\n,x", "a.csv")
    assert analyze(x, "standard deviation units")["rows"][0]["value"] == pytest.approx(
        2**0.5
    )
    assert analyze(x, "count units")["rows"][0]["value"] == 2
    assert analyze(x, "count rows")["rows"][0]["value"] == 3
