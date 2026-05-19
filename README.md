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
- Supports `--watch` mode to refresh reports and the dashboard whenever tracked source files change.
- Respects a root-level `.gitignore` file when deciding what to scan and render.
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

On Windows, the same command works with native paths such as:

```powershell
repoinspector C:\Users\you\Projects\sample-repo --gui
```

For an editable install you can use from any terminal session:

```bash
python3 -m pip install -e /absolute/path/to/repo-inspector
```

On macOS with the Homebrew-managed Python shown in this repo, you may need:

```bash
python3 -m pip install --user --break-system-packages -e /absolute/path/to/repo-inspector
export PATH="$HOME/Library/Python/3.14/bin:$PATH"
```

On Windows, an editable install is typically:

```powershell
py -m pip install --user -e C:\absolute\path\to\repo-inspector
```

If `repoinspector` is not immediately available, ensure your Python user `Scripts` directory is on `PATH`.

After that, you can run:

```bash
repoinspector ~/any-folder --gui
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

Watch the project and refresh the report on saves:

```bash
python -m repoinspector /path/to/project --watch
```

Combine live watching with the GUI dashboard:

```bash
python -m repoinspector /path/to/project --gui --watch
```

Windows notes:

- RepoInspector normalizes report paths internally, so markdown and JSON output stay consistent even when source files are scanned from Windows paths with backslashes.
- Git metadata collection uses a cross-platform subprocess strategy and will gracefully skip git details if `git` is not installed or not available on `PATH`.
