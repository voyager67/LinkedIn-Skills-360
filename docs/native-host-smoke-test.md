# Native multi-agent smoke test

This test verifies that your signed-in AI host actually discovers and executes the 18 LinkedIn Skills 360 specialist subagents. It is not a benchmark of model quality. It makes no LinkedIn requests, uses no personal data, and requires no project-maintainer API key.

## 1. Install the host pack

From the repository root, install only the host you intend to test:

<pre><code>python scripts/install_native_agents.py --codex
python scripts/install_native_agents.py --claude
python scripts/install_native_agents.py --antigravity
</code></pre>

The installer is idempotent for its own generated files and preserves existing files by default. Restart or reload the selected host after installation.

Expected files:

| Host | Specialist definitions + coordinator | Native skill files |
|---|---|---|
| Codex CLI | 19 TOML files in .codex/agents/ | 141 canonical skills + one orchestrator skill in .agents/skills/ |
| Claude Code | 18 Markdown subagents in .claude/agents/ | 141 canonical skills + one orchestrator skill in .claude/skills/ |
| Antigravity CLI | 18 Markdown subagents + one primary coordinator in .agents/agents/ | 141 canonical skills + one orchestrator skill in .agents/skills/ |
| ChatGPT Work | Hosted subagents launched at runtime; no local agent files | Make role prompts and relevant skills available through an attached ZIP or approved connected source |

The expected role slugs are the 18 Markdown files under agents/ excluding orchestrator.md. Do not count the primary coordinator as a specialist.

## 2. Confirm the account route

Use the native CLI and sign in with the subscription account you intend to use.

- **Codex CLI:** sign in through the ChatGPT account flow, not API-key authentication. Do not set OPENAI_API_KEY for this subscription-backed test.
- **Claude Code:** sign in with the Claude Pro, Max or Ultra account. Ensure ANTHROPIC_API_KEY is not set; otherwise Claude Code can use API billing rather than the included subscription allowance.
- **Antigravity CLI:** sign in with the Google account whose plan/quota you intend to use. If you must not permit paid overages, set Antigravity's AI Credit Overages to Never before the test.
- **ChatGPT Work:** use an account/workspace where Work and its subagent capability are enabled. It uses the signed-in account's Work allowance; a separate API key is not required. Follow [the Work adapter](../adapters/chatgpt-work.md) to attach or connect repository source.

All 18 agent calls consume the selected account's normal usage allowance. This does not use LinkedIn Skills 360 maintainer credits. Do not run the test if your plan quota is exhausted or you do not wish to use it.

## 3. Launch the orchestrator

- **Codex CLI:** from the repository root, start codex and invoke the project skill with $linkedin-skills-360.
- **Claude Code:** from the repository root, start claude and invoke /linkedin-skills-360.
- **Antigravity CLI:** from the repository root, start agy, open /agents, and select linkedin-skills-360-orchestrator as the primary agent.
- **ChatGPT Work:** start a Work task, attach the repository ZIP or use an approved connected source, then paste the smoke-test prompt below. Work is hosted; the repo is not installed as local custom-agent files.

Paste the following smoke-test objective:

<pre><code>Run the LinkedIn Skills 360 NATIVE MULTI-AGENT SMOKE TEST.

This test is deliberately safe and does not require my resume, profile,
LinkedIn account, personal information, internet research or external actions.

1. Read agents/orchestrator.md, docs/agent-protocol.md and the installed
   native LinkedIn Skills 360 coordinator skill.
2. Read the exact specialist catalogue from agents/. Discover the 18 roles
   from their canonical files. Do not count the coordinator as a specialist.
3. First invoke the 16 non-reviewer specialists as 16 separate native
   subagent sessions. Launch independent tasks concurrently and wait for
   all requested subagents to finish.
4. Give each specialist this bounded task:
   - Confirm its exact specialist slug and that its own canonical role file
     is available.
   - Find one relevant canonical skill slug from skills/README.md.
   - State its specialist responsibility in one sentence.
   - Return a short structured result with its slug, task ID if provided
     by the host, selected skill, and completion status.
   - Do not use web search, personal data or external tools.
5. After all 16 domain specialists have returned, invoke
   privacy-and-fairness-reviewer as a separate native subagent. Give it
   all 16 short results and ask it to check that the smoke test disclosed
   no personal data or unsafe action.
6. Wait for that reviewer. Then invoke quality-reviewer as a separate
   native subagent. Give it all 16 domain results plus the privacy review.
   Ask it to verify that all expected roles returned exactly once.
7. Wait for the quality reviewer and report a final table with all 18
   specialist slugs, whether each was actually invoked, whether it
   completed, and its returned one-line finding.
8. Report failed, missing, skipped, duplicate or quota-blocked agents
   honestly. Do not simulate a subagent result, summarize a role prompt
   as if that agent executed, or claim parallel execution unless the
   native host confirms independent subagent invocations.
9. Do not run LinkedIn account actions, browser automation, scraping,
   sending, posting, applying, or hiring decisions.

PASS requires 18 separate specialist invocations: 16 domain specialists,
then privacy-and-fairness-reviewer, then quality-reviewer. The coordinator
itself does not count as one of the 18.
</code></pre>

## 4. What counts as a pass?

A pass requires the host to report 18 distinct specialist executions—not just the names of 18 Markdown files. The 16 domain agents must finish before the privacy review; quality review must finish after privacy review. The final report must identify any actual invocation or completion failures.

Save the host transcript or execution trace with the repository commit SHA, host name/version, model identifier, account-plan type, date, and the number of specialists actually invoked. Do not save API keys, authentication tokens, personal resumes or private account details in the repository.

## 5. Troubleshooting

- If the host says an agent is missing, restart/reload it and check the exact generated location shown above.
- If the host prints the role description instead of invoking a subagent, it has not passed. Ask it to use the native subagent tool and return the real invocation result.
- If the host reports a usage/quota limit, stop the test. Do not enable paid overages or insert an API key merely to make the test pass.
- If a specialist fails, record the failure. Do not count a retry and the original attempt as two distinct roles.
- If an ordinary chat product cannot launch independent subagents, use its supported native CLI/agent host or the standalone local BYO-model runtime (runtime/README.md). Pasting the repository URL into a regular chat does not create 18 separate agents. ChatGPT Work is a supported hosted route only when its native subagent feature is available.
