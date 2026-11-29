# OpenAI Codex

The skills are plain Markdown and can be supplied as task context. Where the installed Codex version supports reusable skill directories, copy the selected `skills/<name>/` folders to a documented location and verify that Codex discovers them.

For a single task, attach or paste the `SKILL.md`. For routing, include `agents/orchestrator.md` and the needed specialist. When delegation is unavailable, execute the same workflow sequentially.

Check current Codex documentation for supported locations and invocation behaviour. This adapter does not claim persistent auto-loading for all clients or plans.


## Subscription-backed native subagents

The native installer creates 18 custom Codex agents and a LinkedIn Skills 360 coordinator in .codex/agents/. Current Codex CLI releases support project-scoped custom agents and native multi-agent tools. Sign in with the user's ChatGPT account; Codex usage limits depend on the plan.

Install:

<pre><code>python scripts/install_native_agents.py --codex
codex
</code></pre>

Then ask Codex to use the linkedin-skills-360-orchestrator custom agent, select relevant specialist agents, delegate independent tasks concurrently, wait for results, and perform final review. Explicitly request a full-team audit to invoke all 18 specialists.

Official setup: [Codex with a ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) and [custom subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).
