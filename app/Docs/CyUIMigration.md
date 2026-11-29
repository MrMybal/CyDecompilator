# Modular CyUI integration

The desktop uses the Python port of CyUI 1.3.0, pinned to
`1e9ed1f5fb6981fb54644184766c44a3cb93691e`. Selected sources and their recorded local
font-loading patch have SHA-256 hashes in `vendor/cyui-source.json`, with the upstream MIT notice in
`vendor/CYUI_LICENSE.txt`. The application does not need a sibling repository or
an installed `cyui` package to run.

[CyUI repository](https://github.com/MrMybal/CyUI) ·
[MIT license at the pinned revision](https://github.com/MrMybal/CyUI/blob/1e9ed1f5fb6981fb54644184766c44a3cb93691e/LICENSE).
The repository is currently private, so GitHub access is required for those links.
The bundled MIT notice remains available in every application archive.

The 1.5.6 patch in `vendor/patches/cyui-font-reference-size.patch` gives a default
font an explicit reference size before merging script fallbacks and recognizes
the bundled `Roboto/` subdirectory. This fixes Linux startup without changing the
native ImGui/Python runtime. Metadata retains the original upstream hash separately
from the patched-file hash; the public CyUI API and selected modules stay the same.

The previous bundled version was 1.2.0 at
`ff023e646c6a3038b3dfbfd53f6d2b4a2f5955e3`. Its files matched their recorded hashes;
all application adapters remain outside the upstream sources and are preserved.
This is a source copy, not the similarly named package from a Python index.
The official commit's `pyproject.toml` and `cyui_modules.__version__` both declare
1.3.0. Runtime imports resolve to this application's `app/cyui_modules`.

## Selected modules

| Module | Application use |
| --- | --- |
| Core | Themes, DPI, density, fonts, layout, notifications, navigation/property filtering and shared localization |
| Code | Investigation/porting sources, converted code, operation contracts and syntax in diffs/documents |
| CodeEditor | Python JSON editing in Advanced operations and PS5 scenarios, including ImGui Undo; advanced parameters also have a syntax preview |
| Diff | Per-file Git comparisons, C# rename/format previews and observed behavior comparisons |
| Diagnostics | Application/build/debugger/PS5/Xbox logs and navigable build/C# diagnostics |
| DocumentViews | Markdown AI reports and cached, streaming conversation transcripts |
| Commands | Ctrl+Shift+P palette for navigation, opening a file, saving sources and building |
| Inspector | Read-only, filterable function properties |
| Images | Captured-screen presentation, pointer-anchored zoom, pan and double-click fit |
| Canvas | Dependency of Images; no additional engine or renderer |

The 1.3.0 dependency closure also includes the shared Markdown parser/presentation
helpers and Inspector's typed data, numeric, collection/property editors and
command-registry support. No additional public widget family is enabled.
The upstream APIs used by the host remain compatible: DocumentViews and Inspector
only add optional arguments. `ui_views.py`, `cyui_shell.py`, `ui_common.py`,
the desktop and the retained native editor require no call-site changes.

`ui_views.py` adapts application data to these models. Services, filesystem writes,
revision checks, Git actions, build processes, language services, debugger sessions
and project history remain in the existing application/Runtime layer. Rendering
never invokes a toolchain. Document/diff preparation is cached until inputs change.
IDs come from stable 64-bit hashes; translated captions do not change their identity.

The EN/FR user manual now uses the separate bundled **CyDoc** file reader. Its native
launcher panel uses CyUI, while documentation search, images and SVG diagrams belong
to the offline browser export. See [CyDoc integration](../../docs/cydoc/README.md).

The shared views retain a raw-text mode for text selection, Ctrl+A/Ctrl+C and exact
copying. Diagnostic requests are resolved inside the attached source directory.
Binary/truncated comparisons retain their explicit notices. Following a Markdown
link copies its URL; the renderer does not launch an external browser or a process.

## Intentional adapters and limits

Python's shared `CodeEditor` is an ImGui multiline editor with a syntax preview.
It does not expose the C++ editor's multiple cursors, completion hooks, breakpoint
markers, fine source edits or document coordinates. Consequently the existing
`imgui_bundle.imgui_color_text_edit` backend remains for editable project sources,
native function patches and the main decompiler view with symbol navigation.
Refactorings retain one native Undo step per affected buffer. No second ImGui or
local copy of a TextEditor implementation is added.

The existing binding's palette objects are immutable. Its built-in light/dark
syntax palettes still follow CyUI's theme luminance; common Code/Diff/DocumentViews
use semantic token roles. Debugger markers use the CyUI palette. Python Code uses
the documented heuristic lexer; it does not expose the C++ 104-language catalogue.

The project explorer retains its application-specific tree and single-click file
opening. Python Assets does not currently expose a way to suppress unsupported
rename/remove requests; replacing the tree would introduce actions without matching
Runtime contracts. Engine installation, reconstruction and porting forms retain
their application-specific validation and service interactions.

There is no embedded web frontend, Unreal Editor plugin, audio UI or scene renderer
in this desktop integration. Web/CEF, Unreal packaging, Audio/AudioViews, Gallery,
Plots, Nodes, Timeline, Assets and external adapters are not shipped or enabled.
The Unreal reconstruction page is an application workflow, not a CyUI Unreal host.

## Reproducible update and delivery

From a checkout containing the pinned Git revision:

```sh
python app/scripts/vendor_cyui.py ../CyUI
```

The script reads only the pinned Git objects, selects the required dependency
closure and writes hashes for every shipped upstream file. It never copies dirty
working-tree sources or installs packages. To adopt a new revision, review the
upstream AI guide/module contracts, change `REVISION`, refresh and validate.
`.gitattributes` preserves vendored source bytes on Windows checkouts.

This is a Python/imgui-bundle application: no CMake target or optional C++/CEF
dependency is built. The existing pinned imgui-bundle supplies one compatible
ImGui implementation. DocumentViews 1.3.0 uses `markdown-it-py` and `linkify-it-py`,
as declared by the official Python package. The application's requirements pin
4.0.0 and 2.0.3; the Windows wheel lock also pins their `mdurl` and `uc-micro-py`
dependencies with SHA-256 hashes. They are installed in the application's private
Python. Core's JetBrains Mono face and its SIL OFL notice are shipped under
`vendor/cyui_modules/fonts`, matching the unchanged vendored Core's relative
asset lookup. No system font installation is performed.
Audio, Gallery and demo defaults in upstream CMake do not affect this integration.

## Optional future adoption

CyUI 1.3.0's `CommandRegistry` could replace the application's command routing in
`cyui_shell.py`. Its optional Hierarchy/DataView/FilePicker families could replace
parts of the application-specific project tree and file selection, after their
host actions and validation are mapped. These are separate adoption decisions;
this migration retains the current controls and workflows. The paged native code
editor and 104-language catalogue are C++ APIs, not replacements for this
application's Python/native source-editor binding.

## Verification

```sh
python -m pytest app/tests/test_cyui_integration.py app/tests/test_modular_ui.py -q
python -m pytest app/tests/test_cydec.py::test_interface_translations_complete_and_safe -q
python app/desktop.py --smoke-test --ui-test-theme=navy --ui-test-language=en
python app/desktop.py --ui-test-options --ui-test-theme=light-grey --ui-test-language=fr
```

Tests render actual ImGui frames in all five themes, both densities and DPI 1/1.5;
exercise command keyboard navigation/cancellation, native source Undo/Redo, JSON
Undo, diagnostic confinement, source revisions, raw text, image pan/zoom and data
preservation. Source hashes and every application translation catalogue are checked.
Native launch/captures are validated on Windows. Linux/macOS retain portable imports
and font fallbacks but have not been executed for this migration.

For 1.3.0, 27 theme/view/localization tests and 49 documentation, distribution and
native desktop Free/Protected checks passed. Two additional isolated desktop
launches (English/navy and French/light-grey at 150% DPI) exited successfully;
their live font callback confirmed `cyui_modules.__version__ == '1.3.0'`, the
application-local import paths and `JetBrainsMono-Regular.ttf`. Screenshots and
machine-readable validation are under `runtime/build/cyui130-*`.
