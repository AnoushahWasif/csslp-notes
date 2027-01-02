"""Search by meaning, with a small model that runs on this machine.

uv run python -m ask.meaning    downloads the model (133 MB) and prepares the notes, which takes a few minutes
"""

import hashlib
import os
import sys
import zipfile
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Protocol

import httpx
import numpy as np
import onnxruntime
from numpy.typing import NDArray
from tokenizers import Padding, Tokenizer, Truncation

ROOT = Path(__file__).parents[1]
REVISION = "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
SOURCE = f"https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/{REVISION}"
MODEL, VOCABULARY = "onnx/model.onnx", "tokenizer.json"
SHA256 = {
    MODEL: "828e1496d7fabb79cfa4dcd84fa38625c0d3d21da474a00f08db0f559940cf35",
    VOCABULARY: "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66",
}
# The model was trained with this in front of questions, and nothing in front of the text being searched.
QUESTION_PREFIX = "Represent this sentence for searching relevant passages: "
MAX_TOKENS = 512
SIZE = 384
BATCH = 2  # 16 ran out of memory on a laptop with other programs open
SAVE_EVERY = 200

Vectors = NDArray[np.float32]


class MeaningError(Exception):
    """The model is missing, changed or failed. Word search still works."""


class Encoder(Protocol):
    def encode(self, texts: Sequence[str]) -> Vectors: ...


def model_folder() -> Path:
    return Path(os.environ.get("MODEL_DIR") or ROOT / "models")


def verified(folder: Path, name: str) -> bytes:
    try:
        data = (folder / name).read_bytes()
    except OSError:
        raise MeaningError("the model isn't downloaded") from None
    if hashlib.sha256(data).hexdigest() != SHA256[name]:
        raise MeaningError(f"{folder / name} isn't the expected file, delete it")
    return data


def download(folder: Path) -> None:
    for name, expected in SHA256.items():
        file = folder / name
        if file.exists():
            verified(folder, name)
            continue
        file.parent.mkdir(parents=True, exist_ok=True)
        part = file.with_suffix(".part")
        digest = hashlib.sha256()
        try:
            with (
                httpx.stream(
                    "GET", f"{SOURCE}/{name}", follow_redirects=True, timeout=30
                ) as reply,
                part.open("wb") as out,
            ):
                reply.raise_for_status()
                for chunk in reply.iter_bytes():
                    digest.update(chunk)
                    out.write(chunk)
        except httpx.HTTPError as error:
            part.unlink(missing_ok=True)
            raise MeaningError(f"could not download {name}: {error}") from error
        if digest.hexdigest() != expected:
            part.unlink()
            raise MeaningError(f"the downloaded {name} isn't the expected file")
        part.replace(file)


class Model:
    def __init__(self, folder: Path) -> None:
        tokenizer = Tokenizer.from_str(verified(folder, VOCABULARY).decode())
        tokenizer.truncation = Truncation(MAX_TOKENS)
        tokenizer.padding = Padding()
        self.tokenizer = tokenizer.compile()
        options = onnxruntime.SessionOptions()
        # Otherwise it holds on to the memory of the biggest batch it has seen.
        options.enable_cpu_mem_arena = False
        self.session = onnxruntime.InferenceSession(
            verified(folder, MODEL), options, providers=["CPUExecutionProvider"]
        )

    def encode(self, texts: Sequence[str]) -> Vectors:
        encoded = self.tokenizer.encode_batch(list(texts))
        ids = np.array([e.ids for e in encoded], dtype=np.int64)
        mask = np.array([e.attention_mask for e in encoded], dtype=np.int64)
        inputs = {
            "input_ids": ids,
            "attention_mask": mask,
            "token_type_ids": np.zeros_like(ids),
        }
        try:
            output = self.session.run(None, inputs)[0]
        except Exception as error:  # onnxruntime has no public error type
            raise MeaningError(
                "the model failed, maybe from too little free memory"
            ) from error
        # The first token stands for the whole text in this model.
        first = np.asarray(output, dtype=np.float32)[:, 0]
        return (first / np.linalg.norm(first, axis=1, keepdims=True)).astype(np.float32)


class Meaning:
    """Vectors for the notes, kept on disk so that only new or changed notes are worked out again."""

    def __init__(self, model: Encoder, saved: Path) -> None:
        self.model = model
        self.saved = saved

    def question(self, text: str) -> list[float]:
        vector: list[float] = self.model.encode([QUESTION_PREFIX + text])[0].tolist()
        return vector

    def notes(self, texts: Sequence[str], progress: Callable[[str], None]) -> Vectors:
        known = self.read()
        keys = [
            hashlib.sha256(f"{REVISION}\n{text}".encode()).hexdigest() for text in texts
        ]
        missing = {
            key: text for key, text in zip(keys, texts, strict=True) if key not in known
        }
        # Texts of a similar length go together, so little of a batch is padding.
        todo = sorted(missing, key=lambda key: len(missing[key]))
        for start in range(0, len(todo), BATCH):
            if start % SAVE_EVERY == 0:
                progress(f"preparing notes: {start} of {len(todo)}")
                if start:
                    self.write(known)
            batch = todo[start : start + BATCH]
            vectors = self.model.encode([missing[key] for key in batch])
            known.update(zip(batch, vectors, strict=True))
        if todo:
            self.write(known)
        return np.array([known[key] for key in keys], dtype=np.float32).reshape(
            -1, SIZE
        )

    def read(self) -> dict[str, Vectors]:
        try:
            # Without allow_pickle, opening a tampered file can't run code.
            with np.load(self.saved, allow_pickle=False) as file:
                keys, vectors = file["keys"], file["vectors"]
        except (OSError, ValueError, KeyError, EOFError, zipfile.BadZipFile):
            return {}
        if vectors.shape != (len(keys), SIZE) or not np.isfinite(vectors).all():
            return {}
        return dict(zip(keys.tolist(), vectors, strict=True))

    def write(self, known: dict[str, Vectors]) -> None:
        self.saved.parent.mkdir(parents=True, exist_ok=True)
        part = self.saved.with_suffix(".part")
        with part.open("wb") as out:
            np.savez(
                out, keys=np.array(list(known)), vectors=np.array(list(known.values()))
            )
        part.replace(self.saved)


def load_meaning() -> Meaning:
    folder = model_folder()
    return Meaning(Model(folder), folder / "vectors.npz")


def report(message: str) -> None:
    print(f"ask: {message}", file=sys.stderr, flush=True)


def main() -> int:
    from ask.notes import NotesError, load
    from ask.search import Search

    try:
        download(model_folder())
        Search(load(ROOT), load_meaning(), report)
    except (MeaningError, NotesError) as error:
        report(str(error))
        return 2
    report("ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
