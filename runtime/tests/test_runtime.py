from __future__ import annotations

import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from ls360.cli import build_parser
from ls360.config import Settings
from ls360.orchestrator import AgentTask, AutonomousOrchestrator, BudgetedClient, ModelCallBudgetExceeded
from ls360.providers import ModelClient
from ls360.registry import Registry
from ls360.search import BraveSearch
from ls360.tools import ToolBox, ToolError


def make_fixture_repo(root: Path) -> Path:
    (root / "agents").mkdir(parents=True)
    (root / "skills").mkdir(parents=True)
    (root / "agents" / "orchestrator.md").write_text("# Orchestrator", encoding="utf-8")
    (root / "docs").mkdir()
    (root / "docs" / "profile-rubric.md").write_text("# Profile rubric\\nUse transparent, evidence-based criteria.", encoding="utf-8")
    agent_slugs = [
        "candidate-experience-partner", "career-growth-coach", "career-transition-advisor",
        "content-strategist", "creator-community-manager", "hiring-process-designer",
        "interview-coach", "job-hunter", "linkedin-ads-strategist", "outreach-writer",
        "page-marketing-strategist", "privacy-and-fairness-reviewer", "profile-optimizer",
        "quality-reviewer", "recruiter-assistant", "recruiter-operations-partner",
        "research-analyst", "sales-development-strategist",
    ]
    for i, slug in enumerate(agent_slugs):
        (root / "agents" / f"{slug}.md").write_text(f"# {slug}\n\n## Mission\nHelp with task {i}.", encoding="utf-8")
    for i in range(141):
        slug = f"skill-{i:03d}"
        folder = root / "skills" / slug
        folder.mkdir()
        (folder / "SKILL.md").write_text(f"---\nname: {slug}\ndescription: >-\n  Workflow for task {i}.\n---\n\n# Skill", encoding="utf-8")
    return root


class FakeClient:
    def __init__(self, responses: list[str] | None = None):
        self.responses = list(responses or [])
        self.calls = []

    def generate(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        if self.responses:
            return self.responses.pop(0)
        return '{"action":"final","content":"ok"}'


class FakeResponse:
    def __init__(self, payload: dict):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit=-1):
        return self.payload[:limit]


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = make_fixture_repo(Path(self.temp.name) / "repo")
        self.registry = Registry(self.root)
        self.workspace = Path(self.temp.name) / "workspace"
        self.workspace.mkdir()
        (self.workspace / "resume.txt").write_text("Python, machine learning, projects", encoding="utf-8")
        self.settings = Settings("ollama", "test-model", None, "http://127.0.0.1:11434", 5, 2, 2, 6, 120, None, self.workspace, Path(self.temp.name) / "out")

    def tearDown(self):
        self.temp.cleanup()

    def test_cli_defaults_to_full_team_and_focused_mode_is_opt_in(self):
        full_run = build_parser().parse_args(["run", "--goal", "Plan my next career move"])
        self.assertFalse(full_run.focused_agents)
        focused_run = build_parser().parse_args([
            "run", "--focused-agents", "--goal", "Quick profile review"
        ])
        self.assertTrue(focused_run.focused_agents)
        legacy_full_run = build_parser().parse_args([
            "run", "--all-agents", "--goal", "Audit every specialist"
        ])
        self.assertTrue(legacy_full_run.all_agents)

    def test_registry_discovers_all_agents_and_skills(self):
        self.assertEqual(len(self.registry.agents), 18)
        self.assertEqual(len(self.registry.skills), 141)
        self.assertIn("orchestrator", self.registry.orchestrator.lower())

    def test_repository_read_loads_canonical_skill_reference(self):
        tools = ToolBox(self.registry, self.workspace)
        result = tools.call("repository.read", {"path": "docs/profile-rubric.md"})
        self.assertIn("transparent, evidence-based criteria", result)

    def test_repository_read_blocks_arbitrary_source_and_traversal(self):
        tools = ToolBox(self.registry, self.workspace)
        with self.assertRaises(ToolError):
            tools.call("repository.read", {"path": "README.md"})
        with self.assertRaises(ToolError):
            tools.call("repository.read", {"path": "../README.md"})
        with self.assertRaises(ToolError):
            tools.call("repository.read", {"path": "docs/../../README.md"})

    def test_repository_read_blocks_hidden_and_secret_paths(self):
        tools = ToolBox(self.registry, self.workspace)
        (self.root / "docs" / ".env").write_text("TOKEN=never", encoding="utf-8")
        with self.assertRaises(ToolError):
            tools.call("repository.read", {"path": "docs/.env"})

    def test_repository_read_blocks_symlink_escape(self):
        outside = Path(self.temp.name) / "outside.md"
        outside.write_text("private", encoding="utf-8")
        link = self.root / "docs" / "outside-link.md"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks are unavailable in this environment")
        tools = ToolBox(self.registry, self.workspace)
        with self.assertRaises(ToolError):
            tools.call("repository.read", {"path": "docs/outside-link.md"})

    def test_workspace_read_and_search(self):
        tools = ToolBox(self.registry, self.workspace)
        self.assertIn("machine learning", tools.call("workspace.read", {"path": "resume.txt"}))
        self.assertIn("resume.txt", tools.call("workspace.search", {"query": "python"}))

    def test_workspace_blocks_path_traversal_and_secrets(self):
        tools = ToolBox(self.registry, self.workspace)
        with self.assertRaises(ToolError):
            tools.call("workspace.read", {"path": "../outside.txt"})
        (self.workspace / ".env").write_text("TOKEN=never", encoding="utf-8")
        with self.assertRaises(ToolError):
            tools.call("workspace.read", {"path": ".env"})

    def test_workspace_blocks_symlink_escape(self):
        outside = Path(self.temp.name) / "outside.txt"
        outside.write_text("private", encoding="utf-8")
        link = self.workspace / "linked.txt"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks are unavailable in this environment")
        tools = ToolBox(self.registry, self.workspace)
        with self.assertRaises(ToolError):
            tools.call("workspace.read", {"path": "linked.txt"})

    def test_all_agents_expands_plan_to_every_role(self):
        first_agent = next(iter(self.registry.agents))
        plan = json.dumps({"summary": "all", "tasks": [{"id": "one", "agent": first_agent, "objective": "review roles", "skills": [], "depends_on": []}]})
        client = FakeClient([plan])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)
        _, tasks = runtime._plan("career objective", all_agents=True)
        self.assertEqual(len(tasks), 18)
        self.assertEqual(len({t.agent for t in tasks}), 18)

    def test_full_team_reviewers_are_ordered_after_all_domain_specialists(self):
        first_agent = next(
            slug for slug in self.registry.agents
            if slug not in {"quality-reviewer", "privacy-and-fairness-reviewer"}
        )
        plan = json.dumps({
            "summary": "complete team",
            "tasks": [{
                "id": "seed",
                "agent": first_agent,
                "objective": "Start full-team review",
                "skills": [],
                "depends_on": [],
            }],
        })
        runtime = AutonomousOrchestrator(self.registry, FakeClient([plan]), self.settings)
        summary, tasks = runtime._plan("Run every specialist", all_agents=True)
        task_by_agent = {task.agent: task for task in tasks}
        domain_ids = {
            task.task_id for task in tasks
            if task.agent not in {"quality-reviewer", "privacy-and-fairness-reviewer"}
        }
        privacy = task_by_agent["privacy-and-fairness-reviewer"]
        quality = task_by_agent["quality-reviewer"]
        self.assertEqual(len(tasks), 18)
        self.assertEqual(len(domain_ids), 16)
        self.assertCountEqual(privacy.depends_on, domain_ids)
        self.assertCountEqual(quality.depends_on, domain_ids | {privacy.task_id})

    def test_full_team_run_executes_18_agents_and_reuses_sequential_reviewers(self):
        first_agent = next(
            slug for slug in self.registry.agents
            if slug not in {"quality-reviewer", "privacy-and-fairness-reviewer"}
        )
        plan = json.dumps({
            "summary": "complete team",
            "tasks": [{
                "id": "seed",
                "agent": first_agent,
                "objective": "Start full-team review",
                "skills": [],
                "depends_on": [],
            }],
        })
        client = FakeClient([plan])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)
        started = []
        domain_results = set()
        privacy_seen = []
        quality_seen = []

        def fake_agent(task, goal, dependencies):
            started.append(task.agent)
            if task.agent not in {"quality-reviewer", "privacy-and-fairness-reviewer"}:
                domain_results.add(task.agent)
                return f"domain-result:{task.agent}"
            if task.agent == "privacy-and-fairness-reviewer":
                privacy_seen.append(set(domain_results))
                return "privacy-review-complete"
            quality_seen.append(set(domain_results))
            return "quality-review-complete"

        with patch.object(runtime, "_run_agent", side_effect=fake_agent):
            result = runtime.run("Run all specialist agents")

        self.assertEqual(len(started), 18)
        self.assertEqual(len(set(started)), 18)
        self.assertEqual(len(domain_results), 16)
        self.assertEqual(len(privacy_seen), 1)
        self.assertEqual(len(quality_seen), 1)
        self.assertEqual(privacy_seen[0], domain_results)
        self.assertEqual(quality_seen[0], domain_results)
        self.assertEqual(started[-1], "quality-reviewer")
        self.assertEqual(result["specialists_executed"], 18)
        self.assertEqual(result["specialists_skipped"], 0)
        self.assertEqual(result["model_calls"], 2)  # planner + final synthesis only
        self.assertEqual(result["privacy_review"], "privacy-review-complete")
        self.assertEqual(result["quality_review"], "quality-review-complete")

    def test_plan_rejects_unknown_agent(self):
        client = FakeClient(['{"summary":"bad","tasks":[{"id":"one","agent":"made-up","objective":"x","skills":[],"depends_on":[]}]}'])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)
        with self.assertRaises(ValueError):
            runtime._plan("career objective", all_agents=False)

    def test_full_team_reviewer_failure_falls_back_after_domain_tasks(self):
        first_agent = next(
            slug for slug in self.registry.agents
            if slug not in {"quality-reviewer", "privacy-and-fairness-reviewer"}
        )
        plan = json.dumps({
            "summary": "complete team with one failed specialist",
            "tasks": [{
                "id": "seed",
                "agent": first_agent,
                "objective": "Start full-team review",
                "skills": [],
                "depends_on": [],
            }],
        })
        client = FakeClient([plan])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)

        def fake_agent(task, goal, dependencies):
            if task.agent not in {"quality-reviewer", "privacy-and-fairness-reviewer"} and task.agent == first_agent:
                raise RuntimeError("simulated domain-agent failure")
            return f"result:{task.agent}"

        with patch.object(runtime, "_run_agent", side_effect=fake_agent):
            result = runtime.run("Run all specialists despite one failure", all_agents=True)

        self.assertEqual(result["specialists_planned"], 18)
        self.assertEqual(result["specialists_executed"], 16)
        self.assertEqual(result["specialists_skipped"], 2)
        self.assertEqual(len(result["agent_failures"]), 1)
        self.assertCountEqual(
            {item["agent"] for item in result["agent_skips"]},
            {"privacy-and-fairness-reviewer", "quality-reviewer"},
        )
        self.assertIn("simulated domain-agent failure", result["agent_failures"][0]["error"])
        self.assertTrue(result["quality_review"])
        self.assertTrue(result["privacy_review"])
        self.assertTrue(result["final"])
        self.assertEqual(result["model_calls"], 4)  # planner + fallback reviews + synthesis

    def test_ordinary_plan_keeps_reviewers_as_post_task_stages(self):
        plan = json.dumps({"summary": "ordinary plan", "tasks": [
            {"id": "job", "agent": "job-hunter", "objective": "Find relevant roles", "skills": [], "depends_on": []},
            {"id": "privacy", "agent": "privacy-and-fairness-reviewer", "objective": "Review privacy", "skills": [], "depends_on": []},
            {"id": "quality", "agent": "quality-reviewer", "objective": "Review quality", "skills": [], "depends_on": []},
        ]})
        runtime = AutonomousOrchestrator(self.registry, FakeClient([plan]), self.settings)
        _, tasks = runtime._plan("Find relevant roles", all_agents=False)
        self.assertEqual([task.agent for task in tasks], ["job-hunter"])

    def test_ordinary_plan_rejects_domain_dependency_on_final_reviewer(self):
        plan = json.dumps({"summary": "invalid ordinary plan", "tasks": [
            {"id": "privacy", "agent": "privacy-and-fairness-reviewer", "objective": "Review privacy", "skills": [], "depends_on": []},
            {"id": "job", "agent": "job-hunter", "objective": "Find relevant roles", "skills": [], "depends_on": ["privacy"]},
        ]})
        runtime = AutonomousOrchestrator(self.registry, FakeClient([plan]), self.settings)
        with self.assertRaisesRegex(ValueError, "cannot depend on final review agents"):
            runtime._plan("Find relevant roles", all_agents=False)

    def test_tool_loop_calls_workspace_tool_and_returns_final(self):
        agent_slug = next(iter(self.registry.agents))
        client = FakeClient([
            '{"action":"tool","name":"workspace.read","arguments":{"path":"resume.txt"}}',
            '{"action":"final","content":"Read the resume and found Python experience."}',
        ])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)
        task = AgentTask("t1", agent_slug, "Review resume", [], [])
        result = runtime._run_agent(task, "Review this resume", {})
        self.assertIn("Python experience", result)
        self.assertIn("Python, machine learning", client.calls[1][1])

    def test_scheduler_runs_independent_tasks_concurrently_then_waits_for_dependencies(self):
        a, b, c = list(self.registry.agents)[:3]
        plan = json.dumps({"summary": "dependency plan", "tasks": [
            {"id": "research-a", "agent": a, "objective": "Research A", "skills": [], "depends_on": []},
            {"id": "research-b", "agent": b, "objective": "Research B", "skills": [], "depends_on": []},
            {"id": "synthesis-input", "agent": c, "objective": "Combine A and B", "skills": [], "depends_on": ["research-a", "research-b"]},
        ]})
        client = FakeClient([plan])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)
        barrier = threading.Barrier(2, timeout=3)
        lock = threading.Lock()
        started = []
        dependency_inputs = {}

        def fake_agent(task, goal, dependencies):
            if task.task_id in {"research-a", "research-b"}:
                with lock:
                    started.append(task.task_id)
                barrier.wait()
            else:
                dependency_inputs.update(dependencies)
            return f"result-{task.task_id}"

        with patch.object(runtime, "_run_agent", side_effect=fake_agent):
            result = runtime.run("Research two items and combine them", all_agents=False)

        self.assertEqual(set(started), {"research-a", "research-b"})
        self.assertEqual(set(dependency_inputs), {"research-a", "research-b"})
        self.assertEqual(dependency_inputs["research-a"], "result-research-a")
        self.assertEqual(dependency_inputs["research-b"], "result-research-b")
        self.assertEqual(result["execution_order"][-1], "synthesis-input")
        self.assertEqual(result["specialists_executed"], 3)
        self.assertEqual(result["agent_failures"], [])

    def test_run_executes_specialists_then_reviewers_and_synthesis(self):
        agent_slug = next(iter(self.registry.agents))
        plan = json.dumps({"summary": "one agent plan", "tasks": [{"id": "t1", "agent": agent_slug, "objective": "Review profile", "skills": [], "depends_on": []}]})
        client = FakeClient([plan])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)
        result = runtime.run("Review my profile", all_agents=False)
        self.assertEqual(result["specialists_executed"], 1)
        self.assertEqual(result["model_calls"], 5)
        self.assertTrue(result["final"])
        self.assertIn("privacy-and-fairness-reviewer", client.calls[2][0])
        self.assertIn("quality-reviewer", client.calls[3][0])
        self.assertIn("PRIVACY / FAIRNESS REVIEW FINDINGS", client.calls[3][1])
        self.assertEqual(result["execution_order"], ["t1"])

    def test_run_isolates_specialist_failure_and_still_synthesizes(self):
        agent_slug = next(iter(self.registry.agents))
        plan = json.dumps({"summary": "one agent plan", "tasks": [{"id": "t1", "agent": agent_slug, "objective": "Review profile", "skills": [], "depends_on": []}]})
        client = FakeClient([plan])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)
        with patch.object(runtime, "_run_agent", side_effect=RuntimeError("simulated specialist failure")):
            result = runtime.run("Review my profile", all_agents=False)
        self.assertEqual(len(result["agent_failures"]), 1)
        self.assertIn("simulated specialist failure", result["agent_failures"][0]["error"])
        self.assertTrue(result["quality_review"])
        self.assertTrue(result["privacy_review"])
        self.assertTrue(result["final"])

    def test_failed_specialist_blocks_dependents_but_independent_work_continues(self):
        agents = list(self.registry.agents)
        plan = json.dumps({"summary": "failure dependency plan", "tasks": [
            {"id": "failed-source", "agent": agents[0], "objective": "Run source task", "skills": [], "depends_on": []},
            {"id": "independent", "agent": agents[1], "objective": "Run independent task", "skills": [], "depends_on": []},
            {"id": "dependent", "agent": agents[2], "objective": "Use source output", "skills": [], "depends_on": ["failed-source"]},
        ]})
        client = FakeClient([plan])
        runtime = AutonomousOrchestrator(self.registry, client, self.settings)
        called = []

        def fake_agent(task, goal, dependencies):
            called.append(task.task_id)
            if task.task_id == "failed-source":
                raise RuntimeError("source failed")
            return "independent result"

        with patch.object(runtime, "_run_agent", side_effect=fake_agent):
            result = runtime.run("Continue independent work after a failure", all_agents=False)

        self.assertCountEqual(called, ["failed-source", "independent"])
        self.assertEqual(result["specialists_executed"], 2)
        self.assertEqual(result["specialists_skipped"], 1)
        self.assertEqual(len(result["agent_failures"]), 1)
        self.assertEqual(result["agent_skips"][0]["task_id"], "dependent")
        self.assertIn("failed-source", result["agent_skips"][0]["reason"])
        self.assertTrue(result["final"])

    def test_budgeted_client_reserves_calls_for_review_and_synthesis(self):
        client = BudgetedClient(FakeClient(), limit=5)
        client.reserve(3)
        self.assertEqual(client.generate("system", "one"), '{"action":"final","content":"ok"}')
        self.assertEqual(client.generate("system", "two"), '{"action":"final","content":"ok"}')
        with self.assertRaises(ModelCallBudgetExceeded):
            client.generate("system", "three")
        client.reserve(2)
        self.assertEqual(client.generate("system", "three"), '{"action":"final","content":"ok"}')
        client.reserve(0)
        self.assertEqual(client.generate("system", "four"), '{"action":"final","content":"ok"}')
        self.assertEqual(client.calls, 4)

    def test_run_rejects_dependency_cycle(self):
        a, b = list(self.registry.agents)[:2]
        plan = json.dumps({"summary": "cycle", "tasks": [
            {"id": "a", "agent": a, "objective": "A", "skills": [], "depends_on": ["b"]},
            {"id": "b", "agent": b, "objective": "B", "skills": [], "depends_on": ["a"]},
        ]})
        runtime = AutonomousOrchestrator(self.registry, FakeClient([plan]), self.settings)
        with self.assertRaises(ValueError):
            runtime.run("Cycle test", all_agents=False)

    def test_openai_compatible_provider_uses_user_key(self):
        settings = Settings("openai-compatible", "local-model", "user-key", "http://127.0.0.1:1234/v1", 5, 2, 2, 6, 120, None, self.workspace, self.settings.output_dir)
        with patch("urllib.request.urlopen", return_value=FakeResponse({"choices": [{"message": {"content": "hello"}}]})) as mocked:
            result = ModelClient(settings).generate("system", "user")
        request = mocked.call_args.args[0]
        self.assertEqual(result, "hello")
        self.assertEqual(request.full_url, "http://127.0.0.1:1234/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer user-key")

    def test_openai_provider_uses_user_key_and_model_endpoint(self):
        settings = Settings("openai", "gpt-test", "openai-user-key", "https://api.openai.com/v1", 5, 2, 2, 6, 120, None, self.workspace, self.settings.output_dir)
        with patch("urllib.request.urlopen", return_value=FakeResponse({"choices": [{"message": {"content": "hello"}}]})) as mocked:
            result = ModelClient(settings).generate("system", "user")
        request = mocked.call_args.args[0]
        self.assertEqual(result, "hello")
        self.assertEqual(request.full_url, "https://api.openai.com/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer openai-user-key")

    def test_anthropic_provider_uses_user_key_and_messages_api(self):
        settings = Settings("anthropic", "claude-test", "anthropic-user-key", "https://api.anthropic.com", 5, 2, 2, 6, 120, None, self.workspace, self.settings.output_dir)
        with patch("urllib.request.urlopen", return_value=FakeResponse({"content": [{"type": "text", "text": "hello"}]})) as mocked:
            result = ModelClient(settings).generate("system", "user")
        request = mocked.call_args.args[0]
        headers = {key.lower(): value for key, value in request.header_items()}
        payload = json.loads(request.data)
        self.assertEqual(result, "hello")
        self.assertEqual(request.full_url, "https://api.anthropic.com/v1/messages")
        self.assertEqual(headers["x-api-key"], "anthropic-user-key")
        self.assertEqual(headers["anthropic-version"], "2023-06-01")
        self.assertEqual(payload["system"], "system")

    def test_ollama_provider_uses_local_chat_endpoint_without_api_key(self):
        settings = Settings("ollama", "llama-local", None, "http://127.0.0.1:11434", 5, 2, 2, 6, 120, None, self.workspace, self.settings.output_dir)
        with patch("urllib.request.urlopen", return_value=FakeResponse({"message": {"content": "hello"}})) as mocked:
            result = ModelClient(settings).generate("system", "user")
        request = mocked.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(result, "hello")
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertFalse(payload["stream"])
        self.assertEqual(payload["model"], "llama-local")
        self.assertIsNone(request.get_header("Authorization"))

    def test_brave_llm_context_search_uses_user_key_and_parses_grounding(self):
        payload = {
            "grounding": {
                "generic": [{
                    "url": "https://example.com/research",
                    "title": "Example Research",
                    "snippets": ["Relevant research excerpt."],
                }]
            },
            "sources": {
                "https://example.com/research": {
                    "title": "Example Research",
                    "age": ["Monday", "2026-11-29", "today", "2026-11-29T10:00:00Z"],
                }
            },
        }
        search = BraveSearch("user-owned-brave-key", timeout=5)
        with patch("urllib.request.urlopen", return_value=FakeResponse(payload)) as mocked:
            result = search.search("machine learning internships", country="in")
        request = mocked.call_args.args[0]
        self.assertEqual(request.full_url.split("?", 1)[0], BraveSearch.ENDPOINT)
        self.assertEqual(request.get_header("X-subscription-token"), "user-owned-brave-key")
        self.assertIn("Example Research", result)
        self.assertIn("2026-11-29", result)
        self.assertIn("https://example.com/research", result)
        self.assertIn("Relevant research excerpt.", result)

    def test_brave_search_without_key_fails_closed(self):
        from ls360.search import SearchError
        with self.assertRaises(SearchError):
            BraveSearch(None).search("test query")

    def test_openai_provider_uses_user_key_and_chat_completions(self):
        settings = Settings("openai", "gpt-test-model", "openai-user-key", "https://api.openai.com/v1", 5, 2, 2, 6, 120, None, self.workspace, self.settings.output_dir)
        with patch("urllib.request.urlopen", return_value=FakeResponse({"choices": [{"message": {"content": "hello from openai"}}]})) as mocked:
            result = ModelClient(settings).generate("system", "user")
        request = mocked.call_args.args[0]
        self.assertEqual(result, "hello from openai")
        self.assertEqual(request.full_url, "https://api.openai.com/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer openai-user-key")

    def test_anthropic_provider_uses_messages_api_and_user_key(self):
        settings = Settings("anthropic", "claude-test-model", "anthropic-user-key", "https://api.anthropic.com", 5, 2, 2, 6, 120, None, self.workspace, self.settings.output_dir)
        with patch("urllib.request.urlopen", return_value=FakeResponse({"content": [{"type": "text", "text": "hello"}, {"type": "text", "text": "from anthropic"}]})) as mocked:
            result = ModelClient(settings).generate("system", "user")
        request = mocked.call_args.args[0]
        self.assertEqual(result, "hello\nfrom anthropic")
        self.assertEqual(request.full_url, "https://api.anthropic.com/v1/messages")
        self.assertEqual(request.get_header("X-api-key"), "anthropic-user-key")
        self.assertEqual(request.get_header("Anthropic-version"), "2023-06-01")

    def test_ollama_provider_uses_local_chat_without_api_key(self):
        settings = Settings("ollama", "llama-local-test", None, "http://127.0.0.1:11434", 5, 2, 2, 6, 120, None, self.workspace, self.settings.output_dir)
        with patch("urllib.request.urlopen", return_value=FakeResponse({"message": {"content": "hello from local ollama"}})) as mocked:
            result = ModelClient(settings).generate("system", "user")
        request = mocked.call_args.args[0]
        self.assertEqual(result, "hello from local ollama")
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertIsNone(request.get_header("Authorization"))

    def test_gemini_provider_uses_user_key_and_model_endpoint(self):
        settings = Settings("gemini", "gemini-test", "gemini-user-key", "https://generativelanguage.googleapis.com/v1beta", 5, 2, 2, 6, 120, None, self.workspace, self.settings.output_dir)
        with patch("urllib.request.urlopen", return_value=FakeResponse({"candidates": [{"content": {"parts": [{"text": "hello"}]}}]})) as mocked:
            result = ModelClient(settings).generate("system", "user")
        request = mocked.call_args.args[0]
        self.assertEqual(result, "hello")
        self.assertIn("/models/gemini-test:generateContent", request.full_url)
        self.assertEqual(request.get_header("X-goog-api-key"), "gemini-user-key")


if __name__ == "__main__":
    unittest.main()
