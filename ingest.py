"""Opt-in local text import. The trusted caller supplies the path and source prefix."""
import argparse
from pathlib import Path
from evidence import Memory


def ingest(db, path, source, expires=None):
    if not source or not source.isascii() or not source.isalnum():
        raise ValueError("use an alphanumeric document ID")
    if path.suffix.lower() not in {".txt", ".md"} or not path.is_file():
        raise ValueError("choose a regular UTF-8 text or markdown file")
    with path.open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536 or b"\0" in raw:
        raise ValueError("expected at most 64 KiB of text")
    body = raw.decode("utf-8-sig").strip()
    if not body:
        raise ValueError("empty document")
    chunks = [body[i:i+768] for i in range(0, len(body), 768)]
    ids = [f"doc:{source}:{n}" for n in range(len(chunks))]
    with db.db:
        db.db.execute("DELETE FROM evidence WHERE source GLOB ?", (f"doc:{source}:*",))
        db.db.executemany("INSERT INTO evidence VALUES (?,?,?)",
                          [(key, chunk, expires) for key, chunk in zip(ids, chunks)])
    return ids


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("database", type=Path)
    parser.add_argument("source")
    parser.add_argument("path", type=Path)
    parser.add_argument("--expires", type=int)
    args = parser.parse_args()
    db = Memory(args.database)
    try:
        for key in ingest(db, args.path, args.source, args.expires):
            print(key)
    finally:
        db.close()
