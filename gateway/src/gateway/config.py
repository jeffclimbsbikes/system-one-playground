"""Paths, the engine registry (engines.toml), and the lab's .env."""

from __future__ import annotations

import json
import os
import re
import tomllib
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(os.environ.get("LAB_ROOT", Path(__file__).resolve().parents[3]))
RUN_DIR = Path(os.environ.get("LAB_RUN_DIR", ROOT / ".run"))
LOG_DIR = RUN_DIR / "logs"
DB_PATH = RUN_DIR / "lab.db"
DATASETS_DIR = ROOT / "datasets"
PRESETS_DIR = ROOT / "presets"
UI_DIST = ROOT / "ui" / "dist"
HOME_CACHE = Path.home() / ".cache"
HF_CACHE = Path(os.environ.get("HF_HUB_CACHE", Path.home() / ".cache" / "huggingface" / "hub"))
OLLAMA_MODELS = Path(os.environ.get("OLLAMA_MODELS") or Path.home() / ".ollama" / "models")


@dataclass(frozen=True)
class EngineSpec:
    id: str
    label: str
    project: Path
    loader: str
    model: str
    devices: tuple[str, ...]
    params: int
    architecture: str
    license: str
    source: str
    weights: tuple[str, ...]
    note: str
    remote: bool = False
    quickstart: bool = False
    secrets: tuple[str, ...] = field(default_factory=tuple)

    @property
    def python(self) -> Path:
        return self.project / ".venv" / "bin" / "python"

    @property
    def installed(self) -> bool:
        return self.python.exists()

    def memory_estimate(self, device: str) -> int:
        """Rough bytes the weights need resident: fp32 on CPU and for encoders, 16-bit on the GPU."""
        if self.remote or not self.params:
            return 150_000_000
        if any(isinstance(parse_weight(w), OllamaWeight) for w in self.weights):
            return int((weights_on_disk(self.weights) or self.params) * 1.15) + 400_000_000
        encoder = self.architecture.startswith("encoder")
        bytes_per_param = 4 if device == "cpu" or encoder else 2
        return int(self.params * bytes_per_param * 1.15) + 400_000_000


def load_registry(path: Path | None = None) -> dict[str, EngineSpec]:
    path = path or ROOT / "engines.toml"
    with path.open("rb") as f:
        raw = tomllib.load(f)
    specs: dict[str, EngineSpec] = {}
    for e in raw.get("engine", []):
        spec = EngineSpec(
            id=e["id"], label=e["label"], project=(path.parent / e["project"]).resolve(), loader=e["loader"],
            model=e["model"], devices=tuple(e["devices"]), params=int(e["params"]),
            architecture=e["architecture"], license=e["license"], source=e["source"],
            weights=tuple(e.get("weights", [])), note=e.get("note", ""), remote=bool(e.get("remote", False)),
            quickstart=bool(e.get("quickstart", False)),
            secrets=tuple(e.get("secrets", [])),
        )
        if spec.id in specs:
            raise ValueError(f"duplicate engine id {spec.id!r} in {path}")
        if not spec.devices:
            raise ValueError(f"engine {spec.id!r} lists no devices")
        specs[spec.id] = spec
    return specs


def load_dotenv(path: Path | None = None) -> dict[str, str]:
    """KEY=value lines from the lab's .env; the process environment wins."""
    path = path or ROOT / ".env"
    values: dict[str, str] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            values[key.strip().removeprefix("export ").strip()] = value.strip().strip("'\"")
    return {**values, **{k: v for k, v in os.environ.items() if k in values}}


WEIGHT_SUFFIXES = {".safetensors", ".pt", ".pth", ".bin", ".npz"}
SHARD = re.compile(r"-\d+-of-(\d+)\.")


@dataclass(frozen=True)
class HubWeight:
    """Hugging Face weights: "org/repo", "org/repo@revision", either with ":subfolder" (":." = top-level files only)."""

    repo: str
    revision: str | None
    subfolder: str

    @property
    def name(self) -> str:
        return self.repo + (f"@{self.revision[:7]}" if self.revision else "")

    @property
    def snapshots(self) -> list[Path]:
        root = HF_CACHE / f"models--{self.repo.replace('/', '--')}" / "snapshots"
        if self.revision:
            return [root / self.revision] if (root / self.revision).is_dir() else []
        return [p for p in root.iterdir() if p.is_dir()] if root.is_dir() else []

    def files(self) -> list[Path]:
        out = []
        for snap in self.snapshots:
            for f in snap.rglob("*"):
                rel = f.relative_to(snap).parts
                if self.subfolder == "." and len(rel) > 1 or self.subfolder not in ("", ".") and rel[0] != self.subfolder:
                    continue
                if f.is_file():
                    out.append(f)
        return out

    @property
    def present(self) -> bool:
        """Weights arrive last, so a snapshot without all its shards is still downloading."""
        weights = [f for f in self.files() if f.suffix in WEIGHT_SUFFIXES]
        shards = Counter((f.parent, m[1]) for f in weights if (m := SHARD.search(f.name)))
        return bool(weights) and all(found == int(total) for (_, total), found in shards.items())


@dataclass(frozen=True)
class OllamaWeight:
    """A model in Ollama's store: "ollama://name:tag"."""

    model: str

    @property
    def name(self) -> str:
        return f"ollama {self.model}"

    @property
    def manifest(self) -> Path:
        name, _, tag = self.model.partition(":")
        return OLLAMA_MODELS / "manifests" / "registry.ollama.ai" / "library" / name / (tag or "latest")

    def files(self) -> list[Path]:
        layers = json.loads(self.manifest.read_text())["layers"]
        return [OLLAMA_MODELS / "blobs" / layer["digest"].replace(":", "-") for layer in layers]

    @property
    def present(self) -> bool:
        return self.manifest.is_file()


def parse_weight(spec: str) -> HubWeight | OllamaWeight:
    if spec.startswith("ollama://"):
        return OllamaWeight(spec.removeprefix("ollama://"))
    path, _, subfolder = spec.partition(":")
    repo, _, revision = path.partition("@")
    return HubWeight(repo, revision or None, subfolder)


def missing_weights(specs: tuple[str, ...]) -> list[str]:
    """Names of the weights that haven't been downloaded, at the pinned revision where there is one."""
    return list(dict.fromkeys(w.name for w in map(parse_weight, specs) if not w.present))


def weights_on_disk(specs: tuple[str, ...]) -> int | None:
    """Bytes of the downloaded weights, counting a blob shared by several entries once; None if any are missing."""
    weights = [parse_weight(s) for s in specs]
    if not all(w.present for w in weights):
        return None
    return sum(f.stat().st_size for f in {f.resolve() for w in weights for f in w.files()} if f.is_file())
