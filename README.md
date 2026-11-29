<div align="center">

# LinkedIn Skills 360

### One AI toolkit. Every LinkedIn workflow.

<p><em>Open, model-agnostic skill ecosystem for careers, creators, sales, recruiting and hiring.</em></p>

[![MIT License](https://img.shields.io/badge/License-MIT-60a5fa.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/format-SKILL.md-8b5cf6.svg)](https://agentskills.io/)
[![Model Agnostic](https://img.shields.io/badge/models-Claude%20%7C%20ChatGPT%20%7C%20Gemini%20%7C%20Local-06b6d4.svg)](adapters/README.md)
[![Human Approved](https://img.shields.io/badge/actions-human--approved-10b981.svg)](docs/privacy-and-safety.md)
[![GitHub Pages](https://img.shields.io/badge/site-live-10b981.svg)](https://voyager67.github.io/LinkedIn-Skills-360/)

**141 focused skills · 18 specialist agents · 1 orchestrator · 18 example prompts · 32 reusable templates**

**[Explore the live site](https://voyager67.github.io/LinkedIn-Skills-360/) · [Browse skills](skills/README.md) · [Meet the agents](agents/orchestrator.md) · [Get started](INSTALL.md)**

</div>

![LinkedIn Skills 360 — AI professional workflow ecosystem](site/assets/social-preview.jpg)

> **Profile. Discover. Apply. Connect. Create. Sell. Recruit. Hire. Grow.**

LinkedIn is more than a profile and a feed. It is a professional identity, a job-search surface, a relationship network, a publishing channel, a company presence, a sales workspace and a recruiting pipeline. The work around it is scattered across dozens of repetitive tasks.

**LinkedIn Skills 360 turns those tasks into a reusable, model-agnostic skill ecosystem.** Bring your AI model, choose the workflow, provide real context and evidence, and get a structured plan, credible draft, review checklist or decision-support artifact.

![Animated LinkedIn Skills 360 workflow ecosystem](site/assets/ecosystem-activation.gif)

*Original illustrative GIF artwork. This is not a product screenshot or an official LinkedIn asset.*

## The ecosystem at a glance

| | Included |
|---|---:|
| Focused `SKILL.md` workflows | **141** |
| Specialist agent prompts | **18** |
| Orchestrator | **1** |
| Reusable templates | **32** |
| Example prompts | **18** |
| Local runtime | **Python 3.10+ (optional)** |
| MCP host integration | **Python 3.11+ (optional)** |
| Required model provider | **None** |

Counts are derived from repository contents. They describe the library, not adoption, benchmark performance or employment outcomes.

## What can you do with it?

| Domain | Workflows |
|---|---|
| **Profile & reputation** | Headline, About, experience, SEO keywords, recommendations, portfolio and privacy reviews |
| **Jobs & career operations** | Job discovery, Boolean search, alerts, role-fit analysis, applications, internships, offers and career growth |
| **Networking & outreach** | Referrals, alumni, informational interviews, recruiter messages, mentoring and follow-ups |
| **Interviews & offers** | Company research, interview briefs, STAR stories, compensation research and negotiation |
| **Content & community** | Posts, comments, newsletters, articles, carousels, events, groups and executive voice |
| **Company presence** | Company Pages, employer brand, Page analytics and employee advocacy |
| **Paid campaigns** | Campaign Manager, audience review, Lead Gen Forms, creative briefs and measurement |
| **Sales & partnerships** | Sales Navigator, account intelligence, social selling, prospecting and discovery |
| **Recruiting & hiring** | Role intake, sourcing, talent maps, candidate experience, structured interviews and onboarding |
| **Learning & development** | LinkedIn Learning pathways, competency mapping and L&D program design |

**Every skill** has activation triggers, required inputs, a step-by-step workflow, output format, example prompt, edge cases and quality/safety checks. Browse the [complete skill index](skills/README.md) or the interactive [website catalogue](https://voyager67.github.io/LinkedIn-Skills-360/skills/).

## Meet the multi-agent team

The orchestrator runs all 16 domain specialists as independent agents by default, then performs separate privacy/fairness and quality reviews. Focused mode is an explicit lower-usage option.

```mermaid
flowchart TD
  U[User goal + evidence] --> O[Orchestrator]
  O --> P[Profile Optimizer]
  O --> J[Job Hunter]
  O --> C[Career Growth / Transition]
  O --> W[Outreach Writer]
  O --> I[Interview Coach]
  O --> M[Content & Community]
  O --> S[Sales Development]
  O --> A[LinkedIn Ads Strategist]
  O --> R[Recruiter Operations]
  O --> H[Hiring Process Designer]
  O --> X[Candidate Experience]
  O --> D[Research Analyst]
  P --> Q[Quality Reviewer]
  J --> Q
  W --> Q
  I --> Q
  M --> Q
  S --> Q
  A --> Q
  R --> Q
  H --> Q
  X --> Q
  D --> Q
  Q --> F[Privacy & Fairness Review]
  F --> V[Human-reviewed output]
```

The 18 specialist role prompts cover profile optimization, job search, outreach, interviews, recruiting, content, career transition, research, quality, privacy/fairness, sales, company pages, ads, creator/community, candidate experience, recruiter operations and hiring-process design. See the [agent directory](agents/) and [handoff protocol](docs/agent-protocol.md).

**Execution model:** the 18 Markdown role files are executable specialists, not just prompt examples. By default, the standalone runtime invokes all 16 domain roles as separate model calls, runs independent tasks concurrently, then executes privacy/fairness and quality reviewers in sequence before synthesis. Native host packs provide the same 18-role workflow inside supported signed-in AI hosts. The project calls only the user's own model account or local model; see [Autonomous Runtime](runtime/README.md).

## Built for every professional path

- **Students & freshers:** turn coursework and projects into truthful evidence, find internships, build portfolios and connect with alumni.
- **Job seekers:** search strategically, compare requirements, tailor application materials, track progress and prepare for interviews.
- **Working professionals:** strengthen professional presence, grow relationships, plan promotions and navigate internal mobility.
- **Career switchers & returners:** map transferable skills, tell career-break stories and build proof for a new direction.
- **Creators & founders:** plan content, newsletters, events, communities and a credible company presence.
- **Freelancers & sales teams:** research accounts, explain services, qualify leads and create useful partnerships.
- **Recruiters & talent teams:** structure role intake, sourcing, candidate communications, interviewing and funnel reviews.
- **Hiring managers:** define job-related competencies, consistent interview plans, work samples and evidence-based debriefs.

Explore the [website use-case pages](https://voyager67.github.io/LinkedIn-Skills-360/use-cases/).

## 60-second quick start

### 1. Clone the repository

```bash
git clone https://github.com/voyager67/LinkedIn-Skills-360.git
cd LinkedIn-Skills-360
```

### 2. Choose one workflow

Open [`skills/README.md`](skills/README.md) and select a task-specific `SKILL.md`, for example:

```text
skills/job-fit-analyzer/SKILL.md
skills/headline-about-optimizer/SKILL.md
skills/sales-navigator-query-planner/SKILL.md
skills/interview-plan-and-panel-designer/SKILL.md
```

### 3. Give it to your AI

Attach or paste the selected skill into Claude, ChatGPT, Gemini, Codex or a local LLM. Example:

> Use the `job-fit-analyzer` workflow. Compare this job description with my redacted resume. Map every requirement to demonstrated, adjacent, missing or unknown evidence. Do not invent experience or call the result an ATS score.

### 4. Review before acting

Check facts, assumptions and sources. You decide whether to update a profile, send a message, publish a post, apply for a job or make a hiring decision.

See [`INSTALL.md`](INSTALL.md) and [`adapters/`](adapters/README.md) for host guidance.

## Run the autonomous multi-agent runtime

For full orchestration, install the optional local runtime from the repository root. It runs on your machine and uses a model endpoint you configure.

<pre><code>python -m venv .venv
# Activate the environment, then:
python -m pip install -e ./runtime
cp runtime/.env.example .env
ls360 doctor
ls360 run --goal "Build a job-search plan using my redacted resume in .ls360-workspace/"
</code></pre>

Choose local Ollama for local inference without a model API charge, or configure your own hosted API key and pay the provider directly. The project does not proxy inference through maintainer-owned credits. Consumer chat subscriptions are not automatically API access. Optional MCP support exposes discovery and autonomous-run tools to compatible AI hosts. See [runtime setup, costs and limitations](runtime/README.md).

All 18 specialist roles execute independently by default: 16 domain agents, then privacy/fairness review, then quality review. This uses substantially more of the user's model allowance than a single response. Add `--focused-agents` to the local CLI, or explicitly request focused mode in a native host, only when you prefer fewer agents. Autonomous execution produces drafts, research and plans, not unauthorized LinkedIn account actions.

## Use your own AI subscription with native agents

The native installer deploys the canonical **18 specialist agents and all 141 skills** into Codex CLI, Claude Code and Google Antigravity CLI. A separate [ChatGPT Work adapter](adapters/chatgpt-work.md) uses Work's built-in subagents. In each supported host, the coordinator invokes all 16 domain specialists independently, then the two reviewers; the host runs them under the user's signed-in account and enforces its own usage limits.

From the repository root:

<pre><code>python scripts/install_native_agents.py --all
</code></pre>

Then start the AI tool and use the LinkedIn Skills 360 coordinator. The native installer preserves existing files by default. Use `--force` only when intentionally replacing generated files.

- **Codex CLI:** 18 agents in `.codex/agents/`; 141 skills plus the coordinator skill in `.agents/skills/`; native parallelism set to 8 concurrent threads unless the user already configured a different value.
- **Claude Code:** 18 subagents in `.claude/agents/`; 141 skills plus `/linkedin-skills-360` in `.claude/skills/`.
- **Google Antigravity CLI:** 18 subagents plus the primary coordinator in `.agents/agents/`; 141 skills plus the coordinator skill in `.agents/skills/`.

No maintainer API key or hosted inference service is used. The user's own subscription quotas and usage limits apply; an 18-agent run uses materially more allowance than a single-model response. Ordinary chat interfaces without native delegation cannot execute independent agents just by receiving a repository URL. The standalone runtime supports local Ollama or user-owned API endpoints; it does not convert consumer subscriptions into API access.

See [native host installation and subscription billing notes](docs/native-hosts.md), [ChatGPT Work setup](adapters/chatgpt-work.md), and the [18-agent native execution smoke test](docs/native-host-smoke-test.md). A passing CI run validates code and generated host files; only a real signed-in host run verifies live delegation.
## Quality, privacy and trust

- **Evidence before adjectives:** never invent achievements, numbers, credentials, employment history or candidate qualifications.
- **Human-controlled actions:** no auto-posting, auto-messaging, connection automation, application submission, bulk outreach or external account changes.
- **No scraping:** use material the user is permitted to provide; do not scrape profiles or automate LinkedIn interactions.
- **Privacy by default:** use minimum necessary information and keep private trackers, resumes and candidate records out of the repository.
- **Fair hiring:** use consistent, job-related, observable criteria. Do not infer protected characteristics or automate selection/rejection.
- **Honest research:** separate facts, assumptions, interpretation and unknowns; cite dated sources when research is performed.

Read [`docs/privacy-and-safety.md`](docs/privacy-and-safety.md). This is an independent community project, not affiliated with or endorsed by LinkedIn or Microsoft. LinkedIn is a trademark of its respective owner. Verify current platform policies and product availability before acting.

## Run the repository checks

Requires Python 3.10+; no third-party packages are required for the checks.

```bash
python scripts/validate_repo.py
python -m unittest discover -s tests -v
```

These validate file structure, metadata, catalogue coverage and test cases. They do not prove model quality, platform compliance or hiring outcomes. See [`docs/evaluation.md`](docs/evaluation.md).

## Dedicated GitHub Pages site

The Jekyll-built static site is deployed at **[voyager67.github.io/LinkedIn-Skills-360](https://voyager67.github.io/LinkedIn-Skills-360/)**. It includes a landing page, searchable skill catalogue, agent directory, audience use cases and documentation hub. The Pages workflow publishes only `site/`; see [`docs/deployment.md`](docs/deployment.md) for deployment, visibility and verification guidance.

## Help improve the ecosystem

If a workflow helps you communicate your real experience, navigate a job search or improve a hiring process, **star the repository** and tell us which workflow you used. Contributions that improve accuracy, accessibility, privacy and usefulness matter more than increasing the file count. Start with [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

MIT. See [`LICENSE`](LICENSE).