from __future__ import annotations

import importlib.util
import tempfile
import tomllib
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "install_native_agents.py"
spec = importlib.util.spec_from_file_location("native_agent_installer", SCRIPT)
installer = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(installer)

AGENTS = [
    "candidate-experience-partner", "career-growth-coach", "career-transition-advisor",
    "content-strategist", "creator-community-manager", "hiring-process-designer",
    "interview-coach", "job-hunter", "linkedin-ads-strategist", "outreach-writer",
    "page-marketing-strategist", "privacy-and-fairness-reviewer", "profile-optimizer",
    "quality-reviewer", "recruiter-assistant", "recruiter-operations-partner",
    "research-analyst", "sales-development-strategist",
]


def make_repo(root: Path) -> Path:
    (root / "agents").mkdir(parents=True)
    skills_root = root / "skills"
    skills_root.mkdir()
    (root / "agents" / "orchestrator.md").write_text("# Canonical orchestrator\n", encoding="utf-8")
    for i in range(141):
        slug = f"skill-{i:03d}"
        folder = skills_root / slug
        folder.mkdir()
        (folder / "SKILL.md").write_text(
            f"---\nname: {slug}\ndescription: Workflow for test task {i}.\n---\n\n# Test skill {i}\n",
            encoding="utf-8",
        )
    for slug in AGENTS:
        (root / "agents" / f"{slug}.md").write_text(
            f"# {slug}\n\n## Mission\nSpecialist mission for {slug}.\n\n## Boundaries\nStay safe.\n",
            encoding="utf-8",
        )
    return root


class NativeInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = make_repo(Path(self.temp.name) / "repo")

    def tearDown(self):
        self.temp.cleanup()

    def test_antigravity_emits_18_subagents_and_primary_coordinator(self):
        results = installer.install(self.repo, "antigravity")
        target = self.repo / ".agents" / "agents"
        self.assertEqual(len(results), 161)
        self.assertEqual(len(list(target.glob("*.md"))), 19)
        primary = (target / "linkedin-skills-360-orchestrator.md").read_text(encoding="utf-8")
        self.assertIn("mainAgent: true", primary)
        self.assertIn("subagent: false", primary)
        self.assertIn("  - invoke_subagent", primary)
        self.assertIn("  - search_web", primary)
        self.assertIn("Available specialist agents", primary)
        self.assertIn("invoke all 16 domain specialists as separate native subagents", primary)
        self.assertIn("invoke privacy-and-fairness-reviewer", primary)
        self.assertIn("invoke quality-reviewer", primary)
        self.assertIn("\n## Available specialist agents\n", primary)
        self.assertTrue(primary.startswith("---\nname:"))
        self.assertNotIn("skills:", primary)
        specialist = (target / "job-hunter.md").read_text(encoding="utf-8")
        self.assertTrue(specialist.startswith("---\nname:"))
        self.assertIn("subagent: true", specialist)
        self.assertIn("  - search_web", specialist)
        self.assertIn("  - read_url_content", specialist)
        self.assertIn("Specialist mission for job-hunter", specialist)
        native_skills = self.repo / ".agents" / "skills"
        self.assertEqual(len(list(native_skills.glob("*/SKILL.md"))), 142)
        self.assertTrue((native_skills / "skill-000" / "SKILL.md").is_file())
        for source in sorted((self.repo / "skills").glob("*/SKILL.md")):
            mirrored = native_skills / source.parent.name / "SKILL.md"
            self.assertEqual(mirrored.read_bytes(), source.read_bytes())
        skill = native_skills / "linkedin-skills-360" / "SKILL.md"
        self.assertTrue(skill.is_file())
        skill_text = skill.read_text(encoding="utf-8")
        self.assertIn("invoke all 18 specialists independently on every run", skill_text)
        self.assertIn("Delegate all 16 domain roles as separate native subagent sessions", skill_text)
        self.assertIn("always invoke privacy-and-fairness-reviewer", skill_text)
        self.assertIn("Then invoke quality-reviewer", skill_text)
        self.assertNotIn("\\n", skill_text)

    def test_claude_emits_18_subagents_and_invokable_skill(self):
        results = installer.install(self.repo, "claude")
        target = self.repo / ".claude" / "agents"
        self.assertEqual(len(results), 160)
        self.assertEqual(len(list(target.glob("*.md"))), 18)
        skill = self.repo / ".claude" / "skills" / "linkedin-skills-360" / "SKILL.md"
        self.assertTrue(skill.is_file())
        skill_text = skill.read_text(encoding="utf-8")
        self.assertIn("allowed-tools: Agent", skill_text)
        self.assertIn("invoke all 18 specialists independently on every run", skill_text)
        self.assertIn("Delegate all 16 domain roles as separate native subagent sessions", skill_text)
        self.assertIn("always invoke privacy-and-fairness-reviewer", skill_text)
        self.assertIn("Then invoke quality-reviewer", skill_text)
        native_skills = self.repo / ".claude" / "skills"
        self.assertEqual(len(list(native_skills.glob("*/SKILL.md"))), 142)
        self.assertTrue((native_skills / "skill-000" / "SKILL.md").is_file())

    def test_codex_emits_18_custom_agents_and_orchestrator(self):
        results = installer.install(self.repo, "codex")
        target = self.repo / ".codex" / "agents"
        self.assertEqual(len(results), 162)
        self.assertEqual(len(list(target.glob("*.toml"))), 19)
        for agent_file in target.glob("*.toml"):
            parsed = tomllib.loads(agent_file.read_text(encoding="utf-8"))
            self.assertIn("name", parsed)
            self.assertIn("description", parsed)
            self.assertIn("developer_instructions", parsed)
        config = (self.repo / ".codex" / "config.toml").read_text(encoding="utf-8")
        self.assertIn("max_concurrent_threads_per_session = 8", config)
        agent = (target / "job-hunter.toml").read_text(encoding="utf-8")
        self.assertIn('name = "job-hunter"', agent)
        self.assertIn("developer_instructions =", agent)
        self.assertNotIn("\nmodel =", agent)
        coordinator = (target / "linkedin-skills-360-orchestrator.toml").read_text(encoding="utf-8")
        coordinator_data = tomllib.loads(coordinator)
        self.assertIn("Available specialist agents", coordinator_data["developer_instructions"])
        self.assertNotIn("---\\nname: linkedin-skills-360", coordinator_data["developer_instructions"])
        self.assertNotIn("independently executing linkedin-skills-360-orchestrator specialist", coordinator)
        native_skills = self.repo / ".agents" / "skills"
        self.assertEqual(len(list(native_skills.glob("*/SKILL.md"))), 142)
        self.assertTrue((native_skills / "skill-000" / "SKILL.md").is_file())
        skill = native_skills / "linkedin-skills-360" / "SKILL.md"
        self.assertTrue(skill.is_file())
        skill_text = skill.read_text(encoding="utf-8")
        self.assertIn("invoke all 18 specialists independently on every run", skill_text)
        self.assertIn("Delegate all 16 domain roles as separate native subagent sessions", skill_text)
        self.assertIn("always invoke privacy-and-fairness-reviewer", skill_text)
        self.assertIn("Then invoke quality-reviewer", skill_text)

    def test_preexisting_user_agent_is_preserved_without_force(self):
        path = self.repo / ".codex" / "agents" / "job-hunter.toml"
        path.parent.mkdir(parents=True)
        path.write_text("custom user content", encoding="utf-8")
        results = installer.install(self.repo, "codex", force=False)
        self.assertEqual(path.read_text(encoding="utf-8"), "custom user content")
        self.assertIn("preserved", dict(results)[str(path.relative_to(self.repo))])

    def test_existing_native_skill_is_preserved_without_force(self):
        path = self.repo / ".agents" / "skills" / "skill-000" / "SKILL.md"
        path.parent.mkdir(parents=True)
        path.write_text("user-maintained skill content", encoding="utf-8")
        results = installer.install(self.repo, "antigravity", force=False)
        self.assertEqual(path.read_text(encoding="utf-8"), "user-maintained skill content")
        self.assertIn("preserved", dict(results)[str(path.relative_to(self.repo))])
        self.assertTrue((self.repo / ".agents" / "skills" / "skill-001" / "SKILL.md").is_file())

    def test_codex_config_merges_agents_section_without_clobbering_settings(self):
        path = self.repo / ".codex" / "config.toml"
        path.parent.mkdir(parents=True)
        path.write_text('model = "inherit"\n\n[agents]\n', encoding="utf-8")
        result = installer.write_codex_config(path, force=False, dry_run=False)
        content = path.read_text(encoding="utf-8")
        self.assertEqual(result, "merged native subagent settings")
        self.assertIn('model = "inherit"', content)
        self.assertIn("[agents]\nenabled = true\nmax_concurrent_threads_per_session = 8", content)

    def test_codex_config_preserves_existing_concurrency_value(self):
        path = self.repo / ".codex" / "config.toml"
        path.parent.mkdir(parents=True)
        path.write_text("[agents]\nmax_concurrent_threads_per_session = 4\n", encoding="utf-8")
        result = installer.write_codex_config(path, force=True, dry_run=False)
        self.assertEqual(result, "merged native subagent settings")
        content = path.read_text(encoding="utf-8")
        self.assertIn("enabled = true", content)
        self.assertIn("max_concurrent_threads_per_session = 4", content)

    def test_codex_config_preserves_explicit_multi_agent_disablement(self):
        path = self.repo / ".codex" / "config.toml"
        path.parent.mkdir(parents=True)
        path.write_text("[agents]\nenabled = false\nmax_concurrent_threads_per_session = 3\n", encoding="utf-8")
        result = installer.write_codex_config(path, force=False, dry_run=False)
        self.assertIn("agents.enabled=false preserved", result)
        content = path.read_text(encoding="utf-8")
        self.assertIn("enabled = false", content)
        self.assertIn("max_concurrent_threads_per_session = 3", content)

    def test_codex_config_new_file_enables_native_subagents(self):
        path = self.repo / ".codex" / "config.toml"
        result = installer.write_codex_config(path, force=False, dry_run=False)
        self.assertEqual(result, "installed")
        self.assertIn("enabled = true", path.read_text(encoding="utf-8"))

    def test_missing_specialist_is_rejected(self):
        (self.repo / "agents" / "sales-development-strategist.md").unlink()
        with self.assertRaises(ValueError):
            installer.load_agents(self.repo)


if __name__ == "__main__":
    unittest.main()
