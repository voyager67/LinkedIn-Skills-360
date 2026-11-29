from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .config import Settings
from .orchestrator import AutonomousOrchestrator
from .providers import ModelClient, ProviderError
from .registry import Registry


def _repo_root(explicit: str | None) -> Path:
    root = Path(explicit).expanduser().resolve() if explicit else Path.cwd().resolve()
    if not (root / "agents" / "orchestrator.md").is_file() or not (root / "skills").is_dir():
        raise ValueError("Run this command from the LinkedIn-Skills-360 repository root, or pass --repo PATH before the subcommand.")
    return root


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ls360", description="Autonomous BYO-model multi-agent runtime for LinkedIn Skills 360")
    parser.add_argument("--repo", help="Path to a LinkedIn-Skills-360 checkout (default: current directory)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Validate provider configuration and discover all specialist agents and skills")
    sub.add_parser("agents", help="List the 18 executable specialist role prompts")
    sub.add_parser("skills", help="Show the number of discoverable skills")
    run = sub.add_parser("run", help="Autonomously plan, delegate, review and synthesize a workflow")
    run.add_argument("--goal", required=True, help="The outcome you want to accomplish")
    run.add_argument("--focused-agents", action="store_true", help="Use only the planner-selected task-relevant domain specialists (lower model usage); full 18-agent execution is the default")
    run.add_argument("--all-agents", action="store_true", help=argparse.SUPPRESS)  # backward-compatible alias; all-agent execution is now the default
    run.add_argument("--workspace", help="Override the read-only user document workspace")
    run.add_argument("--output", help="Optional output Markdown path")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        repo_root = _repo_root(args.repo)
        registry = Registry(repo_root)
        settings = Settings.from_env(repo_root)
        if args.command == "agents":
            for slug, agent in registry.agents.items():
                print(f"{slug:38} {agent.mission}")
            return 0
        if args.command == "skills":
            print(f"Discovered {len(registry.skills)} skills.")
            return 0
        if args.command == "doctor":
            settings.validate()
            print(f"Repository: {repo_root}\nSpecialist agents: {len(registry.agents)}\nSkills: {len(registry.skills)}\nProvider: {settings.provider}\nModel: {settings.model}\nWeb search: {'configured' if settings.brave_api_key else 'not configured'}\nWorkspace: {settings.workspace}\nOutput directory: {settings.output_dir}")
            return 0
        if args.command == "run":
            settings.validate()
            if args.workspace:
                from dataclasses import replace
                settings = replace(settings, workspace=Path(args.workspace).expanduser().resolve())
            settings.output_dir.mkdir(parents=True, exist_ok=True)
            runtime = AutonomousOrchestrator(registry, ModelClient(settings), settings)
            result = runtime.run(args.goal, all_agents=(args.all_agents or not args.focused_agents))
            final = result["final"]
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            out_path = Path(args.output).expanduser().resolve() if args.output else settings.output_dir / f"ls360-{stamp}.md"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            report = "# LinkedIn Skills 360 — Autonomous Run\n\n" + final.strip() + "\n\n---\n\n" + f"Provider: \`{result['provider']}\`  \nModel: \`{result['model']}\`  \nSpecialists executed: \`{result['specialists_executed']}\`  \nModel calls: \`{result['model_calls']}/{result['model_call_budget']}\`  \nDuration: \`{result['duration_seconds']}s\`  \nWeb search configured: \`{result['web_search_enabled']}\`\n"
            out_path.write_text(report, encoding="utf-8")
            manifest_path = out_path.with_suffix(".run.json")
            manifest_path.write_text(json.dumps({k: v for k, v in result.items() if k != "final"}, indent=2, ensure_ascii=False), encoding="utf-8")
            print(final)
            print(f"\nSaved report: {out_path}\nSaved run manifest: {manifest_path}")
            return 0
    except (ValueError, ProviderError, OSError, RuntimeError) as exc:
        print(f"ls360: {exc}", file=sys.stderr)
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
