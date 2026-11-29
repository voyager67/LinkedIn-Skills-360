# ChatGPT

The most portable approach is to paste or attach the chosen `SKILL.md` in a conversation, then provide the inputs requested by that skill. You can also keep frequently used workflows in a supported project or instruction surface available in your ChatGPT workspace.

For a multi-step task, provide `agents/orchestrator.md` plus the primary specialist prompt. If the environment does not provide separate agent delegation, ask the model to follow the routing steps sequentially.

Do not assume that sharing a GitHub repository URL installs the skills or makes them persistently available. Avoid uploading full resumes or candidate records when a redacted excerpt is sufficient.


## Full multi-agent execution in ChatGPT Work

For an eligible account, use [ChatGPT Work](chatgpt-work.md) to run all 18 specialists as native subagents under the signed-in ChatGPT account. This is distinct from ordinary ChatGPT chat and from the local runtime's API-key configuration.

## Autonomous local runtime

For execution beyond prompt-only sequential coordination, install the local runtime described in [runtime setup](../runtime/README.md). It can also expose tools through its optional MCP server when the ChatGPT application/client being used supports local MCP server configuration.

MCP host support depends on the specific ChatGPT product, client and account features. Do not assume that every ChatGPT plan or mobile app can connect to local MCP servers. The runtime's run_autonomous tool calls the model endpoint configured in the user's local .env; it does not convert a ChatGPT subscription into API access.
