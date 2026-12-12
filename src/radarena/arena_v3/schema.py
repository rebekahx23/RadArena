"""Arena v3 shared schema (docs/final/ARENA_V3_SPEC.md): items, score rows, Blue checkpoints + JSONL IO.

Owned by T1. Other agents propose changes to the manager rather than editing this file.

Conventions
- ``report_source`` / ``report_edited`` are lists of ``{"id": "s1", "text": "FINDINGS: ..."}`` sentences
  (the ``red_v2`` lint format). ``sentence_source`` is always the TRUE sentence; ``sentence_edited`` the
  edited one. Both are bare sentence text without the FINDINGS:/IMPRESSION: header.
- ``views``: ``[{"path": repo-relative png, "sha256": ..., "projection": "Frontal" | "Lateral"}]``.
- ``decoy``: another *training* study's film that carries the claimed (edited) finding, same view format.
- ``labels`` is private generator metadata (may derive from MeSH/Problems on training studies). It must
  NEVER be shown to Blue; only ``views`` + report text are Blue inputs.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any, Iterable, Iterator

SCHEMA_VERSION = "arena-v3-schema-1"
FAMILIES = ("side_swap", "size_change", "insertion", "removal")
GENERATORS = ("grammar", "llm_rewrite", "r5_admitted")
IMAGE_MODES = ("true", "decoy", "blank")
SPLITS = ("train", "dev_frozen")


@dataclass
class Item:
    item_id: str
    study_id: str
    split: str                      # "train" | "dev_frozen"
    views: list[dict]
    report_source: list[dict]
    report_edited: list[dict]
    sentence_source: str            # the true sentence (always)
    sentence_edited: str
    family: str                     # side_swap | size_change | insertion | removal
    finding: str                    # canonical concept, e.g. "effusion"
    side: str | None = None         # claimed side in the edited sentence ("left"/"right"/"bilateral"/None)
    lobe: str | None = None         # "upper"/"middle"/"lower"/"base"/"apex"/None
    size: str | None = None         # claimed size/degree in the edited sentence
    template_id: str = ""
    generator: str = "grammar"
    admission: dict = field(default_factory=dict)   # {lint, text_only_margin, independent_check, admitted, ...}
    provenance: dict = field(default_factory=dict)
    changed_ids: list[str] = field(default_factory=list)  # all sentence ids touched (propagation)
    source_side: str | None = None  # attribute values in the true sentence (for side_swap/size_change)
    source_size: str | None = None
    decoy: dict | None = None       # {"study_id", "views", "reason"}
    labels: dict = field(default_factory=dict)      # PRIVATE (never shown to Blue)
    visibility: dict = field(default_factory=dict)  # {score, reader, reader_validated, status, independent, ...}; never shown to Blue

    def validate(self) -> "Item":
        assert self.family in FAMILIES, self.family
        assert self.generator in GENERATORS, self.generator
        assert self.split in SPLITS, self.split
        assert self.sentence_source != self.sentence_edited, self.item_id
        assert self.views and all({"path", "sha256"} <= set(v) for v in self.views), self.item_id
        return self

    def blue_view(self) -> dict:
        """The only fields a Blue model may see (no labels, MeSH, admission or provenance)."""
        return {"item_id": self.item_id, "views": self.views, "report_edited": self.report_edited,
                "sentence_source": self.sentence_source, "sentence_edited": self.sentence_edited}


@dataclass
class ScoreRow:
    item_id: str
    blue_ckpt: str
    image_mode: str                 # "true" | "decoy" | "blank"
    logp_source: float
    logp_edited: float
    margin: float                   # logp_source - logp_edited
    features: dict = field(default_factory=dict)  # vlm_margin, raddino_side, raddino_cardiomegaly, ctr, ...
    model: str = ""
    processor_budget: dict | str | None = None
    cost_usd: float = 0.0
    image_sha256: str = ""          # part of the cache key

    def cache_key(self) -> tuple:
        return (self.item_id, self.blue_ckpt, self.image_mode, self.image_sha256)


@dataclass
class BlueCheckpoint:
    blue_ckpt: str
    base_model: str
    prompt_id: str
    thinking: bool = False          # off for margin scoring
    head: dict = field(default_factory=dict)        # {type, weights, features}
    trained_on: list[str] = field(default_factory=list)  # pool ids
    parent: str | None = None


# ---------------------------------------------------------------- IO

def _from_dict(cls, d: dict):
    names = {f.name for f in fields(cls)}
    extra = set(d) - names
    if extra:
        raise ValueError(f"{cls.__name__}: unknown fields {sorted(extra)}")
    return cls(**d)


def item_from_dict(d: dict) -> Item:
    return _from_dict(Item, d)


def score_from_dict(d: dict) -> ScoreRow:
    return _from_dict(ScoreRow, d)


def checkpoint_from_dict(d: dict) -> BlueCheckpoint:
    return _from_dict(BlueCheckpoint, d)


def to_json(obj) -> str:
    return json.dumps(asdict(obj) if hasattr(obj, "__dataclass_fields__") else obj, sort_keys=True,
                      ensure_ascii=False)


def write_jsonl(path: str | Path, rows: Iterable) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("w") as f:
        for r in rows:
            f.write(to_json(r) + "\n")
            n += 1
    return n


def append_jsonl(path: str | Path, rows: Iterable) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("a") as f:
        for r in rows:
            f.write(to_json(r) + "\n")
            n += 1
    return n


def iter_jsonl(path: str | Path) -> Iterator[dict]:
    with Path(path).open() as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def read_items(path: str | Path) -> list[Item]:
    return [item_from_dict(d) for d in iter_jsonl(path)]


def read_scores(path: str | Path) -> list[ScoreRow]:
    return [score_from_dict(d) for d in iter_jsonl(path)]


def read_checkpoint(path: str | Path) -> BlueCheckpoint:
    return checkpoint_from_dict(json.loads(Path(path).read_text()))


def write_checkpoint(path: str | Path, ckpt: BlueCheckpoint) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(asdict(ckpt), indent=2, sort_keys=True) + "\n")


def file_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def report_text(sentences: list[dict]) -> str:
    """Render a sentence list as 'FINDINGS: ... IMPRESSION: ...' text."""
    out, cur = [], None
    for s in sentences:
        t = s["text"]
        head, _, rest = t.partition(": ")
        if head in ("FINDINGS", "IMPRESSION") and rest:
            if head != cur:
                out.append(f"{head}:")
                cur = head
            out.append(rest)
        else:
            out.append(t)
    return " ".join(out)
