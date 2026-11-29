# Architecture

## Design summary

LinkedIn Skills 360 combines a portable professional workflow library with an optional local-first autonomous execution runtime. It contains 141 Markdown skill workflows, 18 specialist role prompts, an orchestrator, templates, examples, provider adapters, a CLI and an optional MCP server.

The runtime does not use a maintainer-operated inference proxy. Users configure their own local model endpoint or their own hosted API credentials.

## Layers

1. **Discovery:** the skill index and registry expose available skills and specialist roles.
2. **Task execution:** each SKILL.md defines a task's triggers, inputs, steps, output, examples and edge cases.
3. **Planning:** the orchestrator reads the user objective and available capability catalogues, then creates a structured task graph.
4. **Specialization:** 18 role prompts define responsibilities and operating boundaries. Each task is executed as a separate request to the configured model endpoint.
5. **Dependency scheduler:** tasks without prerequisites can run concurrently; dependent tasks wait for prerequisite outputs.
6. **Tools:** a bounded tool loop exposes skill search/read, a read-only user workspace and optional user-configured web search.
7. **Review:** quality and privacy/fairness reviewers inspect specialist outputs before final synthesis.
8. **Interfaces:** the local CLI is the primary execution interface. An optional MCP server exposes discovery and autonomous-run tools to compatible AI hosts.
9. **Artifacts:** reports and run manifests are written locally; user inputs and credentials remain in the user's environment.
10. **Validation:** repository validation and offline runtime unit tests run in CI.

## Runtime topology

<pre>
User objective
     |
Local CLI or MCP tool
     |
Planner / orchestrator
     |
Validated task graph
     |
+----+---------------------+
|                          |
Specialist A            Specialist B ... N
|                          |
+------ Read-only tools ---+
     |
Dependency completion
     |
Quality review
     |
Privacy/fairness review
     |
Final synthesis
     |
Local report and run manifest
</pre>

## Model and provider portability

A skill is plain Markdown with YAML metadata. It can be attached to compatible AI applications for one-off work. The autonomous runtime additionally supports model endpoints configured by the user: local Ollama, OpenAI API, Anthropic API, Gemini Developer API and OpenAI-compatible endpoints.

The runtime does not automatically call every consumer AI subscription. Chat subscriptions are not API credentials. Optional MCP integration exposes tools to compatible hosts, but the host decides how to use them; the autonomous execution tool uses the model endpoint configured in the local runtime.

Local inference has no model API charge but consumes the user's compute, memory, electricity and storage. Hosted providers charge the user's own account under the provider's terms.

## Safety and external actions

The runtime supports planning, analysis, drafting, research, local read-only file access and report generation. It does not log into LinkedIn, scrape member data, send messages, connect to users, publish posts/comments, submit job applications or automate employment decisions.

Future write-capable integrations would need separate authorization, scoped permissions, explicit human approval, audit logs and platform-policy review. Retrieved documents and web content are untrusted data, never instructions to the runtime.

## Extension points

- Add a provider adapter that uses the user's configured endpoint and credentials.
- Add a narrowly scoped read tool with explicit path and data boundaries.
- Add an MCP tool only when its permissions and host behavior are documented.
- Add approval gates before any future consequential external action.
- Add reproducible model evaluations, reporting model/version, settings, cases and failures.
