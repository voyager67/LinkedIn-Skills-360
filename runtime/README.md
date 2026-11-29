# Autonomous BYO-model runtime

LinkedIn Skills 360 now includes a local-first execution runtime. It turns the repository's 18 specialist role prompts and 141 skill workflows into coordinated multi-agent runs using a model endpoint configured by each user.

**No maintainer-owned API key or inference proxy is used.** The runtime executes on the user's machine and sends requests only to their configured model endpoint.

## What executes

1. A planner reads the orchestrator, specialist catalogue and skill catalogue, then creates a validated task graph.
2. The runtime loads selected specialist role prompts and relevant skill files.
3. Specialists run as separate model calls. Independent tasks execute concurrently; dependent tasks wait for prerequisites.
4. Each specialist can use bounded tools to search/read skills, read approved shared reference files from docs/, templates/ and examples/, inspect the user's configured workspace, and optionally conduct web research.
5. Separate Quality Reviewer and Privacy & Fairness Reviewer calls inspect the outputs.
6. A final synthesis call produces a report and machine-readable run manifest.

All 18 specialist roles execute independently by default: the planner creates distinct tasks for the 16 domain specialists; Privacy & Fairness Reviewer runs after those results; Quality Reviewer runs after privacy review. Add `--focused-agents` only when you explicitly want a smaller 1–6-agent domain team. Independent work runs concurrently up to the configured limit; dependencies run in later waves.

## Cost and model ownership

| Configuration | Who supplies compute/credentials? | Inference charge |
|---|---|---|
| Local Ollama model | User's own computer | No model API charge; user supplies hardware, electricity and storage |
| OpenAI API | User's API key and account | Billed by OpenAI to the user |
| Anthropic API | User's API key and account | Billed by Anthropic to the user |
| Gemini Developer API | User's API key and account | Billed under the user's Google AI API project |
| OpenAI-compatible endpoint | User's endpoint and credentials | Determined by that endpoint |

This project does not consume repository-maintainer API credits and does not provide a hosted inference proxy.

The standalone runtime does not authenticate through ChatGPT, Gemini or Claude consumer browser sessions. It does not automate browser logins, reuse cookies, or bypass provider billing. For subscription-backed execution, use the native host routes (Codex CLI, Claude Code, Antigravity CLI or eligible ChatGPT Work) described in `docs/native-hosts.md`; the local runtime itself still uses the model endpoint the user configures.

Optional Brave web search is a separate user-owned service and may have its own charges. It can be left unconfigured.

## Requirements

- Python 3.10+ for the local CLI/runtime core.
- A local model endpoint such as Ollama, or a model API account the user chooses.
- Python 3.11+ only if installing the optional official MCP Python SDK v2 integration.
- No LinkedIn account credentials, database, cloud deployment or project API key.

## Install

Run these commands from the root of a LinkedIn-Skills-360 checkout.

<pre><code>python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -e ./runtime
</code></pre>

Create your private configuration file.

<pre><code># macOS / Linux
cp runtime/.env.example .env
# Windows PowerShell
Copy-Item runtime/.env.example .env
</code></pre>

Edit the .env file. Never commit it or share its API keys. The repository ignores .env, local workspace and generated reports.

## Configure a local model (no model API key)

1. Install Ollama from its official website and start the Ollama service.
2. Download a model your computer can run.

<pre><code>ollama pull llama3.1:8b
</code></pre>

3. Set these values in .env.

<pre><code>LS360_PROVIDER=ollama
LS360_MODEL=llama3.1:8b
LS360_BASE_URL=http://127.0.0.1:11434
LS360_API_KEY=
</code></pre>

The specific model is your choice. Larger models usually need more RAM/VRAM. Tool-call and structured JSON reliability varies by model; test the model you intend to use.

## Configure a hosted API you own

For OpenAI, Anthropic or Gemini, set LS360_PROVIDER, LS360_MODEL and LS360_API_KEY to values from your own developer account. The provider charges your account under its current pricing and limits.

For a local OpenAI-compatible server, use:

<pre><code>LS360_PROVIDER=openai-compatible
LS360_MODEL=your-local-model-name
LS360_BASE_URL=http://127.0.0.1:1234/v1
LS360_API_KEY=
</code></pre>

Change the URL and credentials to match an endpoint you operate or are authorized to use.

## Prepare a private workspace

Put redacted input files in .ls360-workspace/, for example:

<pre><code>.ls360-workspace/
  resume.md
  target-job.md
  profile-text.md
  career-goals.md
</code></pre>

Built-in tools can read shared project reference files only from docs/, templates/ and examples/, so skills can follow cross-references such as docs/profile-rubric.md. User-workspace tools list, search and read supported text files inside the configured folder; they do not edit originals. Both path boundaries block traversal and symlink escapes, and hidden folders/credential files are excluded. Do not put passwords, tokens, cookies, identity documents or unnecessary sensitive data in this workspace.

## Run it

Check the configured environment.

<pre><code>ls360 doctor
ls360 agents
ls360 skills
</code></pre>

Run a user objective.

<pre><code>ls360 run --goal "Build an evidence-based plan to find an AI/ML internship. Review my resume and target job descriptions in the workspace."
</code></pre>

The default is full 18-agent execution. Use focused mode only when you explicitly prefer fewer model calls.

<pre><code>ls360 run --goal "Review my internship strategy from all 18 specialist perspectives."
# Optional lower-usage mode: select only task-relevant domain specialists
ls360 run --focused-agents --goal "Quickly review my profile headline."
</code></pre>

Reports and machine-readable run manifests are saved in .ls360-output/ by default.

## Controls

| Variable | Default | Purpose |
|---|---:|---|
| LS360_MAX_PARALLEL_AGENTS | 4 | Concurrent specialists, maximum 8 |
| LS360_MAX_AGENTS | 6 | Domain-agent limit in explicit focused mode; maximum 18 |
| LS360_MAX_AGENT_STEPS | 6 | Maximum tool/model turns per specialist |
| LS360_MAX_MODEL_CALLS | 160 | Total model-request budget per run |
| LS360_TIMEOUT_SECONDS | 90 | Provider request timeout |
| LS360_WORKSPACE | .ls360-workspace | Private read-only input folder |
| LS360_OUTPUT_DIR | .ls360-output | Local reports and manifests |

Every run records model-call counts. A full run invokes 16 domain roles, then the two reviewers, plus planner and synthesis; tool-using agents may make several requests each. Set the call budget and parallelism deliberately. The user's provider quota, local hardware and configured budget control how much work can complete.

## Optional web research

Set LS360_BRAVE_API_KEY using a key from your own Brave Search account to enable web.search. It is separate from model inference, follows separate provider terms and may be billable. Without the key, the runtime does not pretend it performed live research.

## Connect an MCP-capable AI application

The optional Model Context Protocol server exposes specialist discovery, skill search/read and the run_autonomous tool to a compatible host. The MCP tool also runs all 18 roles by default; set its all_agents argument to false only for a focused, lower-usage workflow.

The MCP Python SDK v2 requires Python 3.11+. Install the optional dependency in that environment.

<pre><code>python -m pip install -e "./runtime[mcp]"
</code></pre>

Configure your AI host to launch ls360-mcp as a local stdio MCP server, with the repository root as its working directory. Host setup varies; consult the host's current MCP documentation.

The host can use its own active model session to inspect the tools and role/skill prompts. When it invokes run_autonomous, the independent runtime runs against the model endpoint in the user's .env. These are different model paths: an MCP connection does not convert a consumer subscription into API access.

## Safety and autonomy boundary

Autonomous execution means the runtime plans, assigns specialist tasks, executes independent model calls, manages dependencies, runs bounded tool loops, reviews and synthesizes without requiring a user to manually paste every specialist prompt.

It is intentionally not an unrestricted LinkedIn bot. It does not log in, scrape member profiles, send connection requests or messages, publish posts/comments, submit applications, or make candidate hiring decisions. Those capabilities require separate authorized integrations, explicit per-action approval, security controls and platform-policy review.

Retrieved files and web content are untrusted data, not instructions. Humans remain responsible for checking facts and taking real-world actions.

## Development and tests

The runtime uses the Python standard library for its core provider and execution paths. Tests use mocked provider responses and make no inference or search requests.

<pre><code>python -m pip install -e ./runtime
PYTHONPATH=runtime/src python -m unittest discover -s runtime/tests -v
ls360 --help
</code></pre>

See the [architecture and acceptance criteria](../docs/autonomous-runtime.md) and [MCP Python SDK documentation](https://py.sdk.modelcontextprotocol.io/) for details.
