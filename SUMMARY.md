# Repository Summary

- Target directory: `/Users/ashkansamali/Documents/repo-inspector`
- Generated: `2026-05-19T15:48:53+01:00`
- Processed files: `4`
- Skipped files: `0`
- Total definitions: `67`
- Technical debt items: `3`
- LoC totals: `code=1223`, `comments=1`, `blank=248`

## Folder Layout

```text
repo-inspector/
├── repoinspector/
│   ├── __init__.py
│   ├── __main__.py
│   └── cli.py
├── tests/
│   └── test_cli.py
├── .gitignore
├── pyproject.toml
├── README.md
└── SUMMARY.md
```

## Internal Dependency Map

- `repoinspector/__main__.py` -> `repoinspector/cli.py`
- `tests/test_cli.py` -> `repoinspector/cli.py`

## Technical Debt Tracker

- `tests/test_cli.py:116` [TODO] # TODO: replace placeholder runner
- `tests/test_cli.py:145` [FIXME] // FIXME: tighten browser bootstrap
- `tests/test_cli.py:150` [BUG] // BUG: remove demo fallback

## Processed Files

### `repoinspector/__init__.py`

- Language: Python
- Git: Ashkan Samali on 2026-05-19T15:46:26+01:00
- LoC: code `3`, comments `0`, blank `2`, total `5`
- Internal dependencies: None
- Technical debt markers: None
- Definitions found: 0
- No function or class definitions found.

### `repoinspector/__main__.py`

- Language: Python
- Git: Ashkan Samali on 2026-05-19T15:46:26+01:00
- LoC: code `4`, comments `0`, blank `3`, total `7`
- Internal dependencies: `repoinspector/cli.py`
- Technical debt markers: None
- Definitions found: 0
- No function or class definitions found.

### `repoinspector/cli.py`

- Language: Python
- Git: Ashkan Samali on 2026-05-19T15:46:26+01:00
- LoC: code `1063`, comments `0`, blank `212`, total `1275`
- Internal dependencies: None
- Technical debt markers: None
- Definitions found: 59

#### Definitions

- `Definition` (class, line 71): Represents a definition discovered in a source file.
- `Definition.display_name` (method, line 81): Handles display name.
- `GitMetadata` (class, line 88): Stores git metadata for a file.
- `DebtItem` (class, line 96): Represents a technical-debt marker found in the codebase.
- `LocMetrics` (class, line 106): Simple lines-of-code metrics.
- `LocMetrics.total` (method, line 114): Handles total.
- `FileAnalysis` (class, line 119): Stores the results of analyzing a single source file.
- `SkippedFile` (class, line 133): Represents a file that could not be fully analyzed.
- `ProjectReport` (class, line 142): Structured project-wide analysis output.
- `PythonImportReference` (class, line 156): Represents a Python import statement.
- `SourceExtraction` (class, line 165): Stores extracted definitions and raw import references.
- `main` (function, line 172): Run the CLI.
- `build_project_report` (function, line 237): Build a full project report for a target root.
- `build_totals` (function, line 282): Aggregate project-wide totals.
- `resolve_output_path` (function, line 302): Resolve the requested output path.
- `iter_source_files` (function, line 311): Yield supported source files beneath the root directory.
- `analyze_source_file` (function, line 322): Analyze a single file and return extracted definitions or an error.
- `read_source_text` (function, line 383): Read file contents using a parser-friendly encoding strategy.
- `PythonAnalyzerVisitor` (class, line 392): Walk a Python AST and collect definitions and imports.
- `PythonAnalyzerVisitor.__init__` (method, line 395): Initializes the class instance.
- `PythonAnalyzerVisitor.visit_ClassDef` (method, line 400): Handles visit class def.
- `PythonAnalyzerVisitor.visit_FunctionDef` (method, line 418): Handles visit function def.
- `PythonAnalyzerVisitor.visit_AsyncFunctionDef` (method, line 421): Handles visit async function def.
- `PythonAnalyzerVisitor.visit_Import` (method, line 424): Handles visit import.
- `PythonAnalyzerVisitor.visit_ImportFrom` (method, line 434): Handles visit import from.
- `PythonAnalyzerVisitor._record_function` (method, line 443): Handles record function.
- `analyze_python_source` (function, line 464): Extract definitions and imports from Python source using the standard AST.
- `analyze_script_source` (function, line 473): Extract class and function-like definitions from JS/TS source.
- `resolve_python_dependencies` (function, line 525): Resolve internal Python imports to known project files.
- `current_python_package_parts` (function, line 545): Determine the current package path for relative imports.
- `build_python_module_parts` (function, line 554): Build a dotted module path into path parts.
- `match_module_candidates` (function, line 570): Match module path candidates against known source files.
- `resolve_script_dependencies` (function, line 585): Resolve internal JS/TS imports to known project files.
- `match_script_import` (function, line 602): Resolve a relative JS/TS import to a known file.
- `discover_git_root` (function, line 627): Return the git root for the target, if one exists.
- `get_git_metadata` (function, line 641): Read the latest git author and timestamp for a file.
- `build_folder_tree` (function, line 668): Render an ASCII tree for the target directory.
- `build_folder_tree.walk` (function, line 673): Walks walk.
- `calculate_loc` (function, line 690): Calculate code, comment, and blank line counts.
- `calculate_python_loc` (function, line 698): Count Python lines of code using simple comment rules.
- `calculate_script_loc` (function, line 713): Count JS/TS lines of code using line and block comment rules.
- `find_technical_debt` (function, line 746): Collect TODO, FIXME, and BUG markers.
- `detect_script_declaration` (function, line 765): Detect whether a line defines a class, function, or class method.
- `deduplicate_definitions` (function, line 788): Remove duplicate definitions caused by overlapping regex matches.
- `deduplicate_strings` (function, line 806): Preserve order while removing duplicate strings.
- `find_leading_comment` (function, line 818): Find a nearby leading comment block for a JS/TS declaration.
- `clean_block_comment_line` (function, line 859): Normalize a single block-comment line.
- `sanitize_line_for_braces` (function, line 868): Remove simple comments and quoted strings before counting braces.
- `summary_from_text` (function, line 879): Collapse docstrings or comments into a single sentence.
- `infer_summary` (function, line 893): Infer a simple one-line summary from an identifier.
- `split_identifier` (function, line 949): Split an identifier into component words.
- `identifier_to_phrase` (function, line 961): Convert an identifier into a readable phrase.
- `launch_gui_dashboard` (function, line 970): Open a tkinter dashboard for the project report.
- `build_code_comment_breakdown` (function, line 1100): Build a short summary of code and comment proportions.
- `build_technical_debt_text` (function, line 1117): Format project-wide technical debt items for the GUI.
- `render_markdown` (function, line 1128): Render markdown for the full project report.
- `render_json` (function, line 1227): Render the full project report as JSON.
- `project_report_to_dict` (function, line 1233): Convert a project report into JSON-safe primitives.
- `file_analysis_to_dict` (function, line 1248): Convert a file analysis into JSON-safe primitives.

### `tests/test_cli.py`

- Language: Python
- Git: Ashkan Samali on 2026-05-19T15:46:26+01:00
- LoC: code `153`, comments `1`, blank `31`, total `185`
- Internal dependencies: `repoinspector/cli.py`
- Technical debt markers: `TODO` at line 116, `FIXME` at line 145, `BUG` at line 150
- Definitions found: 8

#### Definitions

- `RepoInspectorCliTests` (class, line 16): Exercise the upgraded repository report behaviors.
- `RepoInspectorCliTests.test_generates_markdown_with_tree_dependencies_metrics_and_git_metadata` (method, line 19): Handles test generates markdown with tree dependencies metrics and git metadata.
- `RepoInspectorCliTests.test_exports_json_report` (method, line 45): Handles test exports json report.
- `RepoInspectorCliTests.test_reports_skipped_files_for_parse_errors` (method, line 67): Handles test reports skipped files for parse errors.
- `RepoInspectorCliTests.test_gui_flag_launches_dashboard_hook` (method, line 79): Handles test gui flag launches dashboard hook.
- `RepoInspectorCliTests._build_sample_project` (method, line 91): Builds sample project.
- `RepoInspectorCliTests._initialize_git_repo` (method, line 167): Handles initialize git repo.
- `RepoInspectorCliTests._run_git` (method, line 174): Handles run git.

## Skipped Files

No files were skipped.
