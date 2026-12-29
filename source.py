"""Bound local uploads. Treat every header and cell as data."""

import csv
import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook

CACHE = Path(__file__).resolve().parent / ".cache"
DEMO = b"""Region,Product,Sales,Units
West,Paper,120,4
East,Paper,180,6
West,Desk,360,2
South,Desk,240,2
East,Chair,420,3
South,Paper,90,3
West,Chair,140,1
East,Desk,300,2
South,Chair,210,2
East,Paper,60,2
"""


def parse(raw, filename):
    if not raw or len(raw) > 2_000_000:
        raise ValueError("Choose a file up to 2 MB")
    if filename.lower().endswith(".xlsx"):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if (
                len(z.infolist()) > 100
                or sum(f.file_size for f in z.infolist()) > 10_000_000
            ):
                raise ValueError("Workbook too large")
            if any("externalLinks" in n or n.endswith(".bin") for n in z.namelist()):
                raise ValueError("External links and macros unsupported")
        wb = load_workbook(
            io.BytesIO(raw), read_only=True, keep_links=False, data_only=False
        )
        try:
            ws = wb.worksheets[0]
            if (ws.max_row or 0) > 10001 or (ws.max_column or 0) > 30:
                raise ValueError("Limit is 10000 rows by 30 columns")
            rows = []
            for r in ws.iter_rows():
                if (
                    len(rows) > 10000
                    or len(r) > 30
                    or any(c.data_type == "f" for c in r)
                ):
                    raise ValueError("Use a small values-only sheet")
                rows.append(["" if c.value is None else str(c.value) for c in r])
        finally:
            wb.close()
    elif filename.lower().endswith(".csv"):
        rows = []
        for r in csv.reader(io.StringIO(raw.decode("utf-8-sig")), strict=True):
            if len(rows) > 10000 or len(r) > 30:
                raise ValueError("Limit is 10000 rows by 30 columns")
            if r:
                rows.append(r)
    else:
        raise ValueError("Use UTF-8 CSV or XLSX")
    if len(rows) < 2:
        raise ValueError("Include headers and data")
    labels = [c.strip() for c in rows[0]]
    if len({x.lower() for x in labels}) != len(labels) or any(
        not re.fullmatch("[A-Za-z][A-Za-z0-9 _]{0,39}", x) for x in labels
    ):
        raise ValueError("Use distinct short alphanumeric headers")
    if any(len(r) != len(labels) or any(len(x) > 512 for x in r) for r in rows):
        raise ValueError("Check column lengths or row widths")
    df = pd.DataFrame(rows[1:], columns=labels)
    for k in df:
        col = df[k].str.strip().replace("", pd.NA)
        nums = pd.to_numeric(col, errors="coerce")
        if col.notna().any() and nums.notna().sum() == col.notna().sum():
            if (
                not np.isfinite(nums.dropna().astype(float)).all()
                or nums.dropna().abs().max() > 1e10
            ):
                raise ValueError("Numeric input outside supported bounds")
            df[k] = nums.astype(float)
        else:
            df[k] = col.astype("string")
    return df
