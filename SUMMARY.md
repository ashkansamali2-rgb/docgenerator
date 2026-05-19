# Repository Summary

- Target directory: `/Users/ashkansamali/Documents/repo-inspector`
- Generated: `2026-05-19T16:21:17+01:00`
- Processed files: `4`
- Skipped files: `0`
- Total definitions: `96`
- Technical debt items: `3`
- LoC totals: `code=1576`, `comments=1`, `blank=334`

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

- `tests/test_cli.py:151` [TODO] # TODO: replace placeholder runner
- `tests/test_cli.py:180` [FIXME] // FIXME: tighten browser bootstrap
- `tests/test_cli.py:185` [BUG] // BUG: remove demo fallback

## Processed Files

### `repoinspector/__init__.py`

- Language: Python
- Git: Ashkan Samali on 2026-05-19T16:15:02+01:00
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
- Git: Ashkan Samali on 2026-05-19T16:15:02+01:00
- LoC: code `1378`, comments `0`, blank `293`, total `1671`
- Internal dependencies: None
- Technical debt markers: None
- Definitions found: 86

#### Definitions

- `Definition` (class, line 77): Represents a definition discovered in a source file.
- `Definition.display_name` (method, line 87): Handles display name.
- `GitMetadata` (class, line 94): Stores git metadata for a file.
- `DebtItem` (class, line 102): Represents a technical-debt marker found in the codebase.
- `LocMetrics` (class, line 112): Simple lines-of-code metrics.
- `LocMetrics.total` (method, line 120): Handles total.
- `FileAnalysis` (class, line 125): Stores the results of analyzing a single source file.
- `SkippedFile` (class, line 139): Represents a file that could not be fully analyzed.
- `ProjectReport` (class, line 148): Structured project-wide analysis output.
- `PythonImportReference` (class, line 162): Represents a Python import statement.
- `SourceExtraction` (class, line 171): Stores extracted definitions and raw import references.
- `IgnoreRule` (class, line 179): Represents a simplified .gitignore rule.
- `ScanContext` (class, line 190): Holds reusable scan state for a target root.
- `main` (function, line 198): Run the CLI.
- `build_and_write_report` (function, line 270): Build a report and write it to disk.
- `build_project_report` (function, line 287): Build a full project report for a target root.
- `build_scan_context` (function, line 335): Build scan context including git and ignore configuration.
- `load_gitignore_rules` (function, line 345): Load simplified .gitignore rules from the target root.
- `build_totals` (function, line 390): Aggregate project-wide totals.
- `current_timestamp` (function, line 410): Return an ISO timestamp in the local timezone.
- `to_report_path` (function, line 416): Normalize a path-like value for stable cross-platform report output.
- `resolve_output_path` (function, line 426): Resolve the requested output path.
- `iter_source_files` (function, line 435): Yield supported source files beneath the root directory.
- `iter_watchable_files` (function, line 444): Yield files that should trigger a watch refresh.
- `iter_watchable_files.should_watch` (function, line 447): Checks whether watch.
- `iter_files` (function, line 453): Yield files beneath the root directory with ignore rules applied.
- `should_exclude_path` (function, line 475): Return whether a path should be excluded from scanning.
- `matches_ignore_rules` (function, line 486): Evaluate simplified .gitignore rules against a relative path.
- `rule_matches_path` (function, line 507): Check whether a simplified .gitignore rule matches a path.
- `analyze_source_file` (function, line 523): Analyze a single file and return extracted definitions or an error.
- `read_source_text` (function, line 587): Read file contents using a parser-friendly encoding strategy.
- `PythonAnalyzerVisitor` (class, line 596): Walk a Python AST and collect definitions and imports.
- `PythonAnalyzerVisitor.__init__` (method, line 599): Initializes the class instance.
- `PythonAnalyzerVisitor.visit_ClassDef` (method, line 604): Handles visit class def.
- `PythonAnalyzerVisitor.visit_FunctionDef` (method, line 620): Handles visit function def.
- `PythonAnalyzerVisitor.visit_AsyncFunctionDef` (method, line 623): Handles visit async function def.
- `PythonAnalyzerVisitor.visit_Import` (method, line 626): Handles visit import.
- `PythonAnalyzerVisitor.visit_ImportFrom` (method, line 636): Handles visit import from.
- `PythonAnalyzerVisitor._record_function` (method, line 645): Handles record function.
- `analyze_python_source` (function, line 664): Extract definitions and imports from Python source using the standard AST.
- `analyze_script_source` (function, line 673): Extract class and function-like definitions from JS/TS source.
- `resolve_python_dependencies` (function, line 725): Resolve internal Python imports to known project files.
- `current_python_package_parts` (function, line 746): Determine the current package path for relative imports.
- `build_python_module_parts` (function, line 752): Build a dotted module path into path parts.
- `match_module_candidates` (function, line 768): Match module path candidates against known source files.
- `resolve_script_dependencies` (function, line 783): Resolve internal JS/TS imports to known project files.
- `match_script_import` (function, line 801): Resolve a relative JS/TS import to a known file.
- `get_git_executable` (function, line 824): Locate the git executable in a cross-platform way.
- `discover_git_root` (function, line 830): Return the git root for the target, if one exists.
- `get_git_metadata` (function, line 849): Read the latest git author and timestamp for a file.
- `build_folder_tree` (function, line 878): Render an ASCII tree for the target directory.
- `build_folder_tree.walk` (function, line 883): Walks walk.
- `build_watch_snapshot` (function, line 900): Capture a snapshot of watched files for change detection.
- `run_watch_mode` (function, line 913): Run the watch loop in either terminal or GUI mode.
- `refresh_if_changed` (function, line 950): Refresh the report if the watched snapshot changed.
- `get_watch_poll_seconds` (function, line 974): Return the watch polling interval in seconds.
- `get_optional_env_int` (function, line 990): Parse an optional positive integer environment variable.
- `calculate_loc` (function, line 1003): Calculate code, comment, and blank line counts.
- `calculate_python_loc` (function, line 1011): Count Python lines of code using simple comment rules.
- `calculate_script_loc` (function, line 1026): Count JS/TS lines of code using line and block comment rules.
- `find_technical_debt` (function, line 1059): Collect TODO, FIXME, and BUG markers.
- `detect_script_declaration` (function, line 1078): Detect whether a line defines a class, function, or class method.
- `deduplicate_definitions` (function, line 1101): Remove duplicate definitions caused by overlapping regex matches.
- `deduplicate_strings` (function, line 1119): Preserve order while removing duplicate strings.
- `find_leading_comment` (function, line 1131): Find a nearby leading comment block for a JS/TS declaration.
- `clean_block_comment_line` (function, line 1172): Normalize a single block-comment line.
- `sanitize_line_for_braces` (function, line 1181): Remove simple comments and quoted strings before counting braces.
- `summary_from_text` (function, line 1192): Collapse docstrings or comments into a single sentence.
- `infer_summary` (function, line 1206): Infer a simple one-line summary from an identifier.
- `split_identifier` (function, line 1262): Split an identifier into component words.
- `identifier_to_phrase` (function, line 1274): Convert an identifier into a readable phrase.
- `DashboardController` (class, line 1283): Tkinter dashboard wrapper with live-update support.
- `DashboardController.__init__` (method, line 1286): Initializes the class instance.
- `DashboardController.update_report` (method, line 1424): Refresh the GUI with a new report.
- `DashboardController.start_watch` (method, line 1436): Start polling from the GUI event loop.
- `DashboardController.start_watch.tick` (function, line 1441): Handles tick.
- `DashboardController.run` (method, line 1453): Run the GUI event loop.
- `create_gui_dashboard` (function, line 1459): Create a tkinter dashboard when the environment supports it.
- `configure_dashboard_auto_close` (function, line 1474): Apply the optional auto-close testing hook.
- `replace_text_widget` (function, line 1489): Replace the full contents of a text widget.
- `build_code_comment_breakdown` (function, line 1498): Build a short summary of code and comment proportions.
- `build_technical_debt_text` (function, line 1515): Format project-wide technical debt items for the GUI.
- `render_markdown` (function, line 1526): Render markdown for the full project report.
- `render_json` (function, line 1623): Render the full project report as JSON.
- `project_report_to_dict` (function, line 1629): Convert a project report into JSON-safe primitives.
- `file_analysis_to_dict` (function, line 1644): Convert a file analysis into JSON-safe primitives.

### `tests/test_cli.py`

- Language: Python
- Git: Ashkan Samali on 2026-05-19T16:15:02+01:00
- LoC: code `191`, comments `1`, blank `36`, total `228`
- Internal dependencies: `repoinspector/cli.py`
- Technical debt markers: `TODO` at line 151, `FIXME` at line 180, `BUG` at line 185
- Definitions found: 10

#### Definitions

- `RepoInspectorCliTests` (class, line 16): Exercise the upgraded repository report behaviors.
- `RepoInspectorCliTests.test_generates_markdown_with_tree_dependencies_metrics_and_git_metadata` (method, line 19): Handles test generates markdown with tree dependencies metrics and git metadata.
- `RepoInspectorCliTests.test_exports_json_report` (method, line 47): Handles test exports json report.
- `RepoInspectorCliTests.test_reports_skipped_files_for_parse_errors` (method, line 70): Handles test reports skipped files for parse errors.
- `RepoInspectorCliTests.test_gui_flag_launches_dashboard_hook` (method, line 82): Handles test gui flag launches dashboard hook.
- `RepoInspectorCliTests.test_watch_flag_uses_watch_mode` (method, line 96): Handles test watch flag uses watch mode.
- `RepoInspectorCliTests.test_report_path_normalization_uses_forward_slashes` (method, line 108): Handles test report path normalization uses forward slashes.
- `RepoInspectorCliTests._build_sample_project` (method, line 114): Builds sample project.
- `RepoInspectorCliTests._initialize_git_repo` (method, line 210): Handles initialize git repo.
- `RepoInspectorCliTests._run_git` (method, line 217): Handles run git.

## Skipped Files

No files were skipped.
