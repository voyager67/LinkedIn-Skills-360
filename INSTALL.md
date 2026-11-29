# Installation and first use

## Clone the repository

```bash
git clone https://github.com/voyager67/LinkedIn-Skills-360.git
cd LinkedIn-Skills-360
```

## Select a skill

Open [`skills/README.md`](skills/README.md), choose one workflow and paste or attach its `SKILL.md` into your AI host. Start with an example in [`examples/README.md`](examples/README.md).

## Use the orchestrator

Provide `agents/orchestrator.md` plus the relevant specialist prompt. If your host supports delegation, it may hand off to specialists. Otherwise, follow the same sequence in one conversation. This repository ships prompt specifications rather than a runtime.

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

For all 18 specialists to execute independently, add the --all-agents flag. This uses more model calls. Hosted OpenAI, Anthropic or Gemini APIs require keys from the user's own developer account and charge the user's account. A consumer chat subscription is not automatically API access.

See [runtime setup, supported endpoints, MCP integration and limitations](runtime/README.md). MCP host integration is optional and requires Python 3.11+ for the current MCP SDK v2.
