from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROVIDERS = {"openai", "openai-compatible", "anthropic", "gemini", "ollama"}


def _load_dotenv(path: Path) -> None:
    """Load simple KEY=VALUE entries without overriding the process environment."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("\"'")
        if key and key.replace("_", "").isalnum():
            os.environ.setdefault(key, value)


@dataclass(frozen=True)
class Settings:
    provider: str
    model: str
    api_key: str | None
    base_url: str | None
    timeout_seconds: int
    max_parallel_agents: int
    max_agent_steps: int
    max_agents_per_run: int
    max_model_calls: int
    brave_api_key: str | None
    workspace: Path
    output_dir: Path

    @classmethod
    def from_env(cls, repo_root: Path, env_file: Path | None = None) -> "Settings":
        _load_dotenv(env_file or Path.cwd() / ".env")
        provider = os.getenv("LS360_PROVIDER", "ollama").strip().lower()
        if provider not in PROVIDERS:
            raise ValueError(f"Unsupported LS360_PROVIDER {provider!r}. Choose: {', '.join(sorted(PROVIDERS))}.")
        defaults = {
            "openai": "https://api.openai.com/v1",
            "openai-compatible": "http://127.0.0.1:1234/v1",
            "anthropic": "https://api.anthropic.com",
            "gemini": "https://generativelanguage.googleapis.com/v1beta",
            "ollama": "http://127.0.0.1:11434",
        }
        return cls(
            provider=provider,
            model=os.getenv("LS360_MODEL", "llama3.1:8b" if provider == "ollama" else "").strip(),
            api_key=os.getenv("LS360_API_KEY") or (os.getenv("OLLAMA_API_KEY") if provider == "ollama" else None),
            base_url=os.getenv("LS360_BASE_URL", defaults[provider]).rstrip("/"),
            timeout_seconds=int(os.getenv("LS360_TIMEOUT_SECONDS", "90")),
            max_parallel_agents=max(1, min(8, int(os.getenv("LS360_MAX_PARALLEL_AGENTS", "4")))),
            max_agent_steps=max(1, min(12, int(os.getenv("LS360_MAX_AGENT_STEPS", "6")))),
            max_agents_per_run=max(1, min(18, int(os.getenv("LS360_MAX_AGENTS", "6")))),
            max_model_calls=max(5, min(500, int(os.getenv("LS360_MAX_MODEL_CALLS", "160")))),
            brave_api_key=os.getenv("LS360_BRAVE_API_KEY"),
            workspace=Path(os.getenv("LS360_WORKSPACE", str(repo_root / ".ls360-workspace"))).expanduser().resolve(),
            output_dir=Path(os.getenv("LS360_OUTPUT_DIR", str(repo_root / ".ls360-output"))).expanduser().resolve(),
        )

    def validate(self) -> None:
        if not self.model:
            raise ValueError("Set LS360_MODEL to a model identifier supported by your selected provider.")
        if self.provider in {"openai", "anthropic", "gemini"} and not self.api_key:
            raise ValueError(f"Set LS360_API_KEY for the {self.provider} API. Provider subscription plans and API billing are separate products.")
        if self.timeout_seconds < 1:
            raise ValueError("LS360_TIMEOUT_SECONDS must be positive.")
