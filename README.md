# RepoInspector

RepoInspector is a local documentation CLI for Python and JavaScript repositories. It scans a project, extracts structure and code signals, and generates either a rich `SUMMARY.md` or a structured JSON report.

## Features

- Recursively walks a target directory while ignoring `.git`, `node_modules`, and `__pycache__`.
- Builds an ASCII folder tree for the scanned project.
- Extracts Python classes, functions, and methods with `ast`.
- Extracts JavaScript and TypeScript classes and function-like definitions with lightweight pattern matching.
- Tracks internal file dependencies from Python imports and relative JS/TS imports.
- Includes git author and last-modified metadata per file when git history is available.
- Aggregates `TODO:`, `FIXME:`, and `BUG:` markers into a project-wide technical debt tracker.
- Reports LoC metrics per file as code, comment, blank, and total line counts.
- Supports a `tkinter` dashboard view for repository stats, tech debt, and folder layout.
- Exports either markdown or JSON from the same analysis engine.

## Usage

Run it directly from the repo:

```bash
python -m repoinspector /path/to/project
```

You can also install it as a CLI and run:

```bash
repoinspector /path/to/project
```

Write markdown to a custom path:

```bash
python -m repoinspector /path/to/project --output CUSTOM_SUMMARY.md
```

Write JSON instead of markdown:

```bash
python -m repoinspector /path/to/project --json
```

Write JSON to a custom path:

```bash
python -m repoinspector /path/to/project --json --output report.json
```

Launch the GUI dashboard while still writing the report:

```bash
python -m repoinspector /path/to/project --gui
```
