from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from .config import Settings
from .orchestrator import AutonomousOrchestrator
from .providers import ModelClient
from .registry import Registry


REPO_ROOT = Path(os.getenv("LS360_REPO_ROOT", str(Path(__file__).resolve().parents[3]))).expanduser().resolve()


def _registry() -> Registry:
    return Registry(REPO_ROOT)


def _mcp_server():
    try:
        from mcp.server.mcpserver import MCPServer
    except ImportError as exc:
        raise RuntimeError('MCP support is optional. Install with: python -m pip install -e "./runtime[mcp]"') from exc

    server = MCPServer(
        "LinkedIn Skills 360",
        instructions=(
            "Local-first BYO-model professional workflow platform. Discover specialist role prompts and skills, "
            "or invoke run_autonomous to execute a multi-agent workflow using the user's own configured model. "
            "Never perform LinkedIn account actions, scraping, messaging, posting, applications or automated hiring decisions."
        ),
    )

    @server.tool()
    def list_specialists() -> str:
        """List all 18 executable specialist agent roles and their missions."""
        registry = _registry()
        return json.dumps([{"slug": a.slug, "mission": a.mission} for a in registry.agents.values()], ensure_ascii=False, indent=2)

    @server.tool()
    def search_skills(query: str) -> str:
        """Search the 141 LinkedIn Skills 360 workflows by name or description."""
        registry = _registry()
        needle = query.lower().strip()
        if not needle:
            return "Provide a non-empty search query."
        matches = [
            {"slug": s.slug, "description": s.description}
            for s in registry.skills.values()
            if needle in s.slug.lower() or needle in s.description.lower()
        ]
        return json.dumps(matches[:30], ensure_ascii=False, indent=2)

    @server.tool()
    def read_specialist(agent_slug: str) -> str:
        """Read the full role specification for one specialist agent."""
        agent = _registry().agents.get(agent_slug)
        if not agent:
            return "Unknown specialist slug. Use list_specialists first."
        return agent.content

    @server.tool()
    def read_skill(skill_slug: str) -> str:
        """Read the complete SKILL.md workflow for one exact skill slug."""
        skill = _registry().skills.get(skill_slug)
        if not skill:
            return "Unknown skill slug. Use search_skills first."
        return skill.content

    @server.tool()
    def run_autonomous(goal: str, all_agents: bool = False) -> str:
        """Execute an autonomous specialist workflow with planning, parallel delegation, reviews and final synthesis. Uses the runtime model configured by the user in their own environment; all 18 specialists run only when all_agents=true."""
        if not goal.strip():
            return "A non-empty goal is required."
        try:
            registry = _registry()
            settings = Settings.from_env(REPO_ROOT)
            settings.validate()
            orchestrator = AutonomousOrchestrator(registry, ModelClient(settings), settings)
            result = orchestrator.run(goal, all_agents=all_agents)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            settings.output_dir.mkdir(parents=True, exist_ok=True)
            report_path = settings.output_dir / f"mcp-run-{stamp}.md"
            report_path.write_text(result["final"], encoding="utf-8")
            return (
                result["final"]
                + f"\n\n---\nSpecialists: {result['specialists_executed']} | Model calls: {result['model_calls']}/{result['model_call_budget']}"
                + f" | Provider: {result['provider']} / {result['model']} | Report: {report_path}"
            )
        except Exception as exc:
            return f"Autonomous run failed: {exc}"

    return server


def main() -> int:
    try:
        server = _mcp_server()
        server.run()
        return 0
    except RuntimeError as exc:
        import sys
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
