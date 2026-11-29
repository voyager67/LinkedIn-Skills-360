# Autonomous BYO-model runtime

## Goal

Make the 18 specialist roles and 141 workflows executable through a runtime that runs in the user's own environment and calls only model/search services configured by that user. The project does not proxy inference through maintainer-owned services or consume maintainer API credits.

## Architecture

<pre>
User objective + private workspace
              |
              v
      Local CLI / MCP server
              |
              v
       Planner / orchestrator
              |
       Validate task graph
              |
   +----------+----------+
   |          |          |
   v          v          v
Specialist A Specialist B Specialist N
   |          |          |
   +----- read-only tools+
              |
     Dependency execution waves
              |
              v
       Quality review
              |
              v
  Privacy & fairness review
              |
              v
        Final synthesis
              |
              v
   Local report + run manifest

  User-configured model endpoint <-> Runtime
  Optional user-owned web search <-> Tools
</pre>

## Components

- Registry: discovers specialist prompts and skill workflows from the repository and validates the expected specialist count.
- Provider adapter: sends model requests to Ollama, OpenAI, Anthropic, Gemini or an authorized OpenAI-compatible endpoint using credentials supplied in the user's environment.
- Planner: reads the orchestrator instructions and emits a JSON task graph with exact agent/skill identifiers and dependencies.
- Execution engine: validates the graph, dispatches ready tasks concurrently up to the configured cap, and passes prerequisite outputs to dependent tasks.
- Agent loop: each specialist receives its own role prompt, selected skill text, bounded context and a restricted tool set.
- Tools: skill search/read, read-only project reference reads limited to docs/, templates/ and examples/, and read-only user-workspace list/read/search. Optional Brave LLM Context search is available only with a user-owned key.
- Review: separate Quality Reviewer and Privacy & Fairness Reviewer calls inspect the aggregate result before synthesis.
- Artifacts: reports and run manifests are written locally.
- MCP interface: optional Model Context Protocol server exposes role/skill discovery plus a run_autonomous tool to compatible AI hosts. The MCP host is the LLM application; the MCP server exposes tools and does not itself provide a model.

## Execution semantics

All 18 specialist roles are executable by the provider interface. The planner normally chooses the smallest useful team; this avoids spending 18 independent specialist calls on a simple task. The explicit all-agents mode runs all 18 specialist roles independently. Parallel execution is used for independent tasks; dependent tasks run in subsequent waves.

The runtime runs specialist prompts as separate requests to the configured model provider. It is not a swarm of separate model weights or separate provider accounts. Each specialist has an isolated role prompt and task context; calls may use the same underlying model or endpoint.

## Full-team execution and review ordering

In normal mode, the planner chooses only domain specialists. The runtime always runs Quality Reviewer and Privacy & Fairness Reviewer after those specialists complete, so neither reviewer can accidentally inspect an empty or partial work set.

In explicit all-agents mode, the runtime schedules every role exactly once:
1. The 16 non-reviewer specialists execute as separate agent tasks. Independent work runs concurrently; dependent work waits for its prerequisites.
2. Privacy & Fairness Reviewer runs after all 16 domain-specialist tasks finish and receives their result set.
3. Quality Reviewer runs after the privacy review and receives both the domain-specialist results and privacy findings.
4. The final synthesis combines all 18 specialist outputs. Successful review-agent results are reused; the runtime does not call the reviewers a second time. If a reviewer task is skipped or fails, a bounded fallback review call is attempted and the failure is recorded.

A failed domain specialist is recorded. Its dependent tasks are skipped rather than receiving a fabricated successful result; independent tasks continue. Reviewer fallbacks still run where the model-call budget permits.

## BYO-model and billing boundary

- Local Ollama: no inference API charge for local inference; users supply hardware, electricity and model downloads.
- Hosted APIs: requests use the user's API key and provider account; provider billing and rate limits apply directly to the user.
- OpenAI-compatible endpoints: the user is responsible for entitlement, terms and endpoint costs.
- Consumer chat subscriptions are not converted into API access. The runtime does not automate web sessions or reuse browser cookies.
- Brave Search is an optional separate user-owned service and may incur its own usage charges.
- The project does not run a central inference server, relay user prompts through maintainer-owned credentials, collect user model keys or charge inference through the repository owner.

## Host interoperability

The standalone CLI works without an AI host integration. Optional MCP support exposes tools for compatible hosts to discover specialists/skills or request an autonomous run. MCP hosts choose how and when to invoke tools. Host support and configuration vary; an MCP server does not make every chat subscription a programmable model API.

The MCP Python SDK v2 requires Python 3.11+. The core CLI/runtime supports Python 3.10+.

## Safety model

Autonomy is intentionally bounded to planning, specialist execution, configured read tools, optional research and report generation. It does not perform LinkedIn account actions, scrape member data, send outreach, publish content, submit applications or automate candidate selection. Write-capable integrations would require separate authorized APIs, explicit human approvals, scoped permissions, audit logs, and platform-policy review.

- Repository reference reads are confined to docs/, templates/ and examples/; arbitrary source/config files and hidden/secret paths are not exposed.
- Workspace paths are confined to the configured directory.
- Common secret paths and hidden files are blocked.
- Workspace tools are read-only.
- Retrieved files and web content are treated as untrusted data.
- Model-call budgets, per-agent step limits and concurrency are configurable.
- Users remain responsible for verifying claims and approving real-world actions.

## Acceptance criteria

- All 18 specialist role prompts are discovered and callable.
- All repository skills are discoverable and loadable by exact identifier.
- Unknown agent/skill IDs, malformed plans, invalid dependencies and dependency cycles are rejected.
- Independent tasks execute concurrently; dependent tasks wait for prerequisites.
- Every specialist has a bounded tool loop.
- The runtime can read user-selected text documents only from its workspace.
- Quality and privacy/fairness review run before final synthesis.
- Reports and machine-readable run manifests are saved locally.
- Provider adapters are verified with mocked HTTP responses, without real keys or inference spend in unit tests.
- CI runs offline runtime tests.
- Live model quality and host compatibility are measured separately from repository structural checks.

## Known limitations of this first runtime slice

The provider interface uses text-based JSON action routing for portability. Model reliability varies, and native tool-calling/structured-output adapters may improve robustness. The initial implementation has local workspace and optional web-search tools; it does not provide browser control, persistent long-term memory, resumable workflows, approval queues, a graphical interface, or LinkedIn account integrations. Cross-model benchmark results have not yet been established.

## Next engineering milestones

1. Verify live runs on each provider using test accounts and deliberately small model budgets.
2. Validate MCP discovery and end-to-end invocation with multiple real hosts.
3. Add provider-native tool calling and structured JSON response modes where available.
4. Add resumable run history and secure local memory with explicit user controls.
5. Add an approval queue for any future externally consequential integration.
6. Build reproducible cross-model evaluations and publish both successes and failure cases.
7. Package the CLI and provide a desktop/user interface after runtime reliability is established.
