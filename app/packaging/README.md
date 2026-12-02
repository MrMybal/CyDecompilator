# Windows distribution

## Repackage an existing CyInstaller release

Read upstream [AGENTS.md](https://github.com/MrMybal/CyInstaller/blob/main/AGENTS.md)
and the [integration guide](https://github.com/MrMybal/CyInstaller/blob/main/Documentation/DocData/guides/CYINSTALLER-INTEGRATION.fr.md).
Keep `app.name: CyDecompilator`, `app.id: cy.tool.decompilator`, the current-user
scope and GitHub trust policy. `install.allow_custom_dir` stays `true`.
`install.default_dir` is omitted to retain `{programs}/{app.name}`: Windows
`%LOCALAPPDATA%/Programs/CyDecompilator`, Linux `~/.local/opt/CyDecompilator`.
The `.deb` remains package-managed under `/opt/cy.tool.decompilator`. Do not impose
Program Files or invent an installer suffix.

Keep a complete copy of the published release and compare every asset with its
GitHub digest. Regenerate the manual with `app/scripts/build_documentation.py`.
Run `app/scripts/repackage_release.py` with these arguments:

- `--release-dir`: the complete verified original release directory;
- `--payload-sha256`: its published application payload digest;
- `--platform`: `win-x64` on Windows or `linux-x64` in an existing WSL;
- `--out`: a fresh platform output directory outside the original release.

The script uses the original hash-pinned engines and release payloads, refreshes
only README files and the generated manual, and verifies that every other file
remains identical. It keeps the application version and never compiles the app.
It rejects changes to trust, scope, data layout or identity. Reports stay beside
the platform output directories, outside the published assets.

Combine both platform outputs in a fresh publication directory, regenerate
`update.json` with `cyinstall release-manifest`, then regenerate `SHA256SUMS.txt`
over every other asset, including both manifests. Preserve the signing policy:
this application uses GitHub mode without detached signatures. Validate default
and custom destinations, occupied-directory refusal, startup, update and uninstall
with retained user data in isolated engine sandboxes. Test `.deb` lifecycle in an
isolated Linux root. Replace the existing release assets after validation, upload
the update manifest and checksums last, and verify the remote digests. Keep one
complete release. Commit/push with `[skip ci]`; do not dispatch GitHub Actions.

An existing installation stays at its registered location. Changing folders uses
the bilingual manual's controlled uninstall/reinstall procedure with an external
backup and unchanged identity/trust/scope. Do not rename installed folders, edit
receipts/registry paths or bypass an occupied target with a suffix.

## Build a new application payload

The complete Windows x64 installer and portable ZIP share one freshly built payload.
Python 3.11.18 comes from the pinned python-build-standalone Windows distribution;
the required runtime wheels are locked by version and SHA-256. CyMCPSDK 0.7.5 is compiled from the pinned local or bundled source archive; the selected native modules and notices are included under `app/native/`. Windows builds also compile pinned libcurl with Schannel and a static CRT (see `native/curl-source.json`). No former Python SDK wheel is installed.
No development venv, settings, optional engines or external module working tree is copied.

From the repository root, using Python 3.11+, Node.js 22+, Git, Visual Studio C++ tools
and the official Inno Setup 7 compiler:

```powershell
runtime/python/Scripts/python.exe app/scripts/build_documentation.py --setup
runtime/python/Scripts/python.exe app/scripts/build_windows.py --iscc "C:/Tools/Inno Setup 7/ISCC.exe"
```

The normal build requires committed inputs. Stage new packaging sources and use
`--allow-working-tree` only to validate a local candidate before committing.
`--cyinstaller-engine <cyinstall-win-x64.zip>` selects CyInstaller packaging using
the pinned [v0.1.1 Windows x64 archive](https://github.com/MrMybal/CyInstaller/releases/tag/v0.1.1).
The builder validates its published SHA-256
before extracting the executables, then passes the complete Windows application tree
to CyInstaller. Candidates from a working tree stay under
`runtime/build/windows-packaging/cyinstaller-candidate/`.
`--portable-only` omits the installer. Artifacts and `.sha256` sidecars are written
to `dist/`; the owned staging tree, wheel cache and verification reports stay under
`runtime/build/windows-packaging/`. The builder requires at least 2 GiB free space.

`CyDecompilator.exe` opens the GUI. `CyDecompilatorCLI.exe --auto` runs SDK CLI
business commands against the owning instance or without a window. `jsonl`/`sdk stdio`
use the native SDK protocol; job controls preserve ownership between commands.
`CyDecompilatorCLI.exe mcp` runs the stdio MCP
server; other arguments are passed to `app/tool.py`. The legacy
`runtime/python/Scripts/python.exe` proxy keeps existing MCP commands working.
The interpreter itself is at `runtime/python/python.exe`; no system Python is required.

The installer defaults to the current user's writable Programs directory and creates
Start menu shortcuts. A desktop shortcut is optional. Uninstall removes installed
files and retains user-created projects, settings and downloaded engines.
The portable ZIP keeps everything inside its extracted directory, which must be writable.
The existing `make_release.py` ZIP remains the smaller application-only update;
the updater explicitly selects it when a release also contains full packages.
Upgrading from 1.5.2's former Python SDK requires the complete 1.5.3 installer or
portable package because the runtime ABI changed. Preserve `data/` when replacing
an existing portable installation. The application-only ZIP requires the new ABI.

Keep complete Python/wheel license texts in the payload. `windows-runtime.json`
records upstream download hashes and SDK provenance. The installer is unsigned
unless a distributor supplies its own code-signing certificate; no certificate is fabricated.

The native build uses MSVC `/EHsc`, `/O2` and a static CRT. See [CyMCPSDK integration](../Docs/CyMCPSDK.md) for provenance, transport compatibility, independent options and validation. Python MCP is a development test dependency, not a shipped server dependency.
