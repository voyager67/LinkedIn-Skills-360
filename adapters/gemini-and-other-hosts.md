# Gemini and other AI hosts

Use the core workflow by attaching or pasting the selected `SKILL.md` wherever the model accepts detailed instructions. If the host supports project-level instructions or reusable skills, follow its current documentation and install the folder in the supported location.

The Markdown content is intentionally not tied to a provider API. Models may differ in context size, instruction-following, file handling, browsing, memory, tools and agent delegation. Keep the output contract intact, but review important factual and safety requirements after each run.

For local or open-weight models, keep inputs short enough for the context window and avoid sending sensitive resumes, inbox messages or candidate data to an untrusted endpoint.


## Google Antigravity CLI native agents

For Google AI Pro/Ultra subscription-backed subagents, use Google Antigravity CLI rather than assuming consumer Gemini CLI subscription auth remains available. Google announced that consumer Google AI Pro/Ultra requests to Gemini CLI stopped on June 18, 2026. Antigravity supports personal Google account sign-in, custom workspace subagents and concurrent native delegation.

Install the CLI with the official [Antigravity getting-started guide](https://antigravity.google/docs/getting-started). On macOS/Linux use `curl -fsSL https://antigravity.google/cli/install.sh | bash`; on Windows PowerShell use `irm https://antigravity.google/cli/install.ps1 | iex`. Verify with `agy --version`.

Then install and launch:

<pre><code>python scripts/install_native_agents.py --antigravity
agy
</code></pre>

Use /agents and select linkedin-skills-360-orchestrator. Its 18 native subagents are discovered from .agents/agents/. Paid Google AI Pro subscribers receive higher Antigravity quotas and access to additional models within their shared Gemini quota; trial entitlements may differ. Verify that the Google account actually shows the paid Pro entitlement.

Official details: [Antigravity plans](https://antigravity.google/docs/plans/), [CLI installation](https://antigravity.google/docs/getting-started), [custom subagents](https://antigravity.google/docs/subagents?tab=cli), and [Google's Gemini CLI transition announcement](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/).
