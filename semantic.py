import hashlib
from functools import lru_cache

import numpy as np
import onnxruntime as ort
import requests
from tokenizers import Tokenizer

from source import CACHE

BASE = "https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/751bff37182d3f1213fa05d7196b954e230abad9/"


def fetch(name, digest):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / name.split("/")[-1]
    if not path.exists():
        r = requests.get(BASE + name, timeout=120)
        r.raise_for_status()
        if hashlib.sha256(r.content).hexdigest() != digest:
            raise ValueError("Unexpected model release")
        path.write_bytes(r.content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Bad model checksum")
    return str(path)


@lru_cache
def encoder():
    tok = Tokenizer.from_file(
        fetch(
            "tokenizer.json",
            "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0",
        )
    )
    tok.enable_padding()
    tok.enable_truncation(max_length=96)
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 2
    model = ort.InferenceSession(
        fetch(
            "onnx/model_quantized.onnx",
            "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1",
        ),
        opt,
        providers=["CPUExecutionProvider"],
    )
    return tok, model


def embed(texts):
    tok, model = encoder()
    blocks = []
    for start in range(0, len(texts), 32):
        docs = tok.encode_batch(texts[start : start + 32])
        x = {
            k: np.array([getattr(doc, v) for doc in docs], dtype=np.int64)
            for k, v in [
                ("input_ids", "ids"),
                ("attention_mask", "attention_mask"),
                ("token_type_ids", "type_ids"),
            ]
        }
        out = model.run(None, x)[0]
        mask = x["attention_mask"][:, :, None]
        pool = (out * mask).sum(1) / mask.sum(1)
        blocks.append(
            pool / np.maximum(np.linalg.norm(pool, axis=1, keepdims=True), 1e-8)
        )
    return np.vstack(blocks).astype("float32")
