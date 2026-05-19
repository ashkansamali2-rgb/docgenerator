# Repository Summary

- Target directory: `/Users/ashkansamali/Documents/repo-inspector`
- Generated: `2026-05-19T16:14:47+0100`
- Processed files: `4`
- Skipped files: `0`
- Total definitions: `93`
- Technical debt items: `3`
- LoC totals: `code=1534`, `comments=1`, `blank=325`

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

- `tests/test_cli.py:145` [TODO] # TODO: replace placeholder runner
- `tests/test_cli.py:174` [FIXME] // FIXME: tighten browser bootstrap
- `tests/test_cli.py:179` [BUG] // BUG: remove demo fallback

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
- Git: Ashkan Samali on 2026-05-19T15:49:11+01:00
- LoC: code `1341`, comments `0`, blank `285`, total `1626`
- Internal dependencies: None
- Technical debt markers: None
- Definitions found: 84

#### Definitions

- `Definition` (class, line 73): Represents a definition discovered in a source file.
- `Definition.display_name` (method, line 83): Handles display name.
- `GitMetadata` (class, line 90): Stores git metadata for a file.
- `DebtItem` (class, line 98): Represents a technical-debt marker found in the codebase.
- `LocMetrics` (class, line 108): Simple lines-of-code metrics.
- `LocMetrics.total` (method, line 116): Handles total.
- `FileAnalysis` (class, line 121): Stores the results of analyzing a single source file.
- `SkippedFile` (class, line 135): Represents a file that could not be fully analyzed.
- `ProjectReport` (class, line 144): Structured project-wide analysis output.
- `PythonImportReference` (class, line 158): Represents a Python import statement.
- `SourceExtraction` (class, line 167): Stores extracted definitions and raw import references.
- `IgnoreRule` (class, line 175): Represents a simplified .gitignore rule.
- `ScanContext` (class, line 186): Holds reusable scan state for a target root.
- `main` (function, line 194): Run the CLI.
- `build_and_write_report` (function, line 266): Build a report and write it to disk.
- `build_project_report` (function, line 283): Build a full project report for a target root.
- `build_scan_context` (function, line 328): Build scan context including git and ignore configuration.
- `load_gitignore_rules` (function, line 338): Load simplified .gitignore rules from the target root.
- `build_totals` (function, line 383): Aggregate project-wide totals.
- `current_timestamp` (function, line 403): Return an ISO timestamp in the local timezone.
- `resolve_output_path` (function, line 409): Resolve the requested output path.
- `iter_source_files` (function, line 418): Yield supported source files beneath the root directory.
- `iter_watchable_files` (function, line 427): Yield files that should trigger a watch refresh.
- `iter_watchable_files.should_watch` (function, line 430): Checks whether watch.
- `iter_files` (function, line 436): Yield files beneath the root directory with ignore rules applied.
- `should_exclude_path` (function, line 458): Return whether a path should be excluded from scanning.
- `matches_ignore_rules` (function, line 469): Evaluate simplified .gitignore rules against a relative path.
- `rule_matches_path` (function, line 490): Check whether a simplified .gitignore rule matches a path.
- `analyze_source_file` (function, line 506): Analyze a single file and return extracted definitions or an error.
- `read_source_text` (function, line 570): Read file contents using a parser-friendly encoding strategy.
- `PythonAnalyzerVisitor` (class, line 579): Walk a Python AST and collect definitions and imports.
- `PythonAnalyzerVisitor.__init__` (method, line 582): Initializes the class instance.
- `PythonAnalyzerVisitor.visit_ClassDef` (method, line 587): Handles visit class def.
- `PythonAnalyzerVisitor.visit_FunctionDef` (method, line 603): Handles visit function def.
- `PythonAnalyzerVisitor.visit_AsyncFunctionDef` (method, line 606): Handles visit async function def.
- `PythonAnalyzerVisitor.visit_Import` (method, line 609): Handles visit import.
- `PythonAnalyzerVisitor.visit_ImportFrom` (method, line 619): Handles visit import from.
- `PythonAnalyzerVisitor._record_function` (method, line 628): Handles record function.
- `analyze_python_source` (function, line 647): Extract definitions and imports from Python source using the standard AST.
- `analyze_script_source` (function, line 656): Extract class and function-like definitions from JS/TS source.
- `resolve_python_dependencies` (function, line 708): Resolve internal Python imports to known project files.
- `current_python_package_parts` (function, line 728): Determine the current package path for relative imports.
- `build_python_module_parts` (function, line 734): Build a dotted module path into path parts.
- `match_module_candidates` (function, line 750): Match module path candidates against known source files.
- `resolve_script_dependencies` (function, line 765): Resolve internal JS/TS imports to known project files.
- `match_script_import` (function, line 782): Resolve a relative JS/TS import to a known file.
- `discover_git_root` (function, line 805): Return the git root for the target, if one exists.
- `get_git_metadata` (function, line 819): Read the latest git author and timestamp for a file.
- `build_folder_tree` (function, line 846): Render an ASCII tree for the target directory.
- `build_folder_tree.walk` (function, line 851): Walks walk.
- `build_watch_snapshot` (function, line 868): Capture a snapshot of watched files for change detection.
- `run_watch_mode` (function, line 881): Run the watch loop in either terminal or GUI mode.
- `refresh_if_changed` (function, line 918): Refresh the report if the watched snapshot changed.
- `get_watch_poll_seconds` (function, line 942): Return the watch polling interval in seconds.
- `get_optional_env_int` (function, line 958): Parse an optional positive integer environment variable.
- `calculate_loc` (function, line 971): Calculate code, comment, and blank line counts.
- `calculate_python_loc` (function, line 979): Count Python lines of code using simple comment rules.
- `calculate_script_loc` (function, line 994): Count JS/TS lines of code using line and block comment rules.
- `find_technical_debt` (function, line 1027): Collect TODO, FIXME, and BUG markers.
- `detect_script_declaration` (function, line 1046): Detect whether a line defines a class, function, or class method.
- `deduplicate_definitions` (function, line 1069): Remove duplicate definitions caused by overlapping regex matches.
- `deduplicate_strings` (function, line 1087): Preserve order while removing duplicate strings.
- `find_leading_comment` (function, line 1099): Find a nearby leading comment block for a JS/TS declaration.
- `clean_block_comment_line` (function, line 1140): Normalize a single block-comment line.
- `sanitize_line_for_braces` (function, line 1149): Remove simple comments and quoted strings before counting braces.
- `summary_from_text` (function, line 1160): Collapse docstrings or comments into a single sentence.
- `infer_summary` (function, line 1174): Infer a simple one-line summary from an identifier.
- `split_identifier` (function, line 1230): Split an identifier into component words.
- `identifier_to_phrase` (function, line 1242): Convert an identifier into a readable phrase.
- `DashboardController` (class, line 1251): Tkinter dashboard wrapper with live-update support.
- `DashboardController.__init__` (method, line 1254): Initializes the class instance.
- `DashboardController.update_report` (method, line 1379): Refresh the GUI with a new report.
- `DashboardController.start_watch` (method, line 1391): Start polling from the GUI event loop.
- `DashboardController.start_watch.tick` (function, line 1396): Handles tick.
- `DashboardController.run` (method, line 1408): Run the GUI event loop.
- `create_gui_dashboard` (function, line 1414): Create a tkinter dashboard when the environment supports it.
- `configure_dashboard_auto_close` (function, line 1429): Apply the optional auto-close testing hook.
- `replace_text_widget` (function, line 1444): Replace the full contents of a text widget.
- `build_code_comment_breakdown` (function, line 1453): Build a short summary of code and comment proportions.
- `build_technical_debt_text` (function, line 1470): Format project-wide technical debt items for the GUI.
- `render_markdown` (function, line 1481): Render markdown for the full project report.
- `render_json` (function, line 1578): Render the full project report as JSON.
- `project_report_to_dict` (function, line 1584): Convert a project report into JSON-safe primitives.
- `file_analysis_to_dict` (function, line 1599): Convert a file analysis into JSON-safe primitives.

### `tests/test_cli.py`

- Language: Python
- Git: Ashkan Samali on 2026-05-19T15:49:11+01:00
- LoC: code `186`, comments `1`, blank `35`, total `222`
- Internal dependencies: `repoinspector/cli.py`
- Technical debt markers: `TODO` at line 145, `FIXME` at line 174, `BUG` at line 179
- Definitions found: 9

#### Definitions

- `RepoInspectorCliTests` (class, line 16): Exercise the upgraded repository report behaviors.
- `RepoInspectorCliTests.test_generates_markdown_with_tree_dependencies_metrics_and_git_metadata` (method, line 19): Handles test generates markdown with tree dependencies metrics and git metadata.
- `RepoInspectorCliTests.test_exports_json_report` (method, line 47): Handles test exports json report.
- `RepoInspectorCliTests.test_reports_skipped_files_for_parse_errors` (method, line 70): Handles test reports skipped files for parse errors.
- `RepoInspectorCliTests.test_gui_flag_launches_dashboard_hook` (method, line 82): Handles test gui flag launches dashboard hook.
- `RepoInspectorCliTests.test_watch_flag_uses_watch_mode` (method, line 96): Handles test watch flag uses watch mode.
- `RepoInspectorCliTests._build_sample_project` (method, line 108): Builds sample project.
- `RepoInspectorCliTests._initialize_git_repo` (method, line 204): Handles initialize git repo.
- `RepoInspectorCliTests._run_git` (method, line 211): Handles run git.

## Skipped Files

No files were skipped.
