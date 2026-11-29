# Claude Code

Use the current Claude Code skill installation/discovery rules documented by Anthropic. Copy only the needed folders from `skills/` into a supported skills directory. Keep the entire folder so the `SKILL.md` and any supporting files remain together.

For a one-off task, open the selected `SKILL.md`, paste or attach it, and provide the requested inputs. For cross-workflow tasks, also provide `agents/orchestrator.md` and the selected specialist prompt.

Do not assume every environment supports the same directory, slash command naming or automatic loading. Do not add LinkedIn login credentials, cookies, browser automation or scraping tools to the workflow.


## Subscription-backed native subagents

The native installer generates 18 project-scoped Claude Code subagents in .claude/agents/ and a /linkedin-skills-360 orchestration skill. Sign in with Claude Pro, Max or Ultra. Claude Code shares the plan's usage limits with Claude apps. If ANTHROPIC_API_KEY is set, Claude Code can select API authentication instead of the subscription; remove it from the environment when the goal is to stay within the included subscription allowance.

Install and start:

<pre><code>python scripts/install_native_agents.py --claude
claude
</code></pre>

Then invoke:

<pre><code>/linkedin-skills-360 Build my job-search and professional profile strategy.
</code></pre>

Official setup: [Claude Code with Pro, Max or Ultra](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan) and [Claude Code subagents](https://docs.anthropic.com/en/docs/claude-code/sub-agents).
