from __future__ import annotations

from pathlib import Path
from typing import Any

from .registry import Registry


class ToolError(RuntimeError):
    pass


class ToolBox:
    """Read-only tools for project references and a user-controlled workspace."""

    REPOSITORY_READ_ROOTS = {"docs", "templates", "examples"}
    REPOSITORY_READ_SUFFIXES = {".md", ".txt", ".csv", ".json", ".yaml", ".yml"}
    SECRET_PARTS = {".git", ".ssh", ".aws", ".config", "node_modules", "__pycache__"}
    SECRET_NAMES = {".env", "credentials.json", "secrets.json", "id_rsa", "id_ed25519"}

    def __init__(self, registry: Registry, workspace: Path):
        self.registry = registry
        self.repo_root = registry.repo_root.resolve()
        self.workspace = workspace.resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def schemas(self) -> list[dict[str, Any]]:
        return [
            {"name": "skills.search", "description": "Search the repository's skills by name or description.", "arguments": {"query": "string"}},
            {"name": "skills.read", "description": "Read one exact skill by slug.", "arguments": {"slug": "string"}},
            {"name": "repository.read", "description": "Read a shared reference file from docs/, templates/ or examples/ only.", "arguments": {"path": "relative project reference path"}},
            {"name": "workspace.list", "description": "List readable files in the configured user workspace. Hidden and secret-like paths are excluded.", "arguments": {"path": "optional relative directory"}},
            {"name": "workspace.read", "description": "Read a text file inside the configured user workspace only.", "arguments": {"path": "relative file path"}},
            {"name": "workspace.search", "description": "Search text in readable files inside the configured user workspace.", "arguments": {"query": "string", "limit": "optional integer, maximum 30"}},
        ]

    def _safe_path(self, relative: str) -> Path:
        candidate = (self.workspace / relative).resolve()
        try:
            candidate.relative_to(self.workspace)
        except ValueError as exc:
            raise ToolError("Path is outside the configured workspace.") from exc
        if any(part in self.SECRET_PARTS or part in self.SECRET_NAMES or part.startswith(".env") for part in candidate.relative_to(self.workspace).parts):
            raise ToolError("Access to hidden, credential or secret-like paths is blocked.")
        return candidate

    def _safe_repository_path(self, relative: str) -> Path:
        if not relative or Path(relative).is_absolute():
            raise ToolError("A relative repository reference path is required.")
        candidate = (self.repo_root / relative).resolve()
        try:
            rel = candidate.relative_to(self.repo_root)
        except ValueError as exc:
            raise ToolError("Path is outside the repository.") from exc
        parts = rel.parts
        if not parts or parts[0] not in self.REPOSITORY_READ_ROOTS:
            raise ToolError("Repository reads are limited to docs/, templates/ and examples/.")
        if any(part in self.SECRET_PARTS or part in self.SECRET_NAMES or part.startswith(".env") or part.startswith(".") for part in parts):
            raise ToolError("Access to hidden, credential or secret-like paths is blocked.")
        return candidate

    def call(self, name: str, arguments: dict[str, Any]) -> str:
        if name == "skills.search":
            query = str(arguments.get("query", "")).lower().strip()
            if not query:
                raise ToolError("query is required")
            hits = [f"{s.slug}: {s.description}" for s in self.registry.skills.values() if query in s.slug.lower() or query in s.description.lower()]
            return "\n".join(hits[:30]) or "No matching skills."
        if name == "skills.read":
            slug = str(arguments.get("slug", ""))
            skill = self.registry.skills.get(slug)
            if not skill:
                raise ToolError("Unknown skill slug. Search skills first.")
            return skill.content[:35000]
        if name == "repository.read":
            path = self._safe_repository_path(str(arguments.get("path", "")))
            if not path.is_file():
                raise ToolError("Repository reference file does not exist.")
            if path.suffix.lower() not in self.REPOSITORY_READ_SUFFIXES:
                raise ToolError("Only documentation/reference text files can be read from the repository.")
            if path.stat().st_size > 1_000_000:
                raise ToolError("Repository reference file exceeds the 1 MB read limit.")
            return path.read_text(encoding="utf-8", errors="replace")[:50000]
        if name == "workspace.list":
            rel = str(arguments.get("path", "."))
            base = self._safe_path(rel)
            if not base.is_dir():
                raise ToolError("Directory does not exist.")
            results = []
            for p in sorted(base.iterdir()):
                if p.name.startswith(".") or p.name in self.SECRET_NAMES or p.name in self.SECRET_PARTS:
                    continue
                results.append(("DIR  " if p.is_dir() else "FILE ") + str(p.relative_to(self.workspace)))
            return "\n".join(results[:200]) or "No readable files found."
        if name == "workspace.read":
            path = self._safe_path(str(arguments.get("path", "")))
            if not path.is_file():
                raise ToolError("File does not exist.")
            if path.stat().st_size > 1_000_000:
                raise ToolError("File exceeds the 1 MB read limit.")
            if path.suffix.lower() not in {".txt", ".md", ".csv", ".json", ".yaml", ".yml", ".html"}:
                raise ToolError("Only text files (.txt, .md, .csv, .json, .yaml, .yml, .html) can be read.")
            return path.read_text(encoding="utf-8", errors="replace")[:50000]
        if name == "workspace.search":
            query = str(arguments.get("query", "")).lower().strip()
            if not query:
                raise ToolError("query is required")
            limit = max(1, min(30, int(arguments.get("limit", 10))))
            matches = []
            inspected = 0
            for path in self.workspace.rglob("*"):
                if not path.is_file() or path.suffix.lower() not in {".txt", ".md", ".csv", ".json", ".yaml", ".yml"}:
                    continue
                inspected += 1
                if inspected > 1000:
                    break
                try:
                    self._safe_path(str(path.relative_to(self.workspace)))
                    if path.stat().st_size > 1_000_000:
                        continue
                    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
                except (ToolError, OSError):
                    continue
                for line_no, line in enumerate(lines, 1):
                    if query in line.lower():
                        matches.append(f"{path.relative_to(self.workspace)}:{line_no}: {line[:300]}")
                        if len(matches) >= limit:
                            return "\n".join(matches)
            return "\n".join(matches) or "No matches found."
        raise ToolError(f"Tool {name!r} is not available.")
