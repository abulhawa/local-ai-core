"""Single-thread, offline multilingual E5 for short passages."""
from pathlib import Path
import numpy as np
import onnxruntime as rt
from tokenizers import Tokenizer


class Encoder:
    def __init__(self, root=Path(__file__).parent / "models/e5"):
        opts = rt.SessionOptions()
        opts.intra_op_num_threads = opts.inter_op_num_threads = 1
        self.session = rt.InferenceSession(str(root / "model_qint8_avx512_vnni.onnx"),
                                           opts, providers=["CPUExecutionProvider"])
        self.tokenizer = Tokenizer.from_file(str(root / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=512)

    def encode(self, text, *, query=False):
        tokens = self.tokenizer.encode(("query: " if query else "passage: ") + text)
        ids = np.asarray([tokens.ids], dtype=np.int64)
        output = self.session.run(None, {"input_ids": ids, "attention_mask": np.ones_like(ids),
                                         "token_type_ids": np.zeros_like(ids)})[0]
        vector = output[0].mean(axis=0)
        return vector / max(np.linalg.norm(vector), 1e-12)


class SemanticIndex:
    """One bounded in-memory cache per trusted client. Revalidate on every search."""
    def __init__(self, encoder):
        self.encoder = encoder
        self.db = None
        self.cache = {}

    def refresh(self, db, allowed):
        docs = db.documents(allowed)
        if len(docs) > 256 or any(len(text) > 4096 for _, text in docs):
            raise ValueError("use a smaller collection of short excerpts")
        old = self.cache if db is self.db else {}
        cache = {}
        for row in docs:
            cache[row] = old[row] if row in old else self.encoder.encode(row[1])
        self.db, self.cache = db, cache

    def search(self, query, allowed):
        if not query.strip() or not allowed or self.db is None:
            return []
        self.refresh(self.db, allowed)
        if not self.cache:
            return []
        vector = self.encoder.encode(query, query=True)
        ranked = sorted(self.cache, key=lambda row: float(self.cache[row] @ vector), reverse=True)
        current = set(self.db.documents(allowed))
        return [row for row in ranked if row in current][:5]
