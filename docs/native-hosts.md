# Native subscription-backed multi-agent hosts

LinkedIn Skills 360 supports three execution routes:

1. **Native CLI agent packs:** install the 18 specialist roles into Codex CLI, Claude Code or Google Antigravity CLI; each host authenticates with the user's own account.
2. **ChatGPT Work adapter:** load the role prompts into eligible ChatGPT Work sessions and use Work's hosted native subagents.
3. **Standalone runtime:** run the local Python runtime against Ollama, an OpenAI-compatible local server, or a hosted API endpoint paid for by the user.

The native route is the best fit for people who want to use an existing AI subscription instead of configuring a separate API key. The platform still enforces its own usage allowance, model access and rate limits. Each independent specialist consumes some of that account's usage.

## Generate native agent definitions

From the root of the repository, run:

<pre><code>python scripts/install_native_agents.py --all
</code></pre>

The generator reads the canonical role prompts from agents/ and all 141 canonical SKILL.md workflows from skills/. It creates 18 specialist definitions, a primary coordinator and a host-native copy of every skill for each applicable host. It preserves existing files rather than overwriting them. Use --force only when you intentionally want to replace existing generated definitions.

Install only one host when preferred:

<pre><code>python scripts/install_native_agents.py --codex
python scripts/install_native_agents.py --claude
python scripts/install_native_agents.py --antigravity
</code></pre>

After installation, restart or reload the host so it discovers the new agents. By default, the coordinator delegates all 16 domain roles, then privacy and quality reviewers. Run the [native multi-agent smoke test](native-host-smoke-test.md) to verify 18 distinct executions in the signed-in host.

## ChatGPT Work — hosted native subagents

ChatGPT Work can run subagent workflows in its hosted environment for eligible accounts. This adapter does not install local custom-agent files; instead, provide the repository source to Work through an approved connected source or an attached ZIP, then follow [the ChatGPT Work setup guide](../adapters/chatgpt-work.md). Ask Work to use the 18 canonical role prompts and launch 16 domain specialists as separate native subagents, followed by privacy and quality review. If Work enforces a concurrency limit, it must use batches and still account for all 16 roles.

Work uses the user's signed-in ChatGPT account and its applicable usage limits. Each subagent does model work and consumes additional account allowance. No separate API key or project-maintainer inference credits are used. Work availability depends on account eligibility, rollout and workspace settings.

Official references:
- [ChatGPT Work getting started](https://learn.chatgpt.com/docs/get-started-with-work)
- [ChatGPT Work subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)

## Codex CLI — ChatGPT account

### Requirements and billing

Codex CLI can sign in with a ChatGPT account. Codex is included across ChatGPT plans, including Free and Go, with plan-dependent usage limits. Multi-agent tools are supported in current Codex CLI releases. Subagent work uses the same account's available Codex allowance and applicable credits; a large multi-agent run consumes more than a simple request.

Official references:
- [Using Codex with your ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)
- [Codex subagents and custom-agent configuration](https://learn.chatgpt.com/docs/agent-configuration/subagents)

### Install and use

1. Install Codex CLI using the current official [Codex CLI guide](https://developers.openai.com/codex/cli).
2. From the repository root, run:

<pre><code>python scripts/install_native_agents.py --codex
codex
</code></pre>

3. Sign in with the ChatGPT account you want to use.
4. Ask Codex to invoke the installed project skill (or use its coordinator custom agent):

<pre><code>$linkedin-skills-360 I want a complete AI/ML internship search and profile strategy.
</code></pre>

Project-scoped custom agents are generated in `.codex/agents/`, and all 141 native skills plus the reusable coordinator skill in `.agents/skills/`. The installer adds `enabled = true` and `max_concurrent_threads_per_session = 8` to `.codex/config.toml` when those settings are absent, without overwriting existing choices. If your existing config explicitly sets `enabled = false`, the installer preserves that setting and prints a warning; change it to `true` in `.codex/config.toml` to permit native subagent calls. Codex discovers project custom-agent TOML files from `.codex/agents/` and project skills from `.agents/skills/`. Its subagents inherit the parent session's provider, permissions and MCP servers. Current Codex releases enable subagent workflows by default; the coordinator requests native parallel delegation explicitly and waits for all requested results.

## Claude Code — Claude Pro, Max or Ultra

### Requirements and billing

Claude Code can use an individual's active Claude Pro, Max or Ultra subscription when the user signs in with the same Claude credentials. Claude Code and Claude app usage share the plan's limits. If ANTHROPIC_API_KEY is set in the environment, Claude Code may use that API key instead of the subscription, which can cause separate API charges.

Official references:
- [Use Claude Code with your Pro, Max or Ultra plan](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan)
- [Claude Code subagents](https://docs.anthropic.com/en/docs/claude-code/sub-agents)

### Install and use

1. Install Claude Code using the current official [Claude Code documentation](https://code.claude.com/docs/en/overview).
2. From the repository root, run:

<pre><code>python scripts/install_native_agents.py --claude
claude
</code></pre>

3. Sign in using the Claude account that has the subscription.
4. Check that ANTHROPIC_API_KEY is not set if the intention is to stay on the subscription allowance. In bash/zsh, remove it from the current shell with:

<pre><code>unset ANTHROPIC_API_KEY
</code></pre>

In PowerShell:

<pre><code>$env:ANTHROPIC_API_KEY = $null
</code></pre>

5. Run the orchestrated workflow using the installed slash skill:

<pre><code>/linkedin-skills-360 I want a complete AI/ML internship search and profile strategy.
</code></pre>

Specialists are generated under .claude/agents/. All 141 native skills and the main workflow skill are generated under .claude/skills/. The parent uses Claude Code's native Agent tool to delegate independent tasks and collect their results.

## Google Antigravity CLI — Google account

### Requirements and billing

Antigravity supports authentication with a personal Google account on Free, Pro or Ultra plans. Google AI Pro paid subscribers receive a higher quota and access to additional models within their shared Gemini quota; model availability and quotas differ by plan. Trial entitlements may be different from paid Pro.

Google announced that Gemini CLI and Gemini Code Assist stopped serving consumer Google AI Pro/Ultra requests on June 18, 2026. Use Antigravity CLI for the subscription-backed multi-agent route rather than assuming the old Gemini CLI subscription path still works.

Official references:
- [Antigravity plans and quota](https://antigravity.google/docs/plans/)
- [Antigravity authentication](https://antigravity.google/docs/install/)
- [Custom subagents and native execution](https://antigravity.google/docs/subagents?tab=cli)
- [Google's Gemini CLI to Antigravity transition announcement](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/)

### Install and use

1. Install Antigravity CLI using the official [getting-started guide](https://antigravity.google/docs/getting-started). On macOS/Linux, run the official installer; on Windows PowerShell, use the PowerShell installer:
On macOS/Linux:

<pre><code>curl -fsSL https://antigravity.google/cli/install.sh | bash
agy --version
</code></pre>

On Windows PowerShell:

<pre><code>irm https://antigravity.google/cli/install.ps1 | iex
agy --version
</code></pre>

2. Sign in with the personal Google account that has the relevant plan entitlement.
3. From the repository root, generate the agent pack and launch the documented CLI command:

<pre><code>python scripts/install_native_agents.py --antigravity
agy
</code></pre>

4. In Antigravity CLI, type /agents and select linkedin-skills-360-orchestrator as the primary agent, or ask it to use the linkedin-skills-360 workspace skill.
5. Give it the outcome you want. The primary coordinator can delegate to the installed custom subagents using native Antigravity subagent invocation. Use /agents to inspect running and completed subagents.

To prevent the account from purchasing extra credits after its included quota is exhausted, open Antigravity Settings and set **AI Credit Overages** to **Never**. The run will then stop when the included quota is exhausted and resume when the quota refreshes; it will not automatically use purchased credits.

The generator creates workspace-scoped definitions under .agents/agents/ and all 141 canonical skill folders plus the reusable orchestrator skill under .agents/skills/. The primary coordinator loads the canonical skills and the LinkedIn Skills 360 orchestration skill; each specialist is marked subagent: true and inherits the parent model tier by default. The primary coordinator has mainAgent: true and the invoke_subagent capability.

## What happens when an agent runs?

The 18 roles are installed as 18 separately addressable native agent definitions. The native platform launches a separate subagent context for each task the coordinator delegates. Independent tasks can run concurrently; tasks that depend on earlier results must wait for them. All agents use the parent host's permitted model/account unless the host and user explicitly configure otherwise.

The default coordinator delegates all 16 domain specialists independently, then runs Privacy & Fairness Reviewer and Quality Reviewer in sequence. Each domain role receives a distinct bounded task and must return a result or a reasoned not-applicable status. A 1–6-agent focused team is available only when the user explicitly asks for lower usage. Full-team runs consume materially more plan allowance.

## What is and is not included in the user's subscription?

- The project does not consume maintainer-owned API credits, hold provider API keys, or run a hosted inference proxy.
- Native Codex, Claude Code and Antigravity agent calls, plus ChatGPT Work subagents, use the user's signed-in account and consume that platform's included usage allowance.
- Usage is not unlimited. A large run with 18 specialists, reviewers and synthesis can exhaust a plan's allowance sooner than one ordinary chat response.
- If a user configures a separate API key, calls may be billed separately by that provider.
- Local Ollama uses the user's hardware and does not incur a model API request charge.
- Web search integrations may be a separate service with separate limits or billing.

## Compatibility boundary

The native packs and ChatGPT Work adapter target environments with actual subagent capabilities. Pasting a repository URL into an ordinary AI chat interface does not install or execute 18 independent agents. The standalone runtime works with local Ollama and user-configured API endpoints; it does not convert consumer chat subscriptions into API access. Plain chat interfaces without delegation can only run the prompts sequentially.

## Safety boundary

Native subagents inherit the parent host's permissions and execution policy. Keep the parent in the least-privileged mode that still allows its task. The generated prompts prohibit account automation and require human approval for real-world actions. They are designed for research, analysis, planning and drafting—not scraping, messaging, publishing, application submission or automated hiring decisions.
