"""Run finite, read-only client batches. Caller supplies a trusted source allowlist."""
import argparse
import json
import sys
from pathlib import Path

from evidence import Memory
from language import extract


def execute(memory, allowed, request, index=None):
    if not isinstance(request, dict) or set(request) != {"task", "text"}:
        return {"status": "blocked"}
    text = request["text"]
    if not isinstance(text, str) or not text.strip() or len(text) > 1024:
        return {"status": "blocked"}
    if request["task"] == "search":
        hits = memory.search(text, allowed)
        return {"status": "completed" if hits else "abstained",
                "evidence": [{"source": key, "text": value} for key, value in hits]}
    if request["task"] == "semantic_search":
        if index is None or index.db is not memory:
            return {"status": "blocked"}
        try:
            hits = index.search(text, allowed)
        except ValueError:
            return {"status": "blocked"}
        return {"status": "completed" if hits else "abstained",
                "candidates": [{"source": key, "text": value} for key, value in hits]}
    if request["task"] == "required_language":
        language = extract(text)
        if language:
            return {"status": "completed", "language": language, "method": "exact_rules"}
        # No model has cleared the independent evidence and injection gates.
        return {"status": "abstained", "reason": "no_validated_model"}
    return {"status": "blocked"}


def batch(memory, allowed, lines, index=None):
    for line in lines:
        try:
            yield execute(memory, allowed, json.loads(line), index)
        except (ValueError, RecursionError):
            yield {"status": "blocked"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("database", type=Path)
    parser.add_argument("--allow", action="append", default=[])
    parser.add_argument("--semantic", action="store_true")
    args = parser.parse_args()
    if not args.database.is_file():
        parser.error("Choose an existing client evidence database")
    db = Memory(args.database)
    try:
        index = None
        if args.semantic:
            import psutil
            if psutil.virtual_memory().available < 3500 * 2**20:
                parser.error("Insufficient memory for semantic search")
            from semantic import Encoder, SemanticIndex
            index = SemanticIndex(Encoder())
            index.refresh(db, set(args.allow))
        for response in batch(db, set(args.allow), sys.stdin, index):
            print(json.dumps(response), flush=True)
    finally:
        db.close()
