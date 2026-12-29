from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="Verified analytical agents")


@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")


@app.get("/plotly.js")
def plotly():
    return Response(get_plotlyjs(), media_type="application/javascript")


@app.get("/report")
def report():
    path = ROOT / "report.json"
    if not path.exists():
        raise HTTPException(503, "Run python pipeline.py")
    return FileResponse(path)


import logging

from fastapi import Form, UploadFile

from agents import analyze, quality, understand
from source import DEMO, parse


@app.get("/example")
def example():
    return Response(DEMO, media_type="text/csv")


def dataset(file):
    try:
        return (
            parse(file.file.read(2_000_001), file.filename)
            if file
            else parse(DEMO, "example.csv")
        )
    except Exception as exc:
        raise HTTPException(
            422, "Check file type, size, values and header rules."
        ) from exc


@app.post("/schema")
def schema(file: UploadFile | None = None):
    state = {"df": dataset(file)}
    return {**understand(state), **quality(state)}


@app.post("/analyze")
def answer(
    question: str = Form(max_length=150),
    semantic: bool = Form(False),
    file: UploadFile | None = None,
):
    df = dataset(file)
    try:
        return analyze(df, question, semantic)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except Exception as exc:
        logging.warning("Analysis unavailable (%s)", type(exc).__name__)
        raise HTTPException(
            503, "Analysis unavailable. Check the model cache or try exact grammar."
        ) from exc
