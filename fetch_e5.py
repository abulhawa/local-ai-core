"""Fetch the two pinned E5 files into the ignored model directory, verifying SHA-256."""
import hashlib
from pathlib import Path
import tempfile
import urllib.request

ROOT = Path(__file__).parent / "models/e5"
BASE = "https://huggingface.co/intfloat/multilingual-e5-small/resolve/614241f622f53c4eeff9890bdc4f31cfecc418b3/"
FILES = {
    "onnx/model_qint8_avx512_vnni.onnx": "dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88",
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
}


def valid(path, digest):
    if not path.is_file():
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == digest


if __name__ == "__main__":
    ROOT.mkdir(parents=True, exist_ok=True)
    for name, digest in FILES.items():
        dest = ROOT / Path(name).name
        if not valid(dest, digest):
            with tempfile.TemporaryDirectory(dir=ROOT) as folder:
                part = Path(folder) / "download"
                with urllib.request.urlopen(BASE + name, timeout=60) as response, part.open("wb") as f:
                    while block := response.read(1024 * 256):
                        f.write(block)
                        if f.tell() > 120_000_000:
                            raise ValueError("unexpected download size")
                if not valid(part, digest):
                    raise ValueError("unexpected hash")
                part.replace(dest)
        print(dest.name, "verified")
