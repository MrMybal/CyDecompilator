# Documentation integration notes for coding assistants

This file is for assistants working on the application's documentation. The human manual opens through Documentation.html. Do not import this file into its content, navigation or search index.

```json
{
  "application": "CyDecompilator",
  "version": "1.5.8",
  "entry": "Documentation.html",
  "manifest": "DocData/manifest.json",
  "defaultLocale": "en",
  "publishedLocales": [
    "en",
    "fr"
  ],
  "modules": [
    "image"
  ]
}
```

## Human reader first

Write the manual for people using the application: clear tasks, useful examples, readable media captions and accessible controls. Preserve the application's own terminology and logo. Show complete labels in tooltips when space requires truncation.

Keep documentation build instructions, AI instructions, migration inventories, audit results and verification history outside the human manual. Store assistant guidance in this DocAI.md sidecar, and keep private working records in the source repository. Mark existing internal Markdown with audience: internal or audience: ai to exclude it from an export.

## Languages

English is the source/default language; a complete French translation is mandatory. Keep the same page IDs and explicit anchors across translations. Translate prose, titles, descriptions, captions, annotations and media explanations; code and API identifiers retain their proper spelling. Do not copy original-language prose into another locale, use placeholders, or declare a partially translated manual complete.

The build fails before publishing when English or French has missing/empty pages or explicitly outdated sourceRevision values. Additional incomplete locales are withheld. This structural check cannot judge translation quality: read the translations before publishing. Do not restore a mixed-language fallback banner or expose incomplete languages in the selector.

## Files and integration

Ship Documentation.html, this DocAI.md, and the complete DocData directory together. The HTML is the reader itself; all runtime scripts, media, styles, notices, manifests and optional version exports are inside DocData. Open the HTML through file:// with no web server, runtime CDN or remote font.

Source Markdown, asset inputs, tooling and the build configuration belong in App/.CyDocBuild/. The CLI looks for .CyDocBuild/cydoc.config.json by default; its output is the sibling App/Documentation/. Edit those inputs and rebuild. Do not edit generated data.js or manifest.json by hand. Authored media and logos use logical assets/ paths; do not prepend DocData in the source content. Custom readers use context.assetUrl for display and retain logical paths for binary providers and annotation identities.

Review documentation against the application's current UI, behavior and public APIs, then correct obsolete descriptions. Organize topics and subpages as a tree. Public function APIs, signatures, includes, imports and modules may be documented; never publish raw source listings or implementation bodies. apiIndex creates API-only references; the legacy sourceIndex option does not restore source browsing. Keep source trees outside the manual's assets.

Select only useful optional modules. A gallery also needs each item's reader; only mesh requires Three.js. Keep image enlargement inside the documentation window and preserve keyboard, touch and Escape controls.

Use Documentation.html#/LOCALE/PAGE/ANCHOR for contextual help, with correctly encoded stable IDs. Preserve existing deep links or add validated aliases. Legacy index.html files may remain solely as compatibility redirects. Test the exported manual and the application's help entry on the target platform; report only checks actually performed.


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


## Installed operation contracts

```json
[
  {
    "id": "unreal_rules",
    "name": "Unreal reconstruction rules",
    "description": "Read bundled reconstruction rules, validation requirements and campaign profiles from the Halo CEA Unreal prototype. Read-only knowledge integration; does not import assets, build or convert a game.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "profile": {
          "type": "string",
          "description": "Reconstruction knowledge profile.",
          "enum": [
            "generic",
            "halo-cea-x360"
          ],
          "default": "halo-cea-x360"
        },
        "category": {
          "type": "string",
          "description": "Optional category id returned by unreal_rules.",
          "default": ""
        },
        "language": {
          "type": "string",
          "description": "Guide language.",
          "enum": [
            "en",
            "fr"
          ],
          "default": "en"
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "unreal_guide",
    "name": "Unreal reconstruction guide",
    "description": "Render the same bundled rules as a portable Markdown guide, with source snapshot hashes and explicit limits. No game execution.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "profile": {
          "type": "string",
          "description": "Reconstruction knowledge profile.",
          "enum": [
            "generic",
            "halo-cea-x360"
          ],
          "default": "halo-cea-x360"
        },
        "category": {
          "type": "string",
          "description": "Optional category id returned by unreal_rules.",
          "default": ""
        },
        "language": {
          "type": "string",
          "description": "Guide language.",
          "enum": [
            "en",
            "fr"
          ],
          "default": "en"
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_open",
    "name": "Prepare Xbox game input",
    "description": "Prepare a preserved Xbox XBE/Xbox 360 XEX, extracted game folder, XDVDFS ISO or ZIP containing one ISO. Folder/disc resources are copied into a persistent game project. No emulator or game is started.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "file": {
          "type": "string",
          "description": "Absolute game file. Supply file OR directory.",
          "default": ""
        },
        "directory": {
          "type": "string",
          "description": "Absolute extracted game folder. Supply file OR directory.",
          "default": ""
        },
        "entry": {
          "type": "string",
          "description": "Relative executable path when several entries are present.",
          "default": ""
        },
        "maxBytes": {
          "type": "integer",
          "description": "Maximum input/expanded game bytes.",
          "default": 68719476736,
          "minimum": 1024,
          "maximum": 274877906944
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "xbox-import"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_info",
    "name": "Inspect Xbox game project",
    "description": "Read preserved console metadata, exact executable identity, prepared assets and native build state.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "importId": {
          "type": "string",
          "description": "Prepared input id; empty selects latest.",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_tools",
    "name": "Xbox native tool settings",
    "description": "Inspect or configure the separate ReXGlue SDK and optional locally built native GPU plugin.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "settings": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "sdkRoot": {
              "type": "string",
              "description": "Existing absolute SDK folder with bin/rexglue.exe; empty clears it."
            },
            "gpuPlugin": {
              "type": "string",
              "description": "Optional existing native GPU plugin DLL; empty clears it."
            }
          }
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "xbox-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_install",
    "name": "Install Xbox recompilation SDK",
    "description": "Install the official pinned ReXGlue 0.10.0 Windows SDK separately under runtime/engines, with SHA-256 verification.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "install",
      "xbox-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_attach",
    "name": "Attach existing Xbox native project",
    "description": "Register a local ReXGlue native project after checking its manifest, original XEX and existing build receipt. No compilation, game execution or asset copy occurs.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "directory": {
          "type": "string",
          "description": "Absolute native project folder containing its ReXGlue manifest; existing native-build.json is verified when present."
        }
      },
      "required": [
        "directory"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "xbox-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_create",
    "name": "Create native Xbox 360 project",
    "description": "Generate an editable CMake/ReXGlue project from prepared input. Exact-SHA Halo profiles are applied only to their matching executable. Original Xbox XBE native recompilation is not implemented.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "importId": {
          "type": "string",
          "description": "Prepared input id; empty selects latest.",
          "default": ""
        },
        "name": {
          "type": "string",
          "description": "Optional ASCII C++ project identifier.",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [
      "xbox-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_build",
    "name": "Compile native Xbox 360 project",
    "description": "Generate CPU C++ and build the selected native project through cancellable owned subprocesses. Compilation/link success does not establish gameplay compatibility.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "buildId": {
          "type": "string",
          "description": "Native project id; empty selects latest.",
          "default": ""
        },
        "jobs": {
          "type": "integer",
          "description": "Parallel compiler processes.",
          "default": 4,
          "minimum": 1,
          "maximum": 16
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "xbox-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_run",
    "name": "Launch native Xbox game",
    "description": "Verify original executable, compiled executable and recorded GPU plugin hashes, then run the native PC game. The Runtime owns the process tree; cancellation stops the game. No Xbox Live or emulator process.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "buildId": {
          "type": "string",
          "description": "Native project id; empty selects latest.",
          "default": ""
        },
        "coop": {
          "type": "boolean",
          "description": "Verified Halo profile: reserve keyboard/mouse for player 1 and first controller for player 2.",
          "default": false
        },
        "fullscreen": {
          "type": "boolean",
          "description": "Initial fullscreen setting; saved in-game settings may override it.",
          "default": false
        },
        "timeout": {
          "type": "integer",
          "description": "Maximum game session seconds; cancel the job to stop sooner.",
          "default": 14400,
          "minimum": 1,
          "maximum": 28800
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal",
      "network"
    ],
    "exclusiveGroups": [
      "xbox-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xbox_guide",
    "name": "Xbox native porting methods and pitfalls",
    "description": "Read the shipped method, exact-image patching rules, renderer/input/timing pitfalls and current compatibility limits.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "language": {
          "type": "string",
          "description": "Guide language.",
          "enum": [
            "en",
            "fr"
          ],
          "default": "en"
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_open",
    "name": "Prepare PS5 application input",
    "description": "Persistently import one local file or folder. Built-in ZIP and plaintext SELF preparation; PKG/PFS/RAR/7z use a configured separate UltraPack backend. Originals are preserved. No decryption.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "file": {
          "type": "string",
          "description": "Input ELF, plaintext SELF, ZIP or application container. Supply file OR directory.",
          "default": ""
        },
        "directory": {
          "type": "string",
          "description": "Absolute application folder, imported with modules and resources. Supply file OR directory.",
          "default": ""
        },
        "entry": {
          "type": "string",
          "description": "Entry executable relative to the imported root. Empty selects a unique eboot or ELF.",
          "default": ""
        },
        "maxBytes": {
          "type": "integer",
          "description": "Maximum expanded application and extraction scratch bytes (256 GiB by default). Runtime file staging accepts up to 1 TiB.",
          "default": 274877906944,
          "minimum": 1024,
          "maximum": 1099511627776
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "importId": {
          "type": "string",
          "description": "Immutable prepared input identifier."
        },
        "status": {
          "type": "string",
          "description": "prepared"
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "porting-import"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_info",
    "name": "Inspect prepared porting input",
    "description": "Read the saved input manifest, ELF evidence and preparation limits.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "importId": {
          "type": "string",
          "description": "Prepared input id; empty selects the latest.",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_tools",
    "name": "Porting tool settings",
    "description": "Read or configure separate converter, target-library and UltraPack CLI paths. Does not execute tools.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "settings": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "relinker": {
              "type": "string",
              "description": "Existing absolute file path; empty clears it."
            },
            "windowsLibraries": {
              "type": "string",
              "description": "Existing absolute directory path; empty clears it."
            },
            "linuxLibraries": {
              "type": "string",
              "description": "Existing absolute directory path; empty clears it."
            },
            "ultrapackCli": {
              "type": "string",
              "description": "Existing absolute file path; empty clears it."
            },
            "ultrapackPython": {
              "type": "string",
              "description": "Existing absolute file path; empty clears it."
            },
            "ultrapackPkgTool": {
              "type": "string",
              "description": "Existing absolute file path; empty clears it."
            }
          }
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "porting-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_install",
    "name": "Install official porting tools",
    "description": "Install separate official AnyPS5 converter and target libraries with published SHA-256 digests, or UltraPack source at a resolved Git commit with a private Python environment and optional .NET package helper.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "backend": {
          "type": "string",
          "description": "Separate backend to install.",
          "enum": [
            "anyps5",
            "ultrapack"
          ],
          "default": "anyps5"
        },
        "target": {
          "type": "string",
          "description": "AnyPS5 library target OS.",
          "enum": [
            "windows",
            "linux"
          ],
          "default": "windows"
        },
        "buildPkgHelper": {
          "type": "boolean",
          "description": "UltraPack: build its package helper; requires .NET SDK 9+.",
          "default": true
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "install",
      "porting-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_plan",
    "name": "Check desktop port prerequisites",
    "description": "Check prepared input and selected tools. This is not a claim of game compatibility.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "importId": {
          "type": "string",
          "description": "Prepared input id; empty selects latest.",
          "default": ""
        },
        "target": {
          "type": "string",
          "description": "Output OS.",
          "enum": [
            "windows",
            "linux"
          ],
          "default": "windows"
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_convert",
    "name": "Convert PS5 executable for desktop",
    "description": "Convert a verified application snapshot using the separately configured AnyPS5 converter. Write a separate receipt-verified output with libraries and resources; behavior remains unverified.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "importId": {
          "type": "string",
          "description": "Prepared input id; empty selects latest.",
          "default": ""
        },
        "target": {
          "type": "string",
          "description": "Output OS.",
          "enum": [
            "windows",
            "linux"
          ],
          "default": "windows"
        },
        "toIntel": {
          "type": "boolean",
          "description": "Rewrite AMD-specific instructions supported by the selected converter.",
          "default": false
        },
        "diagnostics": {
          "type": "boolean",
          "description": "Include AnyPS5 startup dependency diagnostics (Windows only).",
          "default": false
        },
        "traceImports": {
          "type": "boolean",
          "description": "Instrument imports for explicit bounded runtime tracing (Windows only).",
          "default": false
        },
        "analyzeOnFailure": {
          "type": "boolean",
          "description": "Use the built-in C engine to diagnose converter failures and return a bounded evidence dossier.",
          "default": true
        },
        "standalone": {
          "type": "boolean",
          "description": "Explicit standalone homebrew only: no bundled executable modules. Never use for an incomplete game dump.",
          "default": false
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "porting-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_conversion",
    "name": "Read converted desktop application",
    "description": "Read the saved conversion receipt and output manifest.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "conversionId": {
          "type": "string",
          "description": "Conversion receipt id; empty selects latest.",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_run",
    "name": "Test converted desktop application",
    "description": "Verify receipt hashes, copy the output into a job-owned directory, then run bounded scenarios on the matching host. No assertions means executed-unverified, not behavioral validation.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "conversionId": {
          "type": "string",
          "description": "Conversion receipt id; empty selects latest.",
          "default": ""
        },
        "timeout": {
          "type": "integer",
          "description": "Maximum seconds per scenario.",
          "default": 60,
          "minimum": 1,
          "maximum": 900
        },
        "traceLibraries": {
          "type": "string",
          "description": "Trace instrumented calls: all or comma-separated library names. Requires conversion with traceImports=true.",
          "default": "",
          "maxLength": 1024
        },
        "scenarios": {
          "type": "array",
          "minItems": 1,
          "maxItems": 20,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
              "arguments": {
                "type": "array",
                "items": {
                  "type": "string",
                  "description": "One argument."
                },
                "maxItems": 100
              },
              "stdin": {
                "type": "string",
                "description": "Finite stdin batch."
              },
              "expectedExitCode": {
                "type": "integer",
                "description": "Expected process exit code."
              },
              "expectedStdout": {
                "type": "string",
                "description": "Exact expected stdout."
              }
            }
          }
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [
      "porting-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "porting_diagnose",
    "name": "Analyze AnyPS5 port with CyDecompilator",
    "description": "Analyze verified guest ELF bytes with cdec, native or Ghidra. Link saved AnyPS5 registry file offsets and conversion errors to decoded instructions/functions; include assembly/C samples and runtime trace candidates without guessing host-to-guest address mappings. Does not patch or execute the application.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "importId": {
          "type": "string",
          "description": "Prepared input id; empty selects latest.",
          "default": ""
        },
        "attemptId": {
          "type": "string",
          "description": "Saved conversion attempt; empty selects latest matching input.",
          "default": ""
        },
        "conversionId": {
          "type": "string",
          "description": "Specific successful conversion; overrides latest attempt.",
          "default": ""
        },
        "module": {
          "type": "string",
          "description": "Executable relative to input root; empty selects the application entry.",
          "default": ""
        },
        "engine": {
          "type": "string",
          "description": "Analysis engine.",
          "enum": [
            "cdec",
            "native",
            "ghidra"
          ],
          "default": "cdec"
        },
        "maxFunctions": {
          "type": "integer",
          "description": "Maximum discovered functions inspected for instructions.",
          "default": 128,
          "minimum": 1,
          "maximum": 512
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [
      "porting-tools"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "application_open",
    "name": "Open Electron or web application",
    "description": "Capture a bounded immutable folder, ASAR or JS/TS/HTML artifact snapshot and analyze it with the inert TypeScript AST parser. Excluded artifacts are reported.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "path": {
          "type": "string",
          "description": "Absolute application folder or artifact path."
        }
      },
      "required": [
        "path"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Application project."
        },
        "engine": {
          "type": "string",
          "description": "javascript."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "investigation"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "investigation_native",
    "name": "Investigate native function",
    "description": "Read-only Ghidra function dossier: type layouts, instruction references, call sites and bounded high p-code SSA value dependencies. Requires existing Ghidra analysis.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "refresh": {
          "type": "boolean",
          "description": "Re-export the dossier.",
          "default": false
        }
      },
      "required": [
        "projectId",
        "function"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "dossier": {
          "type": "object",
          "description": "Types, instructions, references and value dependencies."
        },
        "evidence": {
          "type": "object",
          "description": "Evidence graph."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [
      "investigation"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "investigation_query",
    "name": "Trace feature evidence",
    "description": "Find feature text, names or endpoints and return related graph nodes with explicit relationship paths, hash-bound source locations, observations, inferences and unknowns.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "query": {
          "type": "string",
          "description": "Feature text or symbol.",
          "default": ""
        },
        "depth": {
          "type": "integer",
          "description": "Relationship distance.",
          "default": 2,
          "minimum": 0,
          "maximum": 4
        },
        "limit": {
          "type": "integer",
          "description": "Maximum returned nodes.",
          "default": 200,
          "minimum": 1,
          "maximum": 1000
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "nodes": {
          "type": "array",
          "description": "Evidence nodes."
        },
        "edges": {
          "type": "array",
          "description": "Relationships."
        },
        "paths": {
          "type": "object",
          "description": "Evidence paths from matching nodes."
        },
        "unknowns": {
          "type": "array",
          "description": "Explicit analysis limits."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "investigation_source",
    "name": "Read application evidence source",
    "description": "Read a source from the immutable application snapshot and verify its SHA256.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "path": {
          "type": "string",
          "description": "Relative snapshot path."
        }
      },
      "required": [
        "projectId",
        "path"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "text": {
          "type": "string",
          "description": "Source text."
        },
        "sha256": {
          "type": "string",
          "description": "Snapshot file digest."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "investigation_har",
    "name": "Correlate web network recording",
    "description": "Import HAR metadata and correlate exact literal URLs or paths with route/endpoint candidates. Request headers, cookies and bodies are not retained; no URL is fetched.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "path": {
          "type": "string",
          "description": "Absolute HAR file path."
        }
      },
      "required": [
        "projectId",
        "path"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "nodes": {
          "type": "array",
          "description": "Static and observed evidence."
        },
        "unknowns": {
          "type": "array",
          "description": "Correlation limitations."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "investigation"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "behavior_capture",
    "name": "Capture version behavior",
    "description": "Run an explicitly selected executable in a fresh working directory. Record text streams, exit status, file changes, optional owned TCP connections and Windows/Chromium/Electron graphical scenarios. This is not an OS sandbox; external file writes and traffic outside the observation scope are not captured.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "executable": {
          "type": "string",
          "description": "Absolute executable path."
        },
        "arguments": {
          "type": "array",
          "description": "Command arguments, including an absolute script path for Node.js."
        },
        "stdin": {
          "type": "string",
          "description": "Finite text input.",
          "default": ""
        },
        "assetsDirectory": {
          "type": "string",
          "description": "Optional folder copied into the working directory.",
          "default": ""
        },
        "seedFiles": {
          "type": "object",
          "description": "Relative filename to UTF-8 text; same setup for both versions."
        },
        "timeout": {
          "type": "integer",
          "description": "Maximum capture seconds.",
          "default": 60,
          "minimum": 1,
          "maximum": 300
        },
        "observation": {
          "type": "object",
          "additionalProperties": false,
          "description": "Optional replay and network recording.",
          "properties": {
            "driver": {
              "type": "string",
              "description": "Graphical driver.",
              "enum": [
                "none",
                "windows",
                "chromium",
                "electron"
              ],
              "default": "none"
            },
            "network": {
              "type": "boolean",
              "description": "Sample owned TCP connections and record selected renderer HTTP metadata.",
              "default": false
            },
            "url": {
              "type": "string",
              "description": "Navigate the owned renderer to this URL.",
              "default": ""
            },
            "targetUrl": {
              "type": "string",
              "description": "Exact renderer URL when multiple pages exist.",
              "default": ""
            },
            "headless": {
              "type": "boolean",
              "description": "Chromium only: render without a visible browser window.",
              "default": false
            },
            "steps": {
              "type": "array",
              "description": "Up to 30 click/fill/wait/assertText/snapshot steps; CSS selectors for web, selector object with automationId/name/controlType for Windows. Windows also toggle/select; web also press/navigate."
            },
            "settleMs": {
              "type": "integer",
              "description": "Wait after each step before recording state.",
              "default": 500,
              "minimum": 0,
              "maximum": 3000
            },
            "stopAfterScenario": {
              "type": "boolean",
              "description": "Stop the owned target after the scenario, including a failed step.",
              "default": true
            }
          }
        }
      },
      "required": [
        "projectId",
        "executable"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "captureId": {
          "type": "string",
          "description": "Persistent recording id."
        },
        "changes": {
          "type": "array",
          "description": "Created, modified and deleted files."
        },
        "complete": {
          "type": "boolean",
          "description": "Process observation completed within limits."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal",
      "network"
    ],
    "exclusiveGroups": [
      "investigation"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "behavior_captures",
    "name": "List behavior captures",
    "description": "Recordings retained for this project.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "captures": {
          "type": "array",
          "description": "Recordings."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "behavior_evidence",
    "name": "Read runtime evidence",
    "description": "Read retained GUI steps, DOM/UI Automation states, HTTP/TCP observations and hash-verified screenshot paths.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "captureId": {
          "type": "string",
          "description": "Recording id."
        }
      },
      "required": [
        "projectId",
        "captureId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "runtime": {
          "type": "object",
          "description": "Observed network and UI evidence."
        },
        "images": {
          "type": "array",
          "description": "Verified screenshot paths."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "behavior_compare",
    "name": "Compare captured versions",
    "description": "Compare recorded text outputs, termination, file hashes, HTTP/TCP observations, GUI states and screenshots for the same replay scenario. Matching observations do not establish program equivalence.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "left": {
          "type": "string",
          "description": "First capture id."
        },
        "right": {
          "type": "string",
          "description": "Second capture id."
        }
      },
      "required": [
        "projectId",
        "left",
        "right"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "streams": {
          "type": "object",
          "description": "Output diffs."
        },
        "fileChanges": {
          "type": "array",
          "description": "Filesystem differences."
        },
        "network": {
          "type": "object",
          "description": "HTTP/TCP and console differences."
        },
        "graphics": {
          "type": "object",
          "description": "Per-step state and screenshot differences."
        },
        "sameScenario": {
          "type": "boolean",
          "description": "Matching inputs, initial files and graphical scenario."
        },
        "observationsMatch": {
          "type": "boolean",
          "description": "All retained observations match."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_history",
    "name": "Git project history",
    "description": "Keep exact source/resource/dependency snapshots in a private local Git repository per attached folder. Status lists versions; snapshot saves a described version; compare previews changes against a commit. Restore requires its preview revision, saves current files first and creates a restoration commit. Build output and VCS folders are excluded. No remotes, user index or hooks are used.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "action": {
          "type": "string",
          "description": "History action.",
          "enum": [
            "status",
            "snapshot",
            "compare",
            "restore"
          ]
        },
        "message": {
          "type": "string",
          "description": "Snapshot description, up to 500 characters.",
          "default": ""
        },
        "commit": {
          "type": "string",
          "description": "Full commit id from history for compare/restore.",
          "default": ""
        },
        "revision": {
          "type": "string",
          "description": "Workspace revision returned by compare; required for restore.",
          "default": ""
        }
      },
      "required": [
        "projectId",
        "action"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "commits": {
          "type": "array",
          "description": "Saved Git versions."
        },
        "head": {
          "type": "string",
          "description": "Latest commit."
        },
        "revision": {
          "type": "string",
          "description": "Saved-file revision."
        },
        "dirty": {
          "type": "boolean",
          "description": "Workspace differs from latest version."
        },
        "changes": {
          "type": "array",
          "description": "Text diffs or binary change markers."
        },
        "backupCommit": {
          "type": "string",
          "description": "Current files saved before restoration."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_refactor_check",
    "name": "Verify refactoring preview",
    "description": "Reject a stale source snapshot before applying a refactoring to editor buffers.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "revision": {
          "type": "string",
          "description": "Source revision from rename/format preview."
        }
      },
      "required": [
        "projectId",
        "revision"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "valid": {
          "type": "boolean",
          "description": "Snapshot unchanged."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_evaluate",
    "name": "Evaluate C# project with MSBuild",
    "description": "Explicitly execute ResolveReferences and read evaluated Compile/ReferencePath/ProjectReference metadata. Custom MSBuild targets may run. Cache the model for editor requests until project configuration changes.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "configuration": {
          "type": "string",
          "description": "Configuration.",
          "enum": [
            "Debug",
            "Release"
          ],
          "default": "Debug"
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "projects": {
          "type": "integer",
          "description": "Evaluated projects."
        },
        "sources": {
          "type": "integer",
          "description": "Evaluated source files."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal",
      "network"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "debug_status",
    "name": "Debugger status",
    "description": "Snapshot of the in-memory .NET debug session, current pause and console.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "idle, building, starting, running, paused, terminated, failed or cancelled."
        },
        "sessionId": {
          "type": "string",
          "description": "Ephemeral session id."
        },
        "stopId": {
          "type": "integer",
          "description": "Current pause generation."
        },
        "frames": {
          "type": "array",
          "description": "Current stack frames."
        },
        "variables": {
          "type": "array",
          "description": "Current variables."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "debug_breakpoints",
    "name": "Source breakpoints",
    "description": "Read or replace persistent C# source breakpoints while no debug session is active.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "breakpoints": {
          "type": "array",
          "description": "Optional replacement list of {path,line}, relative to the source workspace; at most 200."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "breakpoints": {
          "type": "array",
          "description": "Saved breakpoints."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "debug_start",
    "name": "Debug reconstructed .NET project",
    "description": "Build the startup C# project in Debug with portable PDB, or launch a verified modified-copy receipt with regenerated symbols, then launch NetCoreDbg. This job owns the session until it ends: cancel it to kill the adapter and application tree. Use separate debug_status/debug_control jobs while it runs. NetCoreDbg must be installed explicitly.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "targetProject": {
          "type": "string",
          "description": "Startup .csproj relative to the source workspace.",
          "default": ""
        },
        "executable": {
          "type": "string",
          "description": "Optional built .dll relative to workspace for multi-target/custom output projects.",
          "default": ""
        },
        "receiptId": {
          "type": "string",
          "description": "Optional verified modified-copy receipt: debug its regenerated symbols without rebuilding.",
          "default": ""
        },
        "arguments": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "default": [],
          "description": "Application arguments."
        },
        "breakpoints": {
          "type": "array",
          "description": "Optional {path,line} breakpoints; otherwise use saved breakpoints."
        },
        "stopAtEntry": {
          "type": "boolean",
          "description": "Pause at the entry point.",
          "default": false
        },
        "timeout": {
          "type": "integer",
          "description": "Maximum debug session duration in seconds.",
          "default": 1800,
          "minimum": 30,
          "maximum": 86400
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "sessionId": {
          "type": "string",
          "description": "Session id."
        },
        "status": {
          "type": "string",
          "description": "Final status."
        },
        "exitCode": {
          "type": "integer",
          "description": "Application exit code."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal",
      "network"
    ],
    "exclusiveGroups": [
      "debug-session"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "debug_control",
    "name": "Control .NET debugger",
    "description": "Continue, pause, step, stop, inspect threads/frames/locals or expand a variable. Paused commands require the current stopId to reject stale frame/variable handles. No arbitrary DAP requests, expression evaluation or attach to an existing process.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "sessionId": {
          "type": "string",
          "description": "Id from debug_status."
        },
        "action": {
          "type": "string",
          "description": "Command.",
          "enum": [
            "status",
            "continue",
            "pause",
            "next",
            "stepIn",
            "stepOut",
            "stop",
            "inspect",
            "variables",
            "breakpoints"
          ]
        },
        "stopId": {
          "type": "integer",
          "description": "Pause generation from debug_status.",
          "default": 0,
          "minimum": 0
        },
        "frameId": {
          "type": "integer",
          "description": "Optional frame to inspect.",
          "default": 0,
          "minimum": 0
        },
        "threadId": {
          "type": "integer",
          "description": "Optional thread to inspect.",
          "default": 0,
          "minimum": 0
        },
        "variablesReference": {
          "type": "integer",
          "description": "Current variable reference to expand.",
          "default": 0,
          "minimum": 0
        },
        "breakpoints": {
          "type": "array",
          "description": "Replacement {path,line} list for action=breakpoints."
        }
      },
      "required": [
        "projectId",
        "sessionId",
        "action"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "Session status."
        },
        "frames": {
          "type": "array",
          "description": "Stack frames."
        },
        "variables": {
          "type": "array",
          "description": "Locals."
        },
        "children": {
          "type": "array",
          "description": "Expanded variable members."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "native_debug_start",
    "name": "Debug analyzed native executable",
    "description": "Launch the verified original Windows x64 PE under DbgEng. Pause at the selected analyzed function or PE entry point. The launch job owns the process until it exits or the job is cancelled.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "engine": {
          "type": "string",
          "description": "Analyzed native engine.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native"
          ],
          "default": ""
        },
        "function": {
          "type": "string",
          "description": "Analyzed function at which to pause. Empty selects the PE entry point.",
          "default": ""
        },
        "executable": {
          "type": "string",
          "description": "Absolute path to the exact analyzed image. Empty uses the original path.",
          "default": ""
        },
        "arguments": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "default": [],
          "description": "Application arguments."
        },
        "timeout": {
          "type": "integer",
          "description": "Maximum debugger lifetime in seconds.",
          "default": 1800,
          "minimum": 30,
          "maximum": 86400
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "sessionId": {
          "type": "string",
          "description": "Session ID."
        },
        "status": {
          "type": "string",
          "description": "Final state."
        },
        "exitCode": {
          "type": "integer",
          "description": "Target exit code."
        },
        "history": {
          "type": "array",
          "description": "Recent observed pauses."
        },
        "eventLog": {
          "type": "string",
          "description": "Job-local debugger event journal."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "native_debug_status",
    "name": "Native debugger status",
    "description": "Read the current state, pause generation, module addresses, stack frames, registers and recent pauses.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "sessionId": {
          "type": "string",
          "description": "Session ID."
        },
        "status": {
          "type": "string",
          "description": "Debugger state."
        },
        "stopId": {
          "type": "integer",
          "description": "Pause generation."
        },
        "frames": {
          "type": "array",
          "description": "Paused thread stack frames."
        },
        "modules": {
          "type": "array",
          "description": "Loaded modules."
        },
        "registers": {
          "type": "object",
          "description": "Machine registers."
        },
        "watchHit": {
          "type": "object",
          "description": "Observed memory watch hit."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "native_debug_control",
    "name": "Control native debugger",
    "description": "Pause, resume or step the owned executable. At a current pause, read memory, set a breakpoint at an analyzed function, or watch an aligned memory address for writes or accesses.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "sessionId": {
          "type": "string",
          "description": "ID from native_debug_status."
        },
        "action": {
          "type": "string",
          "description": "Command.",
          "enum": [
            "continue",
            "pause",
            "next",
            "stepIn",
            "stop",
            "breakpoint",
            "watchMemory",
            "readMemory",
            "removeBreakpoint"
          ]
        },
        "stopId": {
          "type": "integer",
          "description": "Pause generation from native_debug_status.",
          "default": 0,
          "minimum": 0
        },
        "function": {
          "type": "string",
          "description": "Analyzed function for a code breakpoint.",
          "default": ""
        },
        "address": {
          "type": "string",
          "description": "Hexadecimal runtime address or main module RVA.",
          "default": ""
        },
        "relative": {
          "type": "boolean",
          "description": "Treat the memory address as a main module RVA.",
          "default": false
        },
        "size": {
          "type": "integer",
          "description": "Bytes to read or watch.",
          "default": 4,
          "minimum": 1,
          "maximum": 256
        },
        "access": {
          "type": "string",
          "description": "Memory watch mode.",
          "enum": [
            "write",
            "access"
          ],
          "default": "write"
        },
        "breakpointId": {
          "type": "integer",
          "description": "Breakpoint ID to remove.",
          "default": -1,
          "minimum": -1
        }
      },
      "required": [
        "projectId",
        "sessionId",
        "action"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "Debugger state."
        },
        "breakpointId": {
          "type": "integer",
          "description": "Created breakpoint."
        },
        "memory": {
          "type": "object",
          "description": "Bytes and numeric interpretations."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "native_debug_location",
    "name": "Link native pause to decompiled code",
    "description": "Resolve a paused stack frame through the verified module RVA to the original analysis. Return the instruction and available pseudo-C mappings. Memory reference candidates are marked separately.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "sessionId": {
          "type": "string",
          "description": "ID from native_debug_status."
        },
        "stopId": {
          "type": "integer",
          "description": "Current pause generation.",
          "default": 0,
          "minimum": 0
        },
        "frame": {
          "type": "integer",
          "description": "Zero-based position in frames.",
          "default": 0,
          "minimum": 0,
          "maximum": 47
        }
      },
      "required": [
        "projectId",
        "sessionId",
        "stopId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "location": {
          "type": "object",
          "description": "Runtime and static addresses."
        },
        "instruction": {
          "type": "object",
          "description": "Instruction at the static address."
        },
        "code": {
          "type": "string",
          "description": "Available pseudo-C."
        },
        "instructionLines": {
          "type": "array",
          "description": "One-based exact-address markup lines."
        },
        "memoryReferenceLines": {
          "type": "array",
          "description": "One-based lines that reference the watched data."
        },
        "staticType": {
          "type": "object",
          "description": "Static data type."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_info",
    "name": "Source workspace",
    "description": "Source workspace, editable files and last build.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "available": {
          "type": "boolean",
          "description": "Available."
        },
        "files": {
          "type": "array",
          "description": "Editable files."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_create",
    "name": "Create source project",
    "description": "Reconstruct an editable .NET solution, native executable/shared/static project, or Node/web/Electron source workspace. Report missing entry points, dependencies, exports and initialization rather than inventing recovered behavior.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "destination": {
          "type": "string",
          "description": "New absolute folder; empty = persistent project/source.",
          "default": ""
        },
        "functions": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "default": [],
          "description": "Native root functions; empty selects exports or entry point."
        },
        "nativeTarget": {
          "type": "string",
          "description": "Native project target.",
          "enum": [
            "library",
            "auto",
            "executable",
            "shared"
          ],
          "default": "library"
        },
        "entryFunction": {
          "type": "string",
          "description": "Optional analyzed native application entry function.",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "directory": {
          "type": "string",
          "description": "Source directory."
        },
        "files": {
          "type": "array",
          "description": "Editable files."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn",
      "network"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_open",
    "name": "Open source project",
    "description": "Attach an existing C#, VC++, CMake or multi-project solution folder to an analysis project.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "directory": {
          "type": "string",
          "description": "Absolute existing project folder."
        }
      },
      "required": [
        "projectId",
        "directory"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "directory": {
          "type": "string",
          "description": "Attached folder."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_read",
    "name": "Read source file",
    "description": "Read a confined UTF-8 source file and its revision.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "path": {
          "type": "string",
          "description": "Relative file path inside the workspace."
        }
      },
      "required": [
        "projectId",
        "path"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "text": {
          "type": "string",
          "description": "Text."
        },
        "revision": {
          "type": "string",
          "description": "Content revision."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_save",
    "name": "Save source file",
    "description": "Save edited source atomically, refusing concurrent disk changes.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "path": {
          "type": "string",
          "description": "Relative file path."
        },
        "text": {
          "type": "string",
          "description": "UTF-8 source text."
        },
        "revision": {
          "type": "string",
          "description": "Revision returned by workspace_read; empty creates a new file."
        }
      },
      "required": [
        "projectId",
        "path",
        "text",
        "revision"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "revision": {
          "type": "string",
          "description": "New content revision."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_search",
    "name": "Search source project",
    "description": "Search saved UTF-8 source files by literal text and return clickable file/line/column matches. Exclude build output and binary files; bound results and scan size.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "query": {
          "type": "string",
          "description": "Literal single-line text, maximum 256 characters."
        },
        "caseSensitive": {
          "type": "boolean",
          "description": "Match letter case.",
          "default": false
        },
        "wholeWord": {
          "type": "boolean",
          "description": "Match whole words.",
          "default": false
        },
        "limit": {
          "type": "integer",
          "description": "Maximum matches.",
          "default": 100,
          "minimum": 1,
          "maximum": 500
        }
      },
      "required": [
        "projectId",
        "query"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "matches": {
          "type": "array",
          "description": "Source matches."
        },
        "truncated": {
          "type": "boolean",
          "description": "More results or scan limit reached."
        },
        "skippedFiles": {
          "type": "array",
          "description": "Binary, unsupported or oversized files omitted."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_csharp",
    "name": "C# editor services",
    "description": "Use installed SDK Roslyn for completion, definitions, references, diagnostics and reviewed semantic rename/format edits across source projects and unsaved buffers. Read project/reference metadata without executing user MSBuild targets or analyzers. Custom build targets/generators require a normal build for complete diagnostics.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "path": {
          "type": "string",
          "description": "C# source path relative to the workspace."
        },
        "action": {
          "type": "string",
          "description": "Editor action.",
          "enum": [
            "complete",
            "definition",
            "diagnostics",
            "symbols",
            "rename",
            "references",
            "format"
          ]
        },
        "newName": {
          "type": "string",
          "description": "New C# identifier for action=rename.",
          "default": ""
        },
        "line": {
          "type": "integer",
          "description": "One-based source line.",
          "default": 1,
          "minimum": 1
        },
        "column": {
          "type": "integer",
          "description": "One-based Unicode character column.",
          "default": 1,
          "minimum": 1
        },
        "buffers": {
          "type": "array",
          "default": [],
          "items": {
            "type": "object",
            "properties": {
              "path": {
                "type": "string",
                "description": "Relative C# source path."
              },
              "text": {
                "type": "string",
                "description": "Unsaved source text."
              }
            },
            "required": [
              "path",
              "text"
            ]
          },
          "description": "Edited buffers, up to 200; disk files are unchanged."
        },
        "targetProject": {
          "type": "string",
          "description": "Optional owning .csproj path; empty selects the file owner.",
          "default": ""
        },
        "configuration": {
          "type": "string",
          "description": "Configuration.",
          "enum": [
            "Debug",
            "Release"
          ],
          "default": "Debug"
        },
        "limit": {
          "type": "integer",
          "description": "Maximum results.",
          "default": 60,
          "minimum": 1,
          "maximum": 200
        }
      },
      "required": [
        "projectId",
        "path",
        "action"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "items": {
          "type": "array",
          "description": "Completion candidates and a single undoable source edit."
        },
        "definitions": {
          "type": "array",
          "description": "Source definition locations."
        },
        "diagnostics": {
          "type": "array",
          "description": "Roslyn errors and warnings."
        },
        "symbols": {
          "type": "array",
          "description": "Source declarations."
        },
        "edits": {
          "type": "array",
          "description": "Preview edits with before/text; apply only if every buffer remains unchanged."
        },
        "references": {
          "type": "array",
          "description": "Semantic references."
        },
        "notes": {
          "type": "array",
          "description": "Project model limitations."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_execute",
    "name": "Build, test or run source project",
    "description": "Run cancellable .NET SDK, MSBuild, CMake/CTest or JavaScript/TypeScript/npm jobs; return output and file/line diagnostics. Run and test execute code. A native library needs an executable/test harness.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "action": {
          "type": "string",
          "description": "Action.",
          "enum": [
            "build",
            "rebuild",
            "test",
            "run"
          ]
        },
        "configuration": {
          "type": "string",
          "description": "Configuration.",
          "enum": [
            "Debug",
            "Release"
          ],
          "default": "Debug"
        },
        "targetProject": {
          "type": "string",
          "description": "Optional .csproj/.vcxproj path relative to the solution folder; run requires a startup project.",
          "default": ""
        },
        "executable": {
          "type": "string",
          "description": "Native run: executable relative to workspace. Electron: absolute runtime executable.",
          "default": ""
        },
        "arguments": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "default": [],
          "description": "Run arguments."
        }
      },
      "required": [
        "projectId",
        "action"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "passed, failed or no-tests."
        },
        "exitCode": {
          "type": "integer",
          "description": "Exit code."
        },
        "output": {
          "type": "string",
          "description": "Compiler/program output."
        },
        "diagnostics": {
          "type": "array",
          "description": "File/line diagnostics."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn",
      "network"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_dependencies",
    "name": "Install recovered npm dependencies",
    "description": "Explicit npm ci from the recovered lockfile, with lifecycle scripts disabled. Native modules may still require ABI rebuilds.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "Install status."
        },
        "output": {
          "type": "string",
          "description": "npm output."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn",
      "network"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "reconstruction_status",
    "name": "Reconstruction report",
    "description": "Read the last durable reconstruction report, build rounds, Git commits and scenario evidence.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "Reconstruction status."
        },
        "attempts": {
          "type": "array",
          "description": "Build/repair/comparison rounds."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "reconstruction_run",
    "name": "Reconstruct, repair, build and compare",
    "description": "Create a workspace if necessary and perform up to ten build rounds. Optional AI source corrections use the configured provider, revision guards and private Git history. Compare original/rebuilt outputs, files, network and graphics with recorded scenarios. scenarios-matched applies only to observed scenarios; compiled-unverified is not equivalence.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "destination": {
          "type": "string",
          "description": "New absolute reconstruction folder if no workspace exists.",
          "default": ""
        },
        "nativeTarget": {
          "type": "string",
          "description": "New native target.",
          "enum": [
            "auto",
            "executable",
            "shared",
            "library"
          ],
          "default": "auto"
        },
        "entryFunction": {
          "type": "string",
          "description": "Optional native application entry function.",
          "default": ""
        },
        "maxRounds": {
          "type": "integer",
          "description": "Maximum build rounds.",
          "default": 3,
          "minimum": 1,
          "maximum": 10
        },
        "repair": {
          "type": "boolean",
          "description": "Apply bounded AI source repairs saved to Git.",
          "default": false
        },
        "runTests": {
          "type": "boolean",
          "description": "Run the recovered project tests.",
          "default": false
        },
        "verifyBehavior": {
          "type": "boolean",
          "description": "Capture and compare behavior after a successful build.",
          "default": true
        },
        "configuration": {
          "type": "string",
          "description": "Build configuration.",
          "enum": [
            "Debug",
            "Release"
          ],
          "default": "Debug"
        },
        "targetProject": {
          "type": "string",
          "description": "Startup project relative to workspace for multi-project .NET solutions.",
          "default": ""
        },
        "scenarios": {
          "type": "array",
          "description": "Up to ten scenarios: name, arguments, stdin, timeout, seedFiles, assetsDirectory, observation (same behavior_capture contract), runtimeExecutable (absolute Electron/Chromium runtime), optional originalExecutable/originalArguments, rebuiltExecutable (relative to workspace)/rebuiltArguments, checks {stdout,stderr,exitCode,files,network,graphics} (default all true), normalizeApplicationPaths (default true for Electron file URLs). Empty chooses an inferred scenario if runnable."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "scenarios-matched, compiled-unverified, compilation-failed, tests-failed, behavior-differs, blocked or cancelled."
        },
        "attempts": {
          "type": "array",
          "description": "Build results, repair evidence, comparisons and Git commits."
        },
        "unknowns": {
          "type": "array",
          "description": "Unverified behavior and missing evidence."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn",
      "network"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "patch_prepare",
    "name": "Prepare function patch",
    "description": "Compile a native x86/x64 PE replacement. Default mode verifies a leaf function in place; extended mode appends linked code/data, resolves existing functions/imports, merges x64 unwind tables and ASLR relocations, and redirects the original entry. Preserve the original signature/ABI.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "source": {
          "type": "string",
          "description": "C source containing the replacement function and optional helpers in extended mode."
        },
        "symbol": {
          "type": "string",
          "description": "Replacement C function name."
        },
        "extended": {
          "type": "boolean",
          "description": "Append linked code/data/unwind/ASLR tables and redirect the original entry. Supports calls and larger functions.",
          "default": false
        },
        "bindings": {
          "type": "object",
          "description": "Optional C symbol to original virtual address mapping; only analyzed functions/exports/IAT slots."
        }
      },
      "required": [
        "projectId",
        "function",
        "source",
        "symbol"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "planId": {
          "type": "string",
          "description": "Prepared plan id."
        },
        "disassembly": {
          "type": "string",
          "description": "Compiled replacement."
        },
        "capacity": {
          "type": "integer",
          "description": "Original size."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "patch_apply",
    "name": "Apply function patch to copy",
    "description": "Revalidate a prepared patch and write a separate EXE/DLL copy with checksum and receipt. Never overwrite the original or an existing output. Authenticode signatures are invalidated.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "planId": {
          "type": "string",
          "description": "Plan id returned by patch_prepare or managed_patch_prepare."
        },
        "destination": {
          "type": "string",
          "description": "New absolute output filename; empty = persistent project patches/output.",
          "default": ""
        }
      },
      "required": [
        "projectId",
        "planId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "path": {
          "type": "string",
          "description": "Modified copy."
        },
        "sha256": {
          "type": "string",
          "description": "Output hash."
        },
        "originalPreserved": {
          "type": "boolean",
          "description": "Original preserved."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "patch_outputs",
    "name": "Saved modified copies",
    "description": "List persistent verified patch receipts and the last completed copy run.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "copies": {
          "type": "array",
          "description": "Modified copy receipts."
        },
        "lastRun": {
          "type": "object",
          "description": "Last run result."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "patch_run",
    "name": "Run modified copy",
    "description": "Execute a saved modified application copy after revalidating its hash and copied dependencies. Never run the original or load a DLL into the Tool. Stream stdout/stderr, kill the process tree on cancellation or timeout.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "receiptId": {
          "type": "string",
          "description": "Receipt id returned by patch_apply or patch_outputs."
        },
        "arguments": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "default": [],
          "description": "Application arguments."
        },
        "timeout": {
          "type": "integer",
          "description": "Maximum run duration in seconds.",
          "default": 60,
          "minimum": 1,
          "maximum": 900
        }
      },
      "required": [
        "projectId",
        "receiptId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "passed or failed (exit code, not behavior equivalence)."
        },
        "exitCode": {
          "type": "integer",
          "description": "Application exit code."
        },
        "output": {
          "type": "string",
          "description": "Console output."
        },
        "path": {
          "type": "string",
          "description": "Executed copy."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "managed_methods",
    "name": "List .NET methods",
    "description": "Read metadata tokens and exact method signatures without executing the assembly. Build the private dnlib helper from pinned, hash-locked NuGet dependencies when needed.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "type": {
          "type": "string",
          "description": "Optional declaring type filter.",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "methods": {
          "type": "array",
          "description": "Methods and metadata tokens."
        },
        "signed": {
          "type": "boolean",
          "description": "Strong-name signed."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "network"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "managed_patch_prepare",
    "name": "Prepare .NET method patch",
    "description": "Build the edited C# project and replace a selected source method in a verified preview of the original assembly. Import isolated compiler-generated closures/local functions and async/iterator state machines. Remap IL and verify all existing other method bodies/tokens unchanged. Optionally import compatible new user-defined dependencies and emit remapped portable PDBs. Reject signature/layout/initializer changes, R2R and mixed mode.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "methodId": {
          "type": "string",
          "description": "Metadata token returned by managed_methods, e.g. 0x06000001."
        },
        "donor": {
          "type": "string",
          "description": "Rebuilt assembly path relative to source workspace; empty = unique matching bin output.",
          "default": ""
        },
        "configuration": {
          "type": "string",
          "description": "Configuration.",
          "enum": [
            "Debug",
            "Release"
          ],
          "default": "Debug"
        },
        "targetProject": {
          "type": "string",
          "description": "Optional startup/source .csproj relative to the solution folder.",
          "default": ""
        },
        "build": {
          "type": "boolean",
          "description": "Build the attached source project before preparing.",
          "default": true
        },
        "removeStrongName": {
          "type": "boolean",
          "description": "Explicitly allow removing an existing strong-name signature; may break dependent assemblies.",
          "default": false
        },
        "allowNewMembers": {
          "type": "boolean",
          "description": "Import new reachable user-defined methods/types and compatible fields; existing constructors/layouts remain protected.",
          "default": false
        },
        "symbols": {
          "type": "boolean",
          "description": "Build portable symbols and remap selected/imported method sequence points into the patched assembly.",
          "default": false
        }
      },
      "required": [
        "projectId",
        "methodId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "planId": {
          "type": "string",
          "description": "Verified patch plan."
        },
        "disassembly": {
          "type": "string",
          "description": "Replacement IL."
        },
        "generatedTypes": {
          "type": "array",
          "description": "Isolated generated types added by this replacement."
        },
        "generatedMethods": {
          "type": "array",
          "description": "Isolated generated methods added by this replacement."
        },
        "addedTypes": {
          "type": "array",
          "description": "All added types."
        },
        "addedMethods": {
          "type": "array",
          "description": "All added methods."
        },
        "addedFields": {
          "type": "array",
          "description": "All added fields."
        },
        "symbols": {
          "type": "boolean",
          "description": "Regenerated portable PDB available."
        },
        "unchangedMethods": {
          "type": "integer",
          "description": "Other methods verified unchanged."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn",
      "network"
    ],
    "exclusiveGroups": [
      "workspace"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "open_file",
    "name": "Open file",
    "description": "Open a binary, assembly, archive, bytecode or shader file as a project (deduplicated by SHA256), detect its format and, by default, analyze it with the best installed engine.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "path": {
          "type": "string",
          "description": "Absolute path of the file to open.",
          "x-cy-kind": "File"
        },
        "analyze": {
          "type": "boolean",
          "description": "Run the analysis immediately.",
          "default": true
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "force": {
          "type": "boolean",
          "description": "Re-analyze even if an analysis already exists.",
          "default": false
        },
        "options": {
          "type": "object",
          "description": "Engine options.",
          "additionalProperties": false,
          "properties": {
            "maxDecompile": {
              "type": "integer",
              "description": "Ghidra: functions decompiled during analysis; others on demand.",
              "default": 2000,
              "minimum": 0,
              "maximum": 1000000
            },
            "functionTimeout": {
              "type": "integer",
              "description": "Ghidra: decompiler timeout per function, seconds.",
              "default": 60,
              "minimum": 5,
              "maximum": 3600
            },
            "analysisTimeout": {
              "type": "integer",
              "description": "Ghidra: auto-analysis timeout, seconds.",
              "default": 3600,
              "minimum": 60,
              "maximum": 86400
            },
            "processor": {
              "type": "string",
              "description": "Ghidra: language id for raw binaries, e.g. ARM:LE:32:v8 or x86:LE:64:default."
            },
            "decodeResources": {
              "type": "boolean",
              "description": "JADX: decode AndroidManifest.xml and resources.",
              "default": true
            },
            "deobfuscate": {
              "type": "boolean",
              "description": "JADX: rename obfuscated short names.",
              "default": false
            },
            "javaHeapMb": {
              "type": "integer",
              "description": "JADX: Java heap in MiB.",
              "default": 4096,
              "minimum": 512,
              "maximum": 65536
            },
            "symbols": {
              "type": "boolean",
              "description": "PE files: load PDB debug symbols (local folders, then the configured symbol server) and apply their names (native engine and Ghidra).",
              "default": true
            }
          }
        }
      },
      "required": [
        "path"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id."
        },
        "format": {
          "type": "object",
          "description": "Detected format."
        },
        "analyses": {
          "type": "object",
          "description": "Analyses by engine."
        },
        "engine": {
          "type": "string",
          "description": "Engine used."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 2147483648
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "network"
    ],
    "exclusiveGroups": [
      "analysis"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "analyze",
    "name": "Analyze",
    "description": "Analyze a project with an engine (Ghidra, native, ILSpy, Vineflower, JADX, Python, shader).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "force": {
          "type": "boolean",
          "description": "Re-analyze even if done.",
          "default": false
        },
        "options": {
          "type": "object",
          "description": "Engine options.",
          "additionalProperties": false,
          "properties": {
            "maxDecompile": {
              "type": "integer",
              "description": "Ghidra: functions decompiled during analysis; others on demand.",
              "default": 2000,
              "minimum": 0,
              "maximum": 1000000
            },
            "functionTimeout": {
              "type": "integer",
              "description": "Ghidra: decompiler timeout per function, seconds.",
              "default": 60,
              "minimum": 5,
              "maximum": 3600
            },
            "analysisTimeout": {
              "type": "integer",
              "description": "Ghidra: auto-analysis timeout, seconds.",
              "default": 3600,
              "minimum": 60,
              "maximum": 86400
            },
            "processor": {
              "type": "string",
              "description": "Ghidra: language id for raw binaries, e.g. ARM:LE:32:v8 or x86:LE:64:default."
            },
            "decodeResources": {
              "type": "boolean",
              "description": "JADX: decode AndroidManifest.xml and resources.",
              "default": true
            },
            "deobfuscate": {
              "type": "boolean",
              "description": "JADX: rename obfuscated short names.",
              "default": false
            },
            "javaHeapMb": {
              "type": "integer",
              "description": "JADX: Java heap in MiB.",
              "default": 4096,
              "minimum": 512,
              "maximum": 65536
            },
            "symbols": {
              "type": "boolean",
              "description": "PE files: load PDB debug symbols (local folders, then the configured symbol server) and apply their names (native engine and Ghidra).",
              "default": true
            }
          }
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id."
        },
        "engine": {
          "type": "string",
          "description": "Engine used."
        },
        "analyses": {
          "type": "object",
          "description": "Analyses."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 2147483648
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn",
      "network"
    ],
    "exclusiveGroups": [
      "analysis"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "list_projects",
    "name": "List projects",
    "description": "Every project with its analyses.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "projects": {
          "type": "array",
          "description": "Projects."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "project_info",
    "name": "Project info",
    "description": "Format, architecture, sections, imports, exports, counts, shader reflection and notes.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "delete_project",
    "name": "Delete project",
    "description": "Delete a project and its analyses, caches and AI results. The original file is untouched.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "deleted": {
          "type": "boolean",
          "description": "Deleted."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "list_functions",
    "name": "List functions",
    "description": "Functions, types or code units of an analysis, filtered and paginated.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "query": {
          "type": "string",
          "description": "Substring filter on id/name/address.",
          "default": ""
        },
        "offset": {
          "type": "integer",
          "description": "First result.",
          "default": 0,
          "minimum": 0
        },
        "limit": {
          "type": "integer",
          "description": "Page size.",
          "default": 500,
          "minimum": 1,
          "maximum": 200000
        },
        "kind": {
          "type": "string",
          "description": "Only this kind (function, class, entry, code...).",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "functions": {
          "type": "array",
          "description": "Units."
        },
        "total": {
          "type": "integer",
          "description": "All units."
        },
        "matched": {
          "type": "integer",
          "description": "Matching units."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "function_info",
    "name": "Function info",
    "description": "One unit: signature, callers, callees, imports, strings, comment and local renames.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        }
      },
      "required": [
        "projectId",
        "function"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "function": {
          "type": "object",
          "description": "Unit details."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "decompile",
    "name": "Decompile",
    "description": "Decompiled source (or disassembly) of one unit, with the user's renames and comments applied.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "view": {
          "type": "string",
          "description": "decompiled source or disassembly/bytecode.",
          "enum": [
            "decompiled",
            "disassembly"
          ],
          "default": "decompiled"
        },
        "refresh": {
          "type": "boolean",
          "description": "Ignore the cache and decompile again.",
          "default": false
        },
        "annotate": {
          "type": "boolean",
          "description": "Apply renames and comments.",
          "default": true
        }
      },
      "required": [
        "projectId",
        "function"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "code": {
          "type": "string",
          "description": "Code."
        },
        "language": {
          "type": "string",
          "description": "Language of the code."
        },
        "view": {
          "type": "string",
          "description": "View produced."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "xrefs",
    "name": "Cross references",
    "description": "Callers, callees and imports of a unit.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        }
      },
      "required": [
        "projectId",
        "function"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "callers": {
          "type": "array",
          "description": "Callers."
        },
        "callees": {
          "type": "array",
          "description": "Callees."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "strings",
    "name": "Strings",
    "description": "Strings found by the analysis, filtered and paginated.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "query": {
          "type": "string",
          "description": "Substring filter.",
          "default": ""
        },
        "offset": {
          "type": "integer",
          "description": "First result.",
          "default": 0,
          "minimum": 0
        },
        "limit": {
          "type": "integer",
          "description": "Page size.",
          "default": 500,
          "minimum": 1,
          "maximum": 5000
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "strings": {
          "type": "array",
          "description": "Strings."
        },
        "matched": {
          "type": "integer",
          "description": "Matches."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "search",
    "name": "Search",
    "description": "Search function names, cached decompiled code and strings.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "query": {
          "type": "string",
          "description": "Text to find (case-insensitive)."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "inCode": {
          "type": "boolean",
          "description": "Also search decompiled code.",
          "default": true
        },
        "limit": {
          "type": "integer",
          "description": "Maximum hits.",
          "default": 200,
          "minimum": 1,
          "maximum": 5000
        }
      },
      "required": [
        "projectId",
        "query"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "hits": {
          "type": "array",
          "description": "Hits."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "rename",
    "name": "Rename symbol",
    "description": "Rename a function/global (or, with function, a local identifier). Applied to every view.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "old": {
          "type": "string",
          "description": "Current (original or renamed) name."
        },
        "new": {
          "type": "string",
          "description": "New identifier."
        },
        "function": {
          "type": "string",
          "description": "Unit for a local rename; empty for a global rename.",
          "default": ""
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        }
      },
      "required": [
        "projectId",
        "old",
        "new"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "scope": {
          "type": "string",
          "description": "global or the unit id."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "set_comment",
    "name": "Set comment",
    "description": "Attach a comment to a unit (empty text removes it).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "text": {
          "type": "string",
          "description": "Comment text."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        }
      },
      "required": [
        "projectId",
        "function",
        "text"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "comment": {
          "type": "string",
          "description": "Stored comment."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "set_notes",
    "name": "Set project notes",
    "description": "Free-form notes for the whole project.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "text": {
          "type": "string",
          "description": "Notes (Markdown)."
        }
      },
      "required": [
        "projectId",
        "text"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "notes": {
          "type": "string",
          "description": "Stored notes."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "export_sources",
    "name": "Export sources",
    "description": "Write every unit's code (annotations applied) as files: into the job workspace, or into destination when given. .NET can also produce a compilable C# project.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "destination": {
          "type": "string",
          "description": "Absolute folder to write into (created if missing). Empty = job workspace.",
          "default": ""
        },
        "decompileMissing": {
          "type": "boolean",
          "description": "Decompile units not yet cached (slow on large binaries).",
          "default": false
        },
        "maxUnits": {
          "type": "integer",
          "description": "Limit the number of units (0 = all).",
          "default": 0,
          "minimum": 0
        },
        "csharpProject": {
          "type": "boolean",
          "description": ".NET only: also write a compilable C# project with ILSpy.",
          "default": false
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "directory": {
          "type": "string",
          "description": "Folder written."
        },
        "written": {
          "type": "integer",
          "description": "Files written."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 2147483648
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "analysis"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "c_module",
    "name": "Recompilable C module",
    "description": "x86 / x86-64 / ARM64: decompile functions (and, by default, everything they call) with the built-in C decompiler into ONE C file meant to compile again (MSVC / clang): globals are initialised from the image, constants inlined, prototypes emitted. Empty functions = every exported function.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "functions": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "default": [],
          "description": "Functions (id, name or address). Empty = exported functions."
        },
        "includeCallees": {
          "type": "boolean",
          "description": "Also decompile every function they call.",
          "default": true
        },
        "destination": {
          "type": "string",
          "description": "Absolute .c file to write. Empty = only returned.",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "code": {
          "type": "string",
          "description": "C source."
        },
        "functions": {
          "type": "array",
          "description": "Root functions."
        },
        "path": {
          "type": "string",
          "description": "File written."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 1073741824
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "extract_embedded",
    "name": "Extract embedded content",
    "description": "Extract what an executable carries: PyInstaller bundles (entry scripts and modules as .pyc), .NET single-file bundles (assemblies), UPX-packed files (unpacked original) and appended zip archives. Each extracted file can then be opened with open_file.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "kind": {
          "type": "string",
          "description": "pyinstaller, dotnet-bundle, upx or zip-overlay; empty = first detected.",
          "enum": [
            "",
            "pyinstaller",
            "dotnet-bundle",
            "upx",
            "zip-overlay"
          ],
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "files": {
          "type": "array",
          "description": "Extracted files with their detected format."
        },
        "directory": {
          "type": "string",
          "description": "Extraction folder."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 1073741824
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [
      "analysis"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "extracted_files",
    "name": "Extracted files",
    "description": "List the files of a previous extraction.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "kind": {
          "type": "string",
          "description": "Extraction kind.",
          "enum": [
            "pyinstaller",
            "dotnet-bundle",
            "upx",
            "zip-overlay"
          ]
        }
      },
      "required": [
        "projectId",
        "kind"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "files": {
          "type": "array",
          "description": "Files."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "load_symbols",
    "name": "Load debug symbols",
    "description": "Find the PDB of a PE file (local folders, next to the original file, then the symbol server) and read its function names. Re-analyze afterwards to apply them.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "force": {
          "type": "boolean",
          "description": "Search again even if symbols were already looked up.",
          "default": true
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "description": "Result."
        },
        "functions": {
          "type": "integer",
          "description": "Named functions."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "symbols_configure",
    "name": "Configure symbols",
    "description": "PDB lookup: enable/disable, symbol server (HTTPS; empty = local folders only) and local folders.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "enabled": {
          "type": "boolean",
          "description": "Load PDB symbols during analysis."
        },
        "server": {
          "type": "string",
          "description": "Symbol server URL, e.g. https://msdl.microsoft.com/download/symbols; empty = none."
        },
        "localFolders": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "Folders searched for PDBs first."
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "enabled": {
          "type": "boolean",
          "description": "Enabled."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "list_engines",
    "name": "List engines",
    "description": "Engines with formats, licence and availability.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "engines": {
          "type": "array",
          "description": "Engines."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "list_components",
    "name": "List components",
    "description": "Downloadable components (JDK, Ghidra, .NET, ILSpy, Vineflower, JADX, Python decompilers) with installed versions, system installs and overrides.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "refresh": {
          "type": "boolean",
          "description": "Probe the system again.",
          "default": false
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "components": {
          "type": "array",
          "description": "Components."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "install_component",
    "name": "Install component",
    "description": "Download the current release of a component from its official source, verify it (SHA256/SHA512 when published) and install it under runtime/engines.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "component": {
          "type": "string",
          "description": "Component id.",
          "enum": [
            "jdk",
            "ghidra",
            "dotnet",
            "ilspycmd",
            "vineflower",
            "jadx",
            "pydecompile",
            "upx",
            "netcoredbg",
            "typescript",
            "electron"
          ]
        },
        "includeRequirements": {
          "type": "boolean",
          "description": "Also install what it needs (e.g. the JDK for Ghidra).",
          "default": true
        }
      },
      "required": [
        "component"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "installed": {
          "type": "array",
          "description": "Installed components."
        },
        "status": {
          "type": "object",
          "description": "Component status."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 536870912,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "install"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "remove_component",
    "name": "Remove component",
    "description": "Remove a privately installed component version (system installs are never touched).",
    "inputSchema": {
      "type": "object",
      "properties": {
        "component": {
          "type": "string",
          "description": "Component id.",
          "enum": [
            "jdk",
            "ghidra",
            "dotnet",
            "ilspycmd",
            "vineflower",
            "jadx",
            "pydecompile",
            "upx",
            "netcoredbg",
            "typescript",
            "electron"
          ]
        },
        "version": {
          "type": "string",
          "description": "Version to remove; empty removes every private version.",
          "default": ""
        }
      },
      "required": [
        "component"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "removed": {
          "type": "array",
          "description": "Removed versions."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [
      "install"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "set_component_path",
    "name": "Use existing installation",
    "description": "Use a component already installed elsewhere (e.g. a Ghidra folder or a JDK). Empty clears it.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "component": {
          "type": "string",
          "description": "Component id.",
          "enum": [
            "jdk",
            "ghidra",
            "dotnet",
            "ilspycmd",
            "vineflower",
            "jadx",
            "pydecompile",
            "upx",
            "netcoredbg",
            "typescript",
            "electron"
          ]
        },
        "path": {
          "type": "string",
          "description": "Folder or file of the existing installation; empty to clear.",
          "default": ""
        }
      },
      "required": [
        "component"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "installed": {
          "type": "boolean",
          "description": "Usable now."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [
      "install"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_status",
    "name": "AI status",
    "description": "Configured AI provider/model, availability of every provider and compile checkers.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "refresh": {
          "type": "boolean",
          "description": "Probe providers (spawns CLIs / contacts endpoints).",
          "default": true
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "settings": {
          "type": "object",
          "description": "AI settings."
        },
        "providers": {
          "type": "array",
          "description": "Providers."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_configure",
    "name": "Configure AI",
    "description": "Choose the AI provider and model and the assistant limits. API keys are not accepted here; store them in the window (Options > AI) or in the provider environment variable.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "provider": {
          "type": "string",
          "description": "Provider id.",
          "enum": [
            "claude-code",
            "codex",
            "antigravity",
            "opencode",
            "anthropic",
            "openai",
            "openrouter",
            "openai-compatible",
            "ollama",
            "codex-exec",
            "opencode-cli",
            "acp",
            "gemini",
            "qwen-code",
            "devin",
            "goose",
            "kimi",
            "codebuddy",
            "codebuddy-acp",
            "command-code",
            "command-code-acp",
            "lmstudio",
            "llama.cpp"
          ]
        },
        "model": {
          "type": "string",
          "description": "Model id (empty = provider default)."
        },
        "transport": {
          "type": "string",
          "description": "Transport for agent CLIs (empty = preferred)."
        },
        "temperature": {
          "type": [
            "number",
            "null"
          ],
          "description": "Sampling temperature (null = default)."
        },
        "maxTokens": {
          "type": "integer",
          "description": "Maximum tokens per reply.",
          "minimum": 256,
          "maximum": 200000
        },
        "maxToolSteps": {
          "type": "integer",
          "description": "Tool calls allowed per question.",
          "minimum": 1,
          "maximum": 60
        },
        "allowEdits": {
          "type": "boolean",
          "description": "Let the assistant rename and comment when asked."
        },
        "verifyRounds": {
          "type": "integer",
          "description": "Repair rounds after a failed compile check.",
          "minimum": 0,
          "maximum": 10
        },
        "providers": {
          "type": "object",
          "description": "Per-provider options: {\"ollama\": {\"base_url\": \"...\"}}; keys: base_url, timeout_seconds, executable."
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "settings": {
          "type": "object",
          "description": "Saved settings."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_explain",
    "name": "AI: explain",
    "description": "Explain a function/unit in Markdown: summary, step by step, inputs/outputs, notable details.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "language": {
          "type": "string",
          "description": "Answer language for the AI.",
          "enum": [
            "en",
            "fr",
            "de",
            "es",
            "it",
            "pt",
            "ru",
            "zh",
            "ja",
            "ko"
          ],
          "default": "en"
        },
        "provider": {
          "type": "string",
          "description": "Override the configured AI provider for this call.",
          "enum": [
            "",
            "claude-code",
            "codex",
            "antigravity",
            "opencode",
            "anthropic",
            "openai",
            "openrouter",
            "openai-compatible",
            "ollama",
            "codex-exec",
            "opencode-cli",
            "acp",
            "gemini",
            "qwen-code",
            "devin",
            "goose",
            "kimi",
            "codebuddy",
            "codebuddy-acp",
            "command-code",
            "command-code-acp",
            "lmstudio",
            "llama.cpp"
          ],
          "default": ""
        },
        "model": {
          "type": "string",
          "description": "Override the model id for this call (empty = configured/default).",
          "default": ""
        }
      },
      "required": [
        "projectId",
        "function"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "text": {
          "type": "string",
          "description": "Explanation (Markdown)."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "ai"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_rename",
    "name": "AI: rename",
    "description": "Propose names for the function and its variables (and a one-line comment); apply=true stores them as renames.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "apply": {
          "type": "boolean",
          "description": "Apply the proposal.",
          "default": false
        },
        "provider": {
          "type": "string",
          "description": "Override the configured AI provider for this call.",
          "enum": [
            "",
            "claude-code",
            "codex",
            "antigravity",
            "opencode",
            "anthropic",
            "openai",
            "openrouter",
            "openai-compatible",
            "ollama",
            "codex-exec",
            "opencode-cli",
            "acp",
            "gemini",
            "qwen-code",
            "devin",
            "goose",
            "kimi",
            "codebuddy",
            "codebuddy-acp",
            "command-code",
            "command-code-acp",
            "lmstudio",
            "llama.cpp"
          ],
          "default": ""
        },
        "model": {
          "type": "string",
          "description": "Override the model id for this call (empty = configured/default).",
          "default": ""
        }
      },
      "required": [
        "projectId",
        "function"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "functionName": {
          "type": "string",
          "description": "Proposed function name."
        },
        "variables": {
          "type": "array",
          "description": "Proposed variable names."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "ai"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_convert",
    "name": "AI: convert to source",
    "description": "Turn pseudo-code, disassembly or bytecode into clean compilable source in a target language, then compile-check it and let the AI repair errors.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "function": {
          "type": "string",
          "description": "Unit to use: function id, original or renamed name, or address (0x401000). For .NET/Java units are fully qualified type names; shaders use the entry point name."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "target": {
          "type": "string",
          "description": "Target language; same keeps the source language (asm -> C).",
          "enum": [
            "same",
            "c",
            "cpp",
            "csharp",
            "java",
            "python",
            "rust",
            "go",
            "hlsl",
            "glsl",
            "javascript"
          ],
          "default": "same"
        },
        "verify": {
          "type": "boolean",
          "description": "Compile-check and repair.",
          "default": true
        },
        "instructions": {
          "type": "string",
          "description": "Extra instructions for the rewrite.",
          "default": ""
        },
        "language": {
          "type": "string",
          "description": "Answer language for the AI.",
          "enum": [
            "en",
            "fr",
            "de",
            "es",
            "it",
            "pt",
            "ru",
            "zh",
            "ja",
            "ko"
          ],
          "default": "en"
        },
        "provider": {
          "type": "string",
          "description": "Override the configured AI provider for this call.",
          "enum": [
            "",
            "claude-code",
            "codex",
            "antigravity",
            "opencode",
            "anthropic",
            "openai",
            "openrouter",
            "openai-compatible",
            "ollama",
            "codex-exec",
            "opencode-cli",
            "acp",
            "gemini",
            "qwen-code",
            "devin",
            "goose",
            "kimi",
            "codebuddy",
            "codebuddy-acp",
            "command-code",
            "command-code-acp",
            "lmstudio",
            "llama.cpp"
          ],
          "default": ""
        },
        "model": {
          "type": "string",
          "description": "Override the model id for this call (empty = configured/default).",
          "default": ""
        }
      },
      "required": [
        "projectId",
        "function"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "code": {
          "type": "string",
          "description": "Converted source."
        },
        "verification": {
          "type": "string",
          "description": "passed, failed, unavailable or skipped."
        },
        "file": {
          "type": "string",
          "description": "Saved file."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "ai"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_agent",
    "name": "AI: autonomous project task",
    "description": "Autonomously investigate, reconstruct, patch or port the selected project using live operation schemas and authenticated child jobs. Recovers from tool/build errors, installs missing official components when enabled, saves checkpoints and requires recorded validation before completion. Existing AI provider credentials are required.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "objective": {
          "type": "string",
          "description": "Concrete requested task and representative scenarios."
        },
        "workflow": {
          "type": "string",
          "description": "Task effects and completion proof.",
          "enum": [
            "investigate",
            "reconstruct",
            "patch",
            "port"
          ],
          "default": "reconstruct"
        },
        "runId": {
          "type": "string",
          "description": "Resume an existing checkpoint with the same objective/workflow.",
          "default": ""
        },
        "maxSteps": {
          "type": "integer",
          "description": "Maximum tool decisions per invocation.",
          "default": 60,
          "minimum": 1,
          "maximum": 200
        },
        "operationTimeout": {
          "type": "integer",
          "description": "Maximum child operation duration in seconds.",
          "default": 900,
          "minimum": 30,
          "maximum": 86400
        },
        "allowInstall": {
          "type": "boolean",
          "description": "Install missing official engine components for this task.",
          "default": true
        },
        "language": {
          "type": "string",
          "description": "Answer language for the AI.",
          "enum": [
            "en",
            "fr",
            "de",
            "es",
            "it",
            "pt",
            "ru",
            "zh",
            "ja",
            "ko"
          ],
          "default": "en"
        },
        "provider": {
          "type": "string",
          "description": "Override the configured AI provider for this call.",
          "enum": [
            "",
            "claude-code",
            "codex",
            "antigravity",
            "opencode",
            "anthropic",
            "openai",
            "openrouter",
            "openai-compatible",
            "ollama",
            "codex-exec",
            "opencode-cli",
            "acp",
            "gemini",
            "qwen-code",
            "devin",
            "goose",
            "kimi",
            "codebuddy",
            "codebuddy-acp",
            "command-code",
            "command-code-acp",
            "lmstudio",
            "llama.cpp"
          ],
          "default": ""
        },
        "model": {
          "type": "string",
          "description": "Override the model id for this call (empty = configured/default).",
          "default": ""
        }
      },
      "required": [
        "projectId",
        "objective"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "runId": {
          "type": "string",
          "description": "Checkpoint id."
        },
        "status": {
          "type": "string",
          "description": "completed, blocked, budget-exhausted, cancelled or failed."
        },
        "answer": {
          "type": "string",
          "description": "Result with evidence and remaining limits."
        },
        "verification": {
          "type": "object",
          "description": "Server-checked completion proof."
        },
        "steps": {
          "type": "array",
          "description": "Tool decisions and actual results."
        },
        "childJobs": {
          "type": "array",
          "description": "Authenticated owning child jobs."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn",
      "filesystemExternal"
    ],
    "exclusiveGroups": [
      "ai-agent"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_agent_status",
    "name": "AI: autonomous task status",
    "description": "Read persisted autonomous task progress and evidence, including after cancellation or a restart.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "runId": {
          "type": "string",
          "description": "Checkpoint id; empty selects the latest task.",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "runId": {
          "type": "string",
          "description": "Checkpoint id."
        },
        "status": {
          "type": "string",
          "description": "Task state."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_ask",
    "name": "AI: ask",
    "description": "Ask a question about the program. The assistant navigates the analysis with tools (list, decompile, xrefs, strings, search) and answers; conversations can be continued.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "question": {
          "type": "string",
          "description": "Question."
        },
        "function": {
          "type": "string",
          "description": "Currently open unit (context).",
          "default": ""
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "conversationId": {
          "type": "string",
          "description": "Continue this conversation.",
          "default": ""
        },
        "allowEdits": {
          "type": "boolean",
          "description": "Allow rename/comment tools."
        },
        "language": {
          "type": "string",
          "description": "Answer language for the AI.",
          "enum": [
            "en",
            "fr",
            "de",
            "es",
            "it",
            "pt",
            "ru",
            "zh",
            "ja",
            "ko"
          ],
          "default": "en"
        },
        "provider": {
          "type": "string",
          "description": "Override the configured AI provider for this call.",
          "enum": [
            "",
            "claude-code",
            "codex",
            "antigravity",
            "opencode",
            "anthropic",
            "openai",
            "openrouter",
            "openai-compatible",
            "ollama",
            "codex-exec",
            "opencode-cli",
            "acp",
            "gemini",
            "qwen-code",
            "devin",
            "goose",
            "kimi",
            "codebuddy",
            "codebuddy-acp",
            "command-code",
            "command-code-acp",
            "lmstudio",
            "llama.cpp"
          ],
          "default": ""
        },
        "model": {
          "type": "string",
          "description": "Override the model id for this call (empty = configured/default).",
          "default": ""
        }
      },
      "required": [
        "projectId",
        "question"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "answer": {
          "type": "string",
          "description": "Answer (Markdown)."
        },
        "conversationId": {
          "type": "string",
          "description": "Conversation id."
        },
        "tools": {
          "type": "array",
          "description": "Tool calls."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "ai"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_batch_rename",
    "name": "AI: name functions",
    "description": "Name many auto-named functions (FUN_*, sub_*) in one job and apply the names.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "engine": {
          "type": "string",
          "description": "Engine id. Empty selects the analysed (or best available) engine for the file.",
          "enum": [
            "",
            "ghidra",
            "cdec",
            "native",
            "ilspy",
            "vineflower",
            "jadx",
            "python",
            "shader",
            "javascript"
          ],
          "default": ""
        },
        "limit": {
          "type": "integer",
          "description": "Functions to process.",
          "default": 20,
          "minimum": 1,
          "maximum": 2000
        },
        "onlyUnnamed": {
          "type": "boolean",
          "description": "Only functions with generated names.",
          "default": true
        },
        "provider": {
          "type": "string",
          "description": "Override the configured AI provider for this call.",
          "enum": [
            "",
            "claude-code",
            "codex",
            "antigravity",
            "opencode",
            "anthropic",
            "openai",
            "openrouter",
            "openai-compatible",
            "ollama",
            "codex-exec",
            "opencode-cli",
            "acp",
            "gemini",
            "qwen-code",
            "devin",
            "goose",
            "kimi",
            "codebuddy",
            "codebuddy-acp",
            "command-code",
            "command-code-acp",
            "lmstudio",
            "llama.cpp"
          ],
          "default": ""
        },
        "model": {
          "type": "string",
          "description": "Override the model id for this call (empty = configured/default).",
          "default": ""
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "results": {
          "type": "array",
          "description": "Per-function results."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "ai"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_conversations",
    "name": "AI: conversations",
    "description": "Conversations stored for a project.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        }
      },
      "required": [
        "projectId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "conversations": {
          "type": "array",
          "description": "Conversations."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "ai_conversation",
    "name": "AI: conversation",
    "description": "Turns of one conversation.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "projectId": {
          "type": "string",
          "description": "Project id returned by open_file or list_projects."
        },
        "conversationId": {
          "type": "string",
          "description": "Conversation id."
        }
      },
      "required": [
        "projectId",
        "conversationId"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "turns": {
          "type": "array",
          "description": "Turns."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "update_state",
    "name": "Update state",
    "description": "Show the installed version and whether CyInstaller manages this copy.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "current": {
          "type": "string",
          "description": "Installed version."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "update_configure",
    "name": "Configure updates",
    "description": "Configure automatic CyInstaller checks. The release repository is fixed by the installation.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "repository": {
          "type": "string",
          "description": "Repository declared by the installer."
        },
        "automaticCheck": {
          "type": "boolean",
          "description": "Check at start-up."
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "applicationRepository": {
          "type": "string",
          "description": "Configured repository."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "processSpawn"
    ],
    "exclusiveGroups": [
      "install"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "update_check",
    "name": "Check for updates",
    "description": "Ask CyInstaller to check the configured GitHub release repository.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "updateAvailable": {
          "type": "boolean",
          "description": "A newer release exists."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "update_download",
    "name": "Download update",
    "description": "Download and verify the next package with the local CyInstaller engine.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "version": {
          "type": "string",
          "description": "Release tag; empty = latest.",
          "default": ""
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "staged": {
          "type": "boolean",
          "description": "Staged and verified."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 536870912,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "install"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "update_apply",
    "name": "Apply update",
    "description": "Open the local CyInstaller window to review and apply an update.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "updateWindowOpened": {
          "type": "boolean",
          "description": "The update window was opened."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "install"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "update_rollback",
    "name": "Restore previous version",
    "description": "Start CyInstaller to restore the previous version.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "rollbackStarted": {
          "type": "boolean",
          "description": "The rollback process was started."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864,
      "networkRequired": true
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [
      "install"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "remote_resources",
    "name": "Approved remote resources",
    "description": "Read resources explicitly approved by the host or referenced by an approved remote tool. Optional watch uses SDK notifications only on a compatible transport; events returns their metadata. Expired references never repeat an operation.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "server": {
          "type": "string",
          "description": "Configured server."
        },
        "action": {
          "type": "string",
          "description": "Resource action.",
          "enum": [
            "list",
            "read",
            "watch",
            "events"
          ],
          "default": "list"
        },
        "uri": {
          "type": "string",
          "description": "Approved URI or a reference returned by an approved tool.",
          "default": ""
        }
      },
      "required": [
        "server"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_grep_native",
    "name": "Native workspace grep",
    "description": "Search saved text using SDK ripgrep with bounded pages. Requires the host to enable ripgrep and explicitly choose workspaceRoot; no directory is inferred from a prompt.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "pattern": {
          "type": "string",
          "description": "Literal or regular expression."
        },
        "regex": {
          "type": "boolean",
          "description": "Use the bounded Rust regular-expression engine.",
          "default": false
        },
        "ignore_case": {
          "type": "boolean",
          "description": "Ignore case.",
          "default": false
        },
        "glob": {
          "type": "string",
          "description": "Optional relative file glob."
        },
        "cursor": {
          "type": "string",
          "description": "Continue the same search with this cursor only."
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal",
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "workspace_read_native",
    "name": "Native workspace range read",
    "description": "Read a bounded UTF-8 byte range inside the host-selected native search workspace. Retain the returned revision to detect changes.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "path": {
          "type": "string",
          "description": "Path relative to the explicit host workspace."
        },
        "offset": {
          "type": "integer",
          "description": "Byte offset.",
          "default": 0,
          "minimum": 0
        },
        "length": {
          "type": "integer",
          "description": "Maximum bytes.",
          "default": 32768,
          "minimum": 1,
          "maximum": 65536
        },
        "revision": {
          "type": "string",
          "description": "Previous revision, if available."
        }
      },
      "required": [
        "path"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "filesystemExternal"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "assistant_send",
    "name": "Integrated assistant",
    "description": "Send a streamed turn through CyMCPSDK Conversation. The assistant can call the real application tools allowed by this client. Reuse conversationId to restore exactly that session; never retries a mutation automatically.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "text": {
          "type": "string",
          "description": "User request.",
          "minLength": 1,
          "maxLength": 1000000
        },
        "conversationId": {
          "type": "string",
          "description": "Existing session ID, or empty for a new conversation.",
          "default": ""
        },
        "projectId": {
          "type": "string",
          "description": "Optional selected project scope.",
          "default": ""
        },
        "provider": {
          "type": "string",
          "description": "Override the configured AI provider for this call.",
          "enum": [
            "",
            "claude-code",
            "codex",
            "antigravity",
            "opencode",
            "anthropic",
            "openai",
            "openrouter",
            "openai-compatible",
            "ollama",
            "codex-exec",
            "opencode-cli",
            "acp",
            "gemini",
            "qwen-code",
            "devin",
            "goose",
            "kimi",
            "codebuddy",
            "codebuddy-acp",
            "command-code",
            "command-code-acp",
            "lmstudio",
            "llama.cpp"
          ],
          "default": ""
        },
        "model": {
          "type": "string",
          "description": "Override the model id for this call (empty = configured/default).",
          "default": ""
        },
        "allowEdits": {
          "type": "boolean",
          "description": "Permit business mutations already authorized to this client. Destructive actions and credentials remain excluded.",
          "default": true
        },
        "attachments": {
          "type": "array",
          "description": "Explicit local files, maximum 8 MiB each; supported media depend on the provider.",
          "items": {
            "type": "string"
          },
          "maxItems": 8
        }
      },
      "required": [
        "text"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "conversationId": {
          "type": "string",
          "description": "Persistent conversation ID."
        },
        "answer": {
          "type": "string",
          "description": "Final answer."
        }
      },
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "assistant_history",
    "name": "Assistant history",
    "description": "List this client\u2019s SDK conversations or read the full retained history of one exact conversation.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "conversationId": {
          "type": "string",
          "description": "Empty lists conversations.",
          "default": ""
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "assistant_connections",
    "name": "Assistant providers",
    "description": "Inspect the compiled SDK provider catalogue; optionally detect installed CLIs and running local models without generating a reply.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "refresh": {
          "type": "boolean",
          "description": "Probe configured providers and loopback model services.",
          "default": false
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "remote_tools",
    "name": "Approved external tools",
    "description": "Discover tools from a user-configured MCP server. Returns only the explicitly approved tools and their schemas; does not grant additional rights.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "server": {
          "type": "string",
          "description": "User-configured server identifier."
        },
        "refresh": {
          "type": "boolean",
          "description": "Invalidate discovery/read cache and refresh explicitly.",
          "default": false
        }
      },
      "required": [
        "server"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  },
  {
    "id": "remote_call",
    "name": "Call approved external tool",
    "description": "Call one explicitly approved tool of a user-configured MCP server through CyMCPSDK McpClient. Business errors remain errors; mutations are never replayed.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "server": {
          "type": "string",
          "description": "Configured server."
        },
        "tool": {
          "type": "string",
          "description": "Exact approved tool name."
        },
        "arguments": {
          "type": "object",
          "description": "Arguments matching the discovered remote schema."
        }
      },
      "required": [
        "server",
        "tool",
        "arguments"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {},
      "additionalProperties": true
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [
      "network",
      "processSpawn"
    ],
    "exclusiveGroups": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true
  }
]
```
