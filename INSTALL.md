# Installation and first use

## Clone the repository

```bash
git clone https://github.com/voyager67/LinkedIn-Skills-360.git
cd LinkedIn-Skills-360
```

## Select a skill

Open [`skills/README.md`](skills/README.md), choose one workflow and paste or attach its `SKILL.md` into your AI host. Start with an example in [`examples/README.md`](examples/README.md).

## Use the orchestrator

Choose the execution route that matches your AI environment: install native agent packs for subscription-backed subagents, or install the local BYO-model runtime for Ollama/your own model endpoint. The 18 canonical role prompts remain the source of truth.

## Use the project website

The static website source is in `site/`. To publish it, enable GitHub Pages with **GitHub Actions** as the deployment source. The workflow publishes only `site/`. See [`docs/deployment.md`](docs/deployment.md) for the exact deployment and verification process.

## Validate locally

```bash
python scripts/validate_repo.py
python -m unittest discover -s tests -v
node --check site/assets/site.js
```

## Privacy

Redact personal contact details, account IDs, addresses and candidate identifiers. Never provide LinkedIn passwords, cookies, session tokens or one-time codes. Keep filled trackers, resumes and candidate notes in a private workspace; do not commit them to this repository. Review [`docs/privacy-and-safety.md`](docs/privacy-and-safety.md).

## Install native subscription-backed agents

To install all 18 independently addressable specialist roles, the coordinator, and all 141 native skill folders into Codex CLI, Claude Code and Google Antigravity CLI, run:

<pre><code>python scripts/install_native_agents.py --all
</code></pre>

Then start the host and select/use its LinkedIn Skills 360 coordinator. The native host runs subagents under the user's signed-in model account and plan allowance; no maintainer API key is used. See [host-specific setup, plan limits and exact commands](docs/native-hosts.md). Verify the installed pack with the [native 18-agent smoke test](docs/native-host-smoke-test.md).

## Run the autonomous runtime

The optional runtime executes the specialist roles as separate model calls, handles task dependencies, runs independent specialists concurrently, and performs final reviews. It does not require a maintainer-owned API key.

From the repository root, use Python 3.10+:

<pre><code>python -m venv .venv
# Activate .venv, then:
python -m pip install -e ./runtime
cp runtime/.env.example .env
</code></pre>

For local inference, install and start Ollama, pull a model, and set LS360_PROVIDER=ollama, LS360_MODEL to the pulled model name and LS360_BASE_URL=http://127.0.0.1:11434 in .env. No model API key is needed for local inference.

Then run:

<pre><code>ls360 doctor
ls360 run --goal "Create a job-search plan using my redacted resume in .ls360-workspace/"
</code></pre>

The default run invokes all 18 roles independently. Add `--focused-agents` only when you explicitly prefer a smaller 1–6-agent domain team; this uses fewer model calls. Hosted OpenAI, Anthropic or Gemini APIs require keys from the user's own developer account and charge the user's account. A consumer chat subscription is not automatically API access; use the native subscription-backed host routes for Codex CLI, Claude Code, Antigravity CLI or eligible ChatGPT Work.

See [runtime setup, supported endpoints, MCP integration and limitations](runtime/README.md). MCP host integration is optional and requires Python 3.11+ for the current MCP SDK v2.
