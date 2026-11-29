from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Agent:
    slug: str
    content: str
    mission: str


@dataclass(frozen=True)
class Skill:
    slug: str
    content: str
    description: str


class Registry:
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root.resolve()
        self.agents_dir = self.repo_root / "agents"
        self.skills_dir = self.repo_root / "skills"
        self.agents = self._load_agents()
        self.skills = self._load_skills()
        self.orchestrator = (self.agents_dir / "orchestrator.md").read_text(encoding="utf-8")

    def _load_agents(self) -> dict[str, Agent]:
        agents: dict[str, Agent] = {}
        for path in sorted(self.agents_dir.glob("*.md")):
            if path.stem == "orchestrator":
                continue
            content = path.read_text(encoding="utf-8")
            match = re.search(r"^## Mission\s*\n+(.+?)(?=\n## |\Z)", content, re.M | re.S)
            mission = " ".join(match.group(1).split()) if match else path.stem.replace("-", " ")
            agents[path.stem] = Agent(path.stem, content, mission[:500])
        if len(agents) != 18:
            raise ValueError(f"Expected 18 specialist prompts; discovered {len(agents)} in {self.agents_dir}.")
        return agents

    def _load_skills(self) -> dict[str, Skill]:
        skills: dict[str, Skill] = {}
        for path in sorted(self.skills_dir.glob("*/SKILL.md")):
            content = path.read_text(encoding="utf-8")
            frontmatter = content.split("---", 2)[1] if content.startswith("---") and content.count("---") >= 2 else ""
            match = re.search(r"^description:\s*>-\s*\n\s+(.+)$", frontmatter, re.M)
            description = match.group(1).strip() if match else path.parent.name
            skills[path.parent.name] = Skill(path.parent.name, content, description)
        if not skills:
            raise ValueError(f"No skills found in {self.skills_dir}.")
        return skills

    def skill_catalogue(self) -> str:
        return "\n".join(f"- {slug}: {skill.description}" for slug, skill in self.skills.items())

    def agent_catalogue(self) -> str:
        return "\n".join(f"- {slug}: {agent.mission}" for slug, agent in self.agents.items())
