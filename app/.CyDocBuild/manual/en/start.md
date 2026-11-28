---
id: start
title: Welcome to CyDecompilator
description: Choose a workflow, inspect a first input and navigate this manual.
section: Get started
order: 0
revision: 3
previous:
next: installation
---

CyDecompilator inspects compiled applications, recovers code, and helps create, edit and test supported source projects. This manual is included with the application: reading it needs no internet, installed analysis engine, AI account or open project.

## Find your way {#find-your-way}

- Open **Documentation** from the sidebar or the **Ctrl+Shift+P** command palette. **F1** opens the guide for the active application page.
- Search with **Ctrl+K** or the field at the top of the reader. Results can open a specific section. Use the breadcrumb or page outline to find your place, and **Reading mode** to hide the desktop navigation tree.
- Use **My space** to find bookmarks and notes in this browser. The language selector offers complete English and French editions.
- Enlarge a screenshot or diagram inside the reader, then press **Escape** to close it. Diagrams also provide a text description.

## First useful result {#first-useful-result}

Your goal is to see recovered code and instructions for the same file. After [installation](doc:installation), pick a small input in a format you recognize. The DXBC shader in the screenshot uses the built-in engine.

```steps
{"items":[{"title":"Open a file","body":"In the [Workspace](doc:workspace#open-and-analyze), open the file with **Ctrl+O** or paste its path.","result":"The detected format and architecture appear."},{"title":"Run analysis","body":"Choose the [engine for your format](doc:engines#pick-an-engine) and wait for the task to finish.","result":"For a supported file, the function list fills in.","troubleshooting":"Consult the [symptom checklist](doc:troubleshooting#locate-the-failure)."},{"title":"Inspect a function","body":"Select a function and compare the recovered code and disassembly tabs.","result":"You can match instructions to the displayed code and note what remains uncertain."}]}
```

```diagram
{"type":"flow","title":"From input to understanding","description":"A typical analysis starts with a preserved input and ends with code findings and open questions.","nodes":[{"id":"step-0","label":"1. Preserve input","x":20,"y":20,"width":320},{"id":"step-1","label":"2. Inspect format","x":370,"y":20,"width":320},{"id":"step-2","label":"3. Choose an engine","x":720,"y":20,"width":320},{"id":"step-3","label":"4. Analyze","x":720,"y":135,"width":320},{"id":"step-4","label":"5. Inspect code","x":370,"y":135,"width":320},{"id":"step-5","label":"6. Record findings","x":20,"y":135,"width":320}],"edges":[{"from":"step-0","to":"step-1"},{"from":"step-1","to":"step-2"},{"from":"step-2","to":"step-3"},{"from":"step-3","to":"step-4"},{"from":"step-4","to":"step-5"}]}
```




```image
{"id": "workspace-screenshot", "src": "assets/workspace.png", "alt": "Workspace displaying an included DXBC vertex shader decompiled to HLSL, with function navigation and the AI panel.", "title": "Workspace displaying an included DXBC vertex shader decompiled to HLSL, with function navigation and the AI panel.", "controls": "minimal", "annotations": [{"id": "function-list", "type": "rect", "x": 0.12, "y": 0.1, "toX": 0.33, "toY": 0.97, "label": "Functions and search"}]}
```


## Choose a goal {#choose-a-goal}

| Goal | Guide |
|---|---|
| Understand a function or recover names | [Workspace](doc:workspace) and [native analysis](doc:native) |
| Rebuild an editable application | [Projects](doc:projects) and [reconstruct and validate](doc:reconstruction) |
| Change one function in an application copy | [Function replacement](doc:patching) |
| Investigate an Electron feature | [JavaScript and native investigation](doc:investigation) |
| Compare two versions, network and UI behavior | [Observed behavior](doc:observations) |
| Drive work through an AI client | [AI](doc:ai) and [MCP / CLI](doc:automation) |
| Prepare console input or consult Unreal rules | [PS5](doc:ps5), [Xbox](doc:xbox), [Unreal](doc:unreal) |

## Read results accurately {#read-results-accurately}

Recovered code is not the original source project. Compilation establishes that a toolchain accepted the generated project; it does not establish the original behavior. Matching scenarios cover only their recorded interactions and assertions. Unsupported instructions, missing dependencies, unavailable resources and untested platforms remain explicit limitations. A page absent from your installed version is unavailable in that version; updating application code does not install its optional engines.
