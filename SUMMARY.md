# Repository Summary

- Target directory: `/Users/ashkansamali/Documents/repo-inspector`
- Generated: `2026-05-19T15:45:14+01:00`
- Processed files: `4`
- Skipped files: `0`
- Total definitions: `63`
- Technical debt items: `3`
- LoC totals: `code=1061`, `comments=1`, `blank=221`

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

- `tests/test_cli.py:103` [TODO] # TODO: replace placeholder runner
- `tests/test_cli.py:132` [FIXME] // FIXME: tighten browser bootstrap
- `tests/test_cli.py:137` [BUG] // BUG: remove demo fallback

## Processed Files

### `repoinspector/__init__.py`

- Language: Python
- Git: No git history available.
- LoC: code `3`, comments `0`, blank `2`, total `5`
- Internal dependencies: None
- Technical debt markers: None
- Definitions found: 0
- No function or class definitions found.

### `repoinspector/__main__.py`

- Language: Python
- Git: No git history available.
- LoC: code `4`, comments `0`, blank `3`, total `7`
- Internal dependencies: `repoinspector/cli.py`
- Technical debt markers: None
- Definitions found: 0
- No function or class definitions found.

### `repoinspector/cli.py`

- Language: Python
- Git: No git history available.
- LoC: code `911`, comments `0`, blank `188`, total `1099`
- Internal dependencies: None
- Technical debt markers: None
- Definitions found: 56

#### Definitions

- `Definition` (class, line 69): Represents a definition discovered in a source file.
- `Definition.display_name` (method, line 79): Handles display name.
- `GitMetadata` (class, line 86): Stores git metadata for a file.
- `DebtItem` (class, line 94): Represents a technical-debt marker found in the codebase.
- `LocMetrics` (class, line 104): Simple lines-of-code metrics.
- `LocMetrics.total` (method, line 112): Handles total.
- `FileAnalysis` (class, line 117): Stores the results of analyzing a single source file.
- `SkippedFile` (class, line 131): Represents a file that could not be fully analyzed.
- `ProjectReport` (class, line 140): Structured project-wide analysis output.
- `PythonImportReference` (class, line 154): Represents a Python import statement.
- `SourceExtraction` (class, line 163): Stores extracted definitions and raw import references.
- `main` (function, line 170): Run the CLI.
- `build_project_report` (function, line 221): Build a full project report for a target root.
- `build_totals` (function, line 266): Aggregate project-wide totals.
- `resolve_output_path` (function, line 284): Resolve the requested output path.
- `iter_source_files` (function, line 293): Yield supported source files beneath the root directory.
- `analyze_source_file` (function, line 304): Analyze a single file and return extracted definitions or an error.
- `read_source_text` (function, line 365): Read file contents using a parser-friendly encoding strategy.
- `PythonAnalyzerVisitor` (class, line 374): Walk a Python AST and collect definitions and imports.
- `PythonAnalyzerVisitor.__init__` (method, line 377): Initializes the class instance.
- `PythonAnalyzerVisitor.visit_ClassDef` (method, line 382): Handles visit class def.
- `PythonAnalyzerVisitor.visit_FunctionDef` (method, line 400): Handles visit function def.
- `PythonAnalyzerVisitor.visit_AsyncFunctionDef` (method, line 403): Handles visit async function def.
- `PythonAnalyzerVisitor.visit_Import` (method, line 406): Handles visit import.
- `PythonAnalyzerVisitor.visit_ImportFrom` (method, line 416): Handles visit import from.
- `PythonAnalyzerVisitor._record_function` (method, line 425): Handles record function.
- `analyze_python_source` (function, line 446): Extract definitions and imports from Python source using the standard AST.
- `analyze_script_source` (function, line 455): Extract class and function-like definitions from JS/TS source.
- `resolve_python_dependencies` (function, line 507): Resolve internal Python imports to known project files.
- `current_python_package_parts` (function, line 527): Determine the current package path for relative imports.
- `build_python_module_parts` (function, line 536): Build a dotted module path into path parts.
- `match_module_candidates` (function, line 552): Match module path candidates against known source files.
- `resolve_script_dependencies` (function, line 567): Resolve internal JS/TS imports to known project files.
- `match_script_import` (function, line 584): Resolve a relative JS/TS import to a known file.
- `discover_git_root` (function, line 609): Return the git root for the target, if one exists.
- `get_git_metadata` (function, line 623): Read the latest git author and timestamp for a file.
- `build_folder_tree` (function, line 650): Render an ASCII tree for the target directory.
- `build_folder_tree.walk` (function, line 655): Walks walk.
- `calculate_loc` (function, line 672): Calculate code, comment, and blank line counts.
- `calculate_python_loc` (function, line 680): Count Python lines of code using simple comment rules.
- `calculate_script_loc` (function, line 695): Count JS/TS lines of code using line and block comment rules.
- `find_technical_debt` (function, line 728): Collect TODO, FIXME, and BUG markers.
- `detect_script_declaration` (function, line 747): Detect whether a line defines a class, function, or class method.
- `deduplicate_definitions` (function, line 770): Remove duplicate definitions caused by overlapping regex matches.
- `deduplicate_strings` (function, line 788): Preserve order while removing duplicate strings.
- `find_leading_comment` (function, line 800): Find a nearby leading comment block for a JS/TS declaration.
- `clean_block_comment_line` (function, line 841): Normalize a single block-comment line.
- `sanitize_line_for_braces` (function, line 850): Remove simple comments and quoted strings before counting braces.
- `summary_from_text` (function, line 861): Collapse docstrings or comments into a single sentence.
- `infer_summary` (function, line 875): Infer a simple one-line summary from an identifier.
- `split_identifier` (function, line 931): Split an identifier into component words.
- `identifier_to_phrase` (function, line 943): Convert an identifier into a readable phrase.
- `render_markdown` (function, line 952): Render markdown for the full project report.
- `render_json` (function, line 1051): Render the full project report as JSON.
- `project_report_to_dict` (function, line 1057): Convert a project report into JSON-safe primitives.
- `file_analysis_to_dict` (function, line 1072): Convert a file analysis into JSON-safe primitives.

### `tests/test_cli.py`

- Language: Python
- Git: No git history available.
- LoC: code `143`, comments `1`, blank `28`, total `172`
- Internal dependencies: `repoinspector/cli.py`
- Technical debt markers: `TODO` at line 103, `FIXME` at line 132, `BUG` at line 137
- Definitions found: 7

#### Definitions

- `RepoInspectorCliTests` (class, line 15): Exercise the upgraded repository report behaviors.
- `RepoInspectorCliTests.test_generates_markdown_with_tree_dependencies_metrics_and_git_metadata` (method, line 18): Handles test generates markdown with tree dependencies metrics and git metadata.
- `RepoInspectorCliTests.test_exports_json_report` (method, line 44): Handles test exports json report.
- `RepoInspectorCliTests.test_reports_skipped_files_for_parse_errors` (method, line 66): Handles test reports skipped files for parse errors.
- `RepoInspectorCliTests._build_sample_project` (method, line 78): Builds sample project.
- `RepoInspectorCliTests._initialize_git_repo` (method, line 154): Handles initialize git repo.
- `RepoInspectorCliTests._run_git` (method, line 161): Handles run git.

## Skipped Files

No files were skipped.
