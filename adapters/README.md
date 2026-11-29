# AI host adapters

The core is provider-neutral: a `SKILL.md` is Markdown instructions plus YAML metadata. Any model that can interpret these instructions can use a skill when the file is in its context. Automatic skill discovery, persistent loading, filesystem access, tools and multi-agent delegation are host-specific capabilities—not guarantees of the skill format.

| Host / model environment | Native independent agents | Account/billing route |
|---|---|---|
| Codex CLI | 18 project-scoped custom agents plus coordinator | Sign in with ChatGPT account; plan usage limits apply |
| Claude Code | 18 custom subagents plus /linkedin-skills-360 skill | Sign in with Claude Pro, Max or Ultra; shared plan limits apply |
| Google Antigravity CLI | 18 workspace subagents plus primary coordinator | Sign in with personal Google account; quotas depend on plan |
| ChatGPT Work | Hosted native subagents launched by the coordinator prompt; all 18 roles are delegated in staged batches | Eligible ChatGPT account; Work usage limits apply |
| Other AI chat apps | Sequential prompt/skill use unless the host provides native subagents | Use that host's supported tools or a user-configured endpoint |
| Local/open-weight LLM | Native agents if run inside a compatible host; otherwise local runtime | User's hardware; no model API call fee for local inference |

## Portable single-skill method

1. Open `skills/<skill-name>/SKILL.md`.
2. Paste or attach the complete file in the AI chat.
3. State the task and provide the minimum relevant inputs.
4. Ask the model to follow the workflow and output contract.
5. Review assumptions, facts and actions before using the result.

## Orchestrated method

Provide `agents/orchestrator.md` plus the relevant specialist file and skill. If the host supports delegation, separate work into specialists using the handoff contract. Otherwise, follow the route sequentially in one conversation. Do not claim that separate agents ran when they did not.

See the host-specific notes: [Claude Code](claude-code.md), [Codex](codex.md), [ChatGPT](chatgpt.md), [ChatGPT Work multi-agent setup](chatgpt-work.md), and [Gemini and other hosts](gemini-and-other-hosts.md).


## Native subscription-backed multi-agent installation

Run `python scripts/install_native_agents.py --all` from the repository root. The installer copies all 141 canonical `SKILL.md` workflows into the host's native skill-discovery folder and installs the 18 specialist agents plus the orchestrator.

| Host | Specialist agents | Skills |
|---|---|---|
| Codex CLI | `.codex/agents/` | `.agents/skills/` |
| Claude Code | `.claude/agents/` | `.claude/skills/` |
| Antigravity CLI | `.agents/agents/` | `.agents/skills/` |

Existing files are preserved by default. Use `--force` only when you intentionally want to replace existing generated files. See [native host installation and usage](../docs/native-hosts.md).

## Autonomous execution runtime

For users who want local execution, install the standalone runtime. It loads the 18 specialist prompts and skill files, executes all 16 domain specialists as separate model calls by default, runs independent tasks concurrently, then performs privacy and quality review. Use `--focused-agents` only when the user explicitly chooses a smaller team.

The runtime supports a user-configured Ollama endpoint, OpenAI API, Anthropic API, Gemini Developer API and OpenAI-compatible endpoints. It does not use project-maintainer API credentials. Each hosted provider requires credentials and billing owned by the user; local Ollama avoids model API charges but uses the user's hardware.

See [runtime installation and provider configuration](../runtime/README.md).

## MCP-capable hosts

The optional MCP server exposes tools to discover agents, search/read skills and invoke the local autonomous runtime. It works only in AI applications that support configuring a local MCP server. The host may use its current model session to inspect prompts; the run_autonomous tool calls the model endpoint configured in the local runtime. MCP does not grant API access through a consumer chat subscription or make all AI apps compatible automatically.

The current MCP Python SDK v2 integration requires Python 3.11+. See [the MCP host section](../runtime/README.md#connect-an-mcp-capable-ai-application) and the host's current documentation.

