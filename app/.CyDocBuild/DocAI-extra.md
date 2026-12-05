## CyDecompilator agent entry points

Use the application's MCP server (`app/tool.py mcp`) and its installed operation
schemas. Discover each operation before submitting parameters. A returned job ID
is not a completed result: wait for the terminal job state and inspect outputs.
Use revision guards for source writes and retain project/plan/receipt identities.
Never infer behavioral equivalence from a successful build or a model answer.

The full agent skill is shipped in `app/skills/cydecompilator/SKILL.md`; its
`references/` directory explains analysis, reconstruction, patching, debugging and
task completion. Those instructions are deliberately outside the human reader.
The human manual is `Documentation.html`; the native help adapter is
`app/documentation.py`. English is the default, French is fully translated.

Installation-specific paths, user projects and credentials do not belong in this
sidecar. The operation contracts below are declarative API data, not permission
to execute an operation or install a component.

## Native SDK discovery

The runtime uses CyMCPSDK 0.8.0, source revision 721df76c33e49d7d7b05bb55dc388e2b2207184b. Full discovery retains op_<operation> asynchronous jobs and adds direct business tools. Compact discovery exposes cy_tools_search, cy_tools_describe and cy_tools_call; complete schemas remain accessible. Native resources and chunk reads preserve private large results. Expiration must never cause an action to be repeated; use durable job results through cy_read_result. For an open GUI use its loopback /mcp endpoint (Free by default, address only; explicit controlled/token profiles are preserved) rather than starting another scheduler on the same database. The existing listener publishes public identity only at /.well-known/cymcp, without authentication even in protected profiles. CyMCPHub owns port scanning and verifies this identity with probe_local_mcp; authentication still protects the MCP operations of token profiles. The CLI preserves its commands and supports --connect for /v1. SDK business chat, external allowlists and independent options are documented in the human automation/AI chapters.


## External CLI agents

An external AI can use CyDecompilatorCLI.exe --auto directly, without MCP or a model configured inside the app. SDK describe/invoke and jsonl call the native dispatch_app registry. Preserve existing authorization and complete the requested business workflow autonomously. Read app/skills/cydecompilator/references/cli.md for native JSONL, stable ownership, job controls and process lifetime. Never replace a wait timeout with a mutation replay.


## Deferred tools in 0.8.0

Use cy_tools_search({view:"categories"}) for category counts, then search with
category/query and load only selected schemas through cy_tools_describe.
Compact names preserve the original identifier behind a category prefix:
project.open_file, workspace.workspace_read, runtime.cy_get_job. Full discovery
and the direct CLI keep their historical names. Every operation stays accessible.

cy_tools_call accepts grep:{text,ignore_case,limit,context_lines}. Continue on the
returned resource.uri through cy_resources_grep with identical options and the
nextCursor; never rerun the command to page its result. Grep is native Core code
and does not require ripgrep. SDK temporary resources remain private and bounded.

Optional codeMode adds cy_tools_execute({code,input}) with embedded JavaScript:
chain await tools.call calls, then return useful data. No Node, shell, filesystem
or network capability is implicit. Prior mutations survive script failure.
Codex uses dynamic tools, supported APIs use the gateway and Claude uses native
MCP. Other external CLIs require their own supported native MCP configuration.

Optional documentation enables cy_tools_search({view:"documentation"}). Read
cydec://documentation/ai or cydec://documentation/manual explicitly with
cy_resources_read/grep and follow bounded chunks. Index links alone are never
downloaded. The manual's CyDoc reader link retains its route and language.
See Docs/SDK080.md for host configuration and build variants.


CyDecompilator 1.5.8 enables Code Mode and the on-demand documentation index by default. Explicit host opt-outs remain supported; document bodies are still loaded only by an authorized resource read.
