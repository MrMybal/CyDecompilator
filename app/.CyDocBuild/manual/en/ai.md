---
id: ai
title: AI assistance and autonomous workflows
description: Configure an assistant and give an autonomous workflow a precise, testable objective.
section: AI and automation
order: 13
revision: 4
---

Open [AI assistant settings](doc:ai) to configure a supported signed-in CLI or HTTP provider, model and limits. A CLI connection uses its existing account; an HTTP provider may require its own key and billing. Keys belong in the application's credential mechanism, never source files, scenario JSON, screenshots or job parameters. Local providers still need their own running service/model.

## Choose an interaction mode {#choose-an-interaction-mode}

| Mode | Use |
|---|---|
| Application assistant | General conversation using the native SDK, even without a selected project |
| Autonomous workflow | Investigate, reconstruct, patch or port/test through tool operations |
| Conversation | Ask about a program; review tool use and the answer |
| Function | Explain, suggest names or convert the selected function |

The Workspace side panel and dedicated [AI page](doc:ai) expose these modes. Select a project/function before a focused action. Conversion produces editable source with a separate compiler-check state; it does not by itself patch the executable.

```diagram
{"type":"flow","title":"An autonomous task still needs proof","description":"Follow the agent’s checkpoints to see what it has inspected, changed and verified.","nodes":[{"id":"step-0","label":"1. Define the task","x":20,"y":20,"width":320},{"id":"step-1","label":"2. Inspect evidence","x":370,"y":20,"width":320},{"id":"step-2","label":"3. Plan bounded work","x":720,"y":20,"width":320},{"id":"step-3","label":"4. Back up and edit","x":720,"y":135,"width":320},{"id":"step-4","label":"5. Build and verify","x":370,"y":135,"width":320},{"id":"step-5","label":"6. Report or resume","x":20,"y":135,"width":320}],"edges":[{"from":"step-0","to":"step-1"},{"from":"step-1","to":"step-2"},{"from":"step-2","to":"step-3"},{"from":"step-3","to":"step-4"},{"from":"step-4","to":"step-5"}]}
```

1. **Define the task** — Specify scope and expected behavior.
2. **Inspect evidence** — Discover tools and prerequisites.
3. **Plan bounded work** — Keep steps and retries finite.
4. **Back up and edit** — Check source revisions and history.
5. **Build and verify** — Require actual recorded results.
6. **Report or resume** — Retain checkpoints and unknowns.


## Give a testable task {#give-a-testable-task}

Describe the target, intended change, permitted source scope, required output and a concrete acceptance scenario. For example: explain a selected export routine, reconstruct its project, change the output format, build it and compare a specified input/output case. Configure bounded tool steps, repair attempts and token limits rather than asking for unlimited retries.

The agent discovers Runtime operations, records checkpoints, creates source-history backups and inspects errors. Saved source buffers are protected while it changes the project. Progress and resumable status are available through the agent status operation. Provider failures, cancellation, missing tools and stale source revisions can interrupt the run; inspect the last checkpoint before resuming.

## Verify the result {#verify-the-result}

Read changes, compilation output, source commits, modified-copy receipts and recorded scenarios. Completion of a workflow requires its validation evidence, not just a confident response. A successful model request is distinct from a successful build, test or equivalent application. No AI provider can recover missing encrypted bytes or guarantee every game/application will rebuild.

For external clients, see [MCP / CLI](doc:automation). For automatic repair behavior, see [reconstruction](doc:reconstruction); for function changes, see [replacement](doc:patching).

## Sessions and attachments {#sessions-and-attachments}

The **Application assistant** uses CyMCPSDK Conversation and the same business registry as CLI/MCP. Text arrives progressively; Cancel interrupts an active turn. **Refresh conversations** and **Restore conversation** reopen an exact saved session owned by your application identity. Histories retain tool exchanges and survive a restart. Existing project conversations remain available; explicit continuation creates an SDK checkpoint without deleting the old file.

**Attach files** chooses local files up to 8 MiB each. Supported image/audio/file types depend on the provider and actual transport; unsupported content produces an error. For API providers, the configurable context window projects a smaller request while keeping the full local history, system instructions, active turn and complete tool exchanges. CLI agents keep their native context management. Summarization is optional and no hidden summary request is sent.

Codex receives native dynamic tools. Supported HTTP/Ollama transports use the SDK tool exchange. Claude Code receives an authenticated local MCP delegation limited to this conversation; its own shell/file actions remain disabled. Other CLI/ACP profiles support function assistance but need an explicit MCP path before business chat can use them. Detecting a CLI is distinct from a working account and a successful model response.

## Permissions and external tools {#permissions-and-external-tools}

**Allow application changes** permits business mutations within your client rights. Credentials, application updates and destructive actions are excluded from chat; source revisions, original-binary preservation and existing Git backups still apply. A selected-project chat cannot name another project ID.

In **AI assistant settings → CyMCPSDK options and external tools**, choose independent optimizations and user-configured external MCP servers. Only tools explicitly named in `allowedTools` are available. Secrets stay in the vault. `remote_tools`, `remote_call` and `remote_resources` discover/call approved tools, read their referenced resources and expose compatible notification metadata. A remote business error remains an error. Expired result references never cause a mutation to be repeated. See [MCP and CLI](doc:automation) for transports and examples.
