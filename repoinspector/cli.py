"""CLI for generating repository summaries."""

from __future__ import annotations

import argparse
import ast
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
import tokenize
from dataclasses import asdict, dataclass
from datetime import datetime
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath, PureWindowsPath

IGNORED_DIRECTORIES = {".git", "__pycache__", "node_modules"}
SUPPORTED_EXTENSIONS = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".jsx": "JavaScript React",
    ".tsx": "TypeScript React",
    ".mjs": "JavaScript Module",
    ".cjs": "CommonJS",
}
SCRIPT_EXTENSIONS = {".js", ".ts", ".jsx", ".tsx", ".mjs", ".cjs"}
WATCHED_FILENAMES = {".gitignore"}
CONTROL_KEYWORDS = {
    "catch",
    "constructor",
    "else",
    "for",
    "if",
    "switch",
    "try",
    "while",
}
DEBT_PATTERN = re.compile(r"\b(TODO|FIXME|BUG):")
CLASS_PATTERN = re.compile(
    r"^\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?class\s+([A-Za-z_$][\w$]*)\b"
)
FUNCTION_PATTERNS = [
    re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*(?:<[^>]+>)?\s*\("
    ),
    re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*(?::\s*[^=]+)?=\s*(?:async\s*)?(?:function\b|\([^=]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>)"
    ),
    re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function\b|\([^=]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>)"
    ),
]
METHOD_PATTERNS = [
    re.compile(
        r"^\s*(?:public\s+|private\s+|protected\s+|static\s+|async\s+|readonly\s+|override\s+|declare\s+|abstract\s+|get\s+|set\s+)*(#?[A-Za-z_$][\w$]*)\s*(?:<[^>]+>)?\s*\([^;{}]*\)\s*(?::\s*[^={]+)?\s*\{"
    ),
    re.compile(
        r"^\s*(?:public\s+|private\s+|protected\s+|static\s+|readonly\s+|override\s+|declare\s+|abstract\s+)*(#?[A-Za-z_$][\w$]*)\s*(?::\s*[^=]+)?=\s*(?:async\s*)?(?:function\b|\([^=]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>)"
    ),
]
SCRIPT_IMPORT_PATTERNS = [
    re.compile(r"""(?:import|export)\s+(?:[^'"]+?\s+from\s+)?["']([^"']+)["']"""),
    re.compile(r"""require\(\s*["']([^"']+)["']\s*\)"""),
    re.compile(r"""import\(\s*["']([^"']+)["']\s*\)"""),
]
LOGGER = logging.getLogger(__name__)
UI_FONT_FAMILY = "Segoe UI" if os.name == "nt" else "Helvetica Neue"
UI_MONO_FAMILY = "Consolas" if os.name == "nt" else "Menlo"


@dataclass(slots=True)
class Definition:
    """Represents a definition discovered in a source file."""

    name: str
    kind: str
    line_number: int
    summary: str
    parent: str | None = None

    @property
    def display_name(self) -> str:
        if self.parent:
            return f"{self.parent}.{self.name}"
        return self.name


@dataclass(slots=True)
class GitMetadata:
    """Stores git metadata for a file."""

    author: str | None
    last_modified: str | None


@dataclass(slots=True)
class DebtItem:
    """Represents a technical-debt marker found in the codebase."""

    path: str
    line_number: int
    tag: str
    text: str


@dataclass(slots=True)
class LocMetrics:
    """Simple lines-of-code metrics."""

    code: int
    comments: int
    blank: int

    @property
    def total(self) -> int:
        return self.code + self.comments + self.blank


@dataclass(slots=True)
class FileAnalysis:
    """Stores the results of analyzing a single source file."""

    path: Path
    language: str
    definitions: list[Definition]
    internal_dependencies: list[str]
    git: GitMetadata
    technical_debt: list[DebtItem]
    loc: LocMetrics
    error: str | None = None


@dataclass(slots=True)
class SkippedFile:
    """Represents a file that could not be fully analyzed."""

    path: str
    language: str
    error: str


@dataclass(slots=True)
class ProjectReport:
    """Structured project-wide analysis output."""

    target_directory: str
    generated_at: str
    folder_tree: str
    dependency_map: dict[str, list[str]]
    processed_files: list[FileAnalysis]
    skipped_files: list[SkippedFile]
    technical_debt: list[DebtItem]
    totals: dict[str, int]


@dataclass(slots=True)
class PythonImportReference:
    """Represents a Python import statement."""

    module: str | None
    level: int
    names: list[str]


@dataclass(slots=True)
class SourceExtraction:
    """Stores extracted definitions and raw import references."""

    definitions: list[Definition]
    raw_imports: list[PythonImportReference | str]


@dataclass(slots=True)
class IgnoreRule:
    """Represents a simplified .gitignore rule."""

    pattern: str
    negate: bool
    anchored: bool
    directory_only: bool
    basename_only: bool


@dataclass(slots=True)
class ScanContext:
    """Holds reusable scan state for a target root."""

    root: Path
    git_root: Path | None
    ignore_rules: list[IgnoreRule]


def main(argv: list[str] | None = None) -> int:
    """Run the CLI."""

    parser = argparse.ArgumentParser(
        prog="repoinspector",
        description="Generate a structured repository report for a local code directory.",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".",
        help="Target directory to scan. Defaults to the current directory.",
    )
    parser.add_argument(
        "--output",
        help="Output file name or absolute path. Defaults to SUMMARY.md or SUMMARY.json.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Write a JSON report instead of markdown.",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Open a tkinter dashboard for the generated report.",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Keep watching the target directory and refresh the report on file changes.",
    )
    args = parser.parse_args(argv)

    target_root = Path(args.target).expanduser().resolve()
    if not target_root.exists():
        print(f"Target directory does not exist: {target_root}", file=sys.stderr)
        return 1
    if not target_root.is_dir():
        print(f"Target path is not a directory: {target_root}", file=sys.stderr)
        return 1

    output_name = args.output or ("SUMMARY.json" if args.json else "SUMMARY.md")
    output_path = resolve_output_path(target_root, output_name)
    report = build_and_write_report(target_root, output_path, args.json)
    if report is None:
        return 1

    print(f"Wrote {'JSON report' if args.json else 'summary'} to {output_path}")
    print(
        f"Processed {report.totals['processed_files']} files; "
        f"skipped {report.totals['skipped_files']} files."
    )

    dashboard = None
    if args.gui:
        dashboard = create_gui_dashboard(report)
        if dashboard is None:
            print(
                "GUI dashboard unavailable in this environment; saved the report instead.",
                file=sys.stderr,
            )

    if args.watch:
        return run_watch_mode(target_root, output_path, args.json, dashboard)

    if dashboard is not None:
        print("Opened RepoInspector GUI dashboard.")
        dashboard.run()
    return 0


def build_and_write_report(
    target_root: Path,
    output_path: Path,
    use_json: bool,
) -> ProjectReport | None:
    """Build a report and write it to disk."""

    report = build_project_report(target_root)
    serialized = render_json(report) if use_json else render_markdown(report)
    try:
        output_path.write_text(serialized, encoding="utf-8")
    except OSError as exc:
        print(f"Unable to write report file: {exc}", file=sys.stderr)
        return None
    return report


def build_project_report(root: Path) -> ProjectReport:
    """Build a full project report for a target root."""

    context = build_scan_context(root)
    source_files = sorted(
        iter_source_files(context),
        key=lambda path: to_report_path(path.relative_to(root)),
    )
    known_source_files = {
        to_report_path(path.relative_to(root)): path
        for path in source_files
    }
    analyses = [
        analyze_source_file(path, context, known_source_files)
        for path in source_files
    ]
    processed_files = [analysis for analysis in analyses if analysis.error is None]
    skipped_files = [
        SkippedFile(
            path=to_report_path(analysis.path),
            language=analysis.language,
            error=analysis.error or "Unknown analysis error.",
        )
        for analysis in analyses
        if analysis.error is not None
    ]
    technical_debt = sorted(
        (item for analysis in analyses for item in analysis.technical_debt),
        key=lambda item: (item.path, item.line_number),
    )
    dependency_map = {
        to_report_path(analysis.path): analysis.internal_dependencies
        for analysis in processed_files
        if analysis.internal_dependencies
    }
    totals = build_totals(processed_files, skipped_files, technical_debt)
    return ProjectReport(
        target_directory=str(root),
        generated_at=current_timestamp(),
        folder_tree=build_folder_tree(context),
        dependency_map=dependency_map,
        processed_files=processed_files,
        skipped_files=skipped_files,
        technical_debt=technical_debt,
        totals=totals,
    )


def build_scan_context(root: Path) -> ScanContext:
    """Build scan context including git and ignore configuration."""

    return ScanContext(
        root=root,
        git_root=discover_git_root(root),
        ignore_rules=load_gitignore_rules(root),
    )


def load_gitignore_rules(root: Path) -> list[IgnoreRule]:
    """Load simplified .gitignore rules from the target root."""

    gitignore_path = root / ".gitignore"
    if not gitignore_path.exists():
        return []

    try:
        content = gitignore_path.read_text(encoding="utf-8")
    except OSError as exc:
        LOGGER.warning("Unable to read .gitignore at %s: %s", gitignore_path, exc)
        return []

    rules: list[IgnoreRule] = []
    for raw_line in content.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        negate = stripped.startswith("!")
        if negate:
            stripped = stripped[1:]
        stripped = stripped.strip()
        if not stripped:
            continue
        directory_only = stripped.endswith("/")
        if directory_only:
            stripped = stripped[:-1]
        anchored = stripped.startswith("/")
        if anchored:
            stripped = stripped[1:]
        pattern = stripped.strip()
        if not pattern:
            continue
        rules.append(
            IgnoreRule(
                pattern=pattern,
                negate=negate,
                anchored=anchored,
                directory_only=directory_only,
                basename_only="/" not in pattern,
            )
        )
    return rules


def build_totals(
    processed_files: list[FileAnalysis],
    skipped_files: list[SkippedFile],
    technical_debt: list[DebtItem],
) -> dict[str, int]:
    """Aggregate project-wide totals."""

    return {
        "total_files": len(processed_files) + len(skipped_files),
        "processed_files": len(processed_files),
        "skipped_files": len(skipped_files),
        "definitions": sum(len(file.definitions) for file in processed_files),
        "technical_debt_items": len(technical_debt),
        "loc_code": sum(file.loc.code for file in processed_files),
        "loc_comments": sum(file.loc.comments for file in processed_files),
        "loc_blank": sum(file.loc.blank for file in processed_files),
        "loc_total": sum(file.loc.total for file in processed_files),
    }


def current_timestamp() -> str:
    """Return an ISO timestamp in the local timezone."""

    return datetime.now().astimezone().isoformat(timespec="seconds")


def to_report_path(path: Path | PureWindowsPath | PurePosixPath | tuple[str, ...] | list[str]) -> str:
    """Normalize a path-like value for stable cross-platform report output."""

    if isinstance(path, (tuple, list)):
        return PurePosixPath(*path).as_posix()
    if isinstance(path, PureWindowsPath):
        return PurePosixPath(*path.parts).as_posix()
    return PurePosixPath(*path.parts).as_posix()


def resolve_output_path(target_root: Path, output_value: str) -> Path:
    """Resolve the requested output path."""

    output_path = Path(output_value).expanduser()
    if output_path.is_absolute():
        return output_path
    return target_root / output_path


def iter_source_files(context: ScanContext):
    """Yield supported source files beneath the root directory."""

    yield from iter_files(
        context,
        predicate=lambda path: path.suffix.lower() in SUPPORTED_EXTENSIONS,
    )


def iter_watchable_files(context: ScanContext):
    """Yield files that should trigger a watch refresh."""

    def should_watch(path: Path) -> bool:
        return path.name in WATCHED_FILENAMES or path.suffix.lower() in SUPPORTED_EXTENSIONS

    yield from iter_files(context, predicate=should_watch)


def iter_files(context: ScanContext, predicate):
    """Yield files beneath the root directory with ignore rules applied."""

    root = context.root
    for current_root, dirs, files in os.walk(root):
        current_dir = Path(current_root)
        filtered_dirs = []
        for directory_name in sorted(dirs):
            directory_path = current_dir / directory_name
            if should_exclude_path(context, directory_path, is_dir=True):
                continue
            filtered_dirs.append(directory_name)
        dirs[:] = filtered_dirs

        for filename in sorted(files):
            file_path = current_dir / filename
            if should_exclude_path(context, file_path, is_dir=False):
                continue
            if predicate(file_path):
                yield file_path


def should_exclude_path(context: ScanContext, path: Path, is_dir: bool) -> bool:
    """Return whether a path should be excluded from scanning."""

    relative_parts = path.relative_to(context.root).parts
    if any(part in IGNORED_DIRECTORIES for part in relative_parts):
        return True
    if path.name == ".gitignore":
        return False
    return matches_ignore_rules(relative_parts, is_dir, context.ignore_rules)


def matches_ignore_rules(
    relative_parts: tuple[str, ...],
    is_dir: bool,
    rules: list[IgnoreRule],
) -> bool:
    """Evaluate simplified .gitignore rules against a relative path."""

    if not relative_parts:
        return False

    relative_path = to_report_path(relative_parts)
    ignored = False
    for rule in rules:
        if rule.directory_only and not is_dir:
            continue
        if not rule_matches_path(rule, relative_parts, relative_path):
            continue
        ignored = not rule.negate
    return ignored


def rule_matches_path(
    rule: IgnoreRule,
    relative_parts: tuple[str, ...],
    relative_path: str,
) -> bool:
    """Check whether a simplified .gitignore rule matches a path."""

    if rule.basename_only:
        return any(fnmatchcase(part, rule.pattern) for part in relative_parts)

    candidates = [relative_path]
    if not rule.anchored:
        candidates.extend(to_report_path(relative_parts[index:]) for index in range(1, len(relative_parts)))
    return any(fnmatchcase(candidate, rule.pattern) for candidate in candidates)


def analyze_source_file(
    path: Path,
    context: ScanContext,
    known_source_files: dict[str, Path],
) -> FileAnalysis:
    """Analyze a single file and return extracted definitions or an error."""

    relative_path = path.relative_to(context.root)
    language = SUPPORTED_EXTENSIONS[path.suffix.lower()]
    git = get_git_metadata(path, context.git_root)

    try:
        source = read_source_text(path)
    except (OSError, UnicodeDecodeError) as exc:
        return FileAnalysis(
            path=relative_path,
            language=language,
            definitions=[],
            internal_dependencies=[],
            git=git,
            technical_debt=[],
            loc=LocMetrics(code=0, comments=0, blank=0),
            error=f"Unable to read file: {exc}",
        )

    loc = calculate_loc(source, path.suffix.lower())
    technical_debt = find_technical_debt(source, relative_path)

    try:
        extraction = (
            analyze_python_source(source)
            if path.suffix.lower() == ".py"
            else analyze_script_source(source)
        )
    except SyntaxError as exc:
        message = exc.msg if exc.msg else str(exc)
        return FileAnalysis(
            path=relative_path,
            language=language,
            definitions=[],
            internal_dependencies=[],
            git=git,
            technical_debt=technical_debt,
            loc=loc,
            error=f"Unable to parse file: {message}",
        )

    dependencies = (
        resolve_python_dependencies(relative_path, extraction.raw_imports, known_source_files)
        if path.suffix.lower() == ".py"
        else resolve_script_dependencies(relative_path, extraction.raw_imports, known_source_files)
    )
    return FileAnalysis(
        path=relative_path,
        language=language,
        definitions=extraction.definitions,
        internal_dependencies=dependencies,
        git=git,
        technical_debt=technical_debt,
        loc=loc,
        error=None,
    )


def read_source_text(path: Path) -> str:
    """Read file contents using a parser-friendly encoding strategy."""

    if path.suffix.lower() == ".py":
        with tokenize.open(path) as handle:
            return handle.read()
    return path.read_text(encoding="utf-8")


class PythonAnalyzerVisitor(ast.NodeVisitor):
    """Walk a Python AST and collect definitions and imports."""

    def __init__(self) -> None:
        self.definitions: list[Definition] = []
        self.imports: list[PythonImportReference] = []
        self.scope_stack: list[tuple[str, str]] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        parent = ".".join(name for name, _kind in self.scope_stack) or None
        summary = summary_from_text(ast.get_docstring(node)) or infer_summary(node.name, "class")
        self.definitions.append(
            Definition(
                name=node.name,
                kind="class",
                line_number=node.lineno,
                summary=summary,
                parent=parent,
            )
        )
        self.scope_stack.append((node.name, "class"))
        self.generic_visit(node)
        self.scope_stack.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._record_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._record_function(node)

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.imports.append(
                PythonImportReference(
                    module=alias.name,
                    level=0,
                    names=[],
                )
            )

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        self.imports.append(
            PythonImportReference(
                module=node.module,
                level=node.level,
                names=[alias.name for alias in node.names if alias.name != "*"],
            )
        )

    def _record_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        parent_scope = self.scope_stack[-1][1] if self.scope_stack else None
        kind = "method" if parent_scope == "class" else "function"
        parent = ".".join(name for name, _kind in self.scope_stack) or None
        summary = summary_from_text(ast.get_docstring(node)) or infer_summary(node.name, kind)
        self.definitions.append(
            Definition(
                name=node.name,
                kind=kind,
                line_number=node.lineno,
                summary=summary,
                parent=parent,
            )
        )
        self.scope_stack.append((node.name, "function"))
        self.generic_visit(node)
        self.scope_stack.pop()


def analyze_python_source(source: str) -> SourceExtraction:
    """Extract definitions and imports from Python source using the standard AST."""

    tree = ast.parse(source)
    visitor = PythonAnalyzerVisitor()
    visitor.visit(tree)
    return SourceExtraction(definitions=visitor.definitions, raw_imports=visitor.imports)


def analyze_script_source(source: str) -> SourceExtraction:
    """Extract class and function-like definitions from JS/TS source."""

    definitions: list[Definition] = []
    raw_imports: list[str] = []
    lines = source.splitlines()
    class_stack: list[tuple[str, int]] = []
    pending_class: str | None = None
    pending_depth = 0
    brace_depth = 0

    for index, raw_line in enumerate(lines):
        stripped = raw_line.strip()
        parent_class = class_stack[-1][0] if class_stack else None
        declaration_kind, name = detect_script_declaration(stripped, parent_class is not None)
        if declaration_kind and name:
            comment_summary = summary_from_text(find_leading_comment(lines, index))
            summary = comment_summary or infer_summary(name, declaration_kind)
            definitions.append(
                Definition(
                    name=name.lstrip("#"),
                    kind=declaration_kind,
                    line_number=index + 1,
                    summary=summary,
                    parent=parent_class if declaration_kind == "method" else None,
                )
            )
            if declaration_kind == "class":
                pending_class = name
                pending_depth = brace_depth

        for pattern in SCRIPT_IMPORT_PATTERNS:
            raw_imports.extend(match.group(1) for match in pattern.finditer(raw_line))

        sanitized = sanitize_line_for_braces(raw_line)
        brace_depth += sanitized.count("{")
        brace_depth -= sanitized.count("}")
        brace_depth = max(brace_depth, 0)

        if pending_class is not None and "{" in sanitized and brace_depth > pending_depth:
            class_stack.append((pending_class, brace_depth))
            pending_class = None

        while class_stack and brace_depth < class_stack[-1][1]:
            class_stack.pop()

    return SourceExtraction(
        definitions=deduplicate_definitions(definitions),
        raw_imports=deduplicate_strings(raw_imports),
    )


def resolve_python_dependencies(
    current_file: Path,
    imports: list[PythonImportReference | str],
    known_source_files: dict[str, Path],
) -> list[str]:
    """Resolve internal Python imports to known project files."""

    resolved: list[str] = []
    current_package = current_python_package_parts(current_file)
    for import_ref in imports:
        if not isinstance(import_ref, PythonImportReference):
            continue
        module_parts = build_python_module_parts(current_package, import_ref.module, import_ref.level)
        if import_ref.module:
            resolved.extend(match_module_candidates(module_parts, known_source_files))
        for name in import_ref.names:
            resolved.extend(match_module_candidates(module_parts + [name], known_source_files))
    current_path_key = to_report_path(current_file)
    return deduplicate_strings(path for path in resolved if path != current_path_key)


def current_python_package_parts(current_file: Path) -> list[str]:
    """Determine the current package path for relative imports."""

    return list(current_file.parts[:-1])


def build_python_module_parts(
    current_package: list[str],
    module: str | None,
    level: int,
) -> list[str]:
    """Build a dotted module path into path parts."""

    if level > 0:
        trim = max(level - 1, 0)
        base = current_package[: len(current_package) - trim] if trim <= len(current_package) else []
    else:
        base = []
    module_parts = module.split(".") if module else []
    return base + module_parts


def match_module_candidates(
    module_parts: list[str],
    known_source_files: dict[str, Path],
) -> list[str]:
    """Match module path candidates against known source files."""

    if not module_parts:
        return []
    candidates = [
        to_report_path(module_parts) + ".py",
        to_report_path(module_parts) + "/__init__.py",
    ]
    return [candidate for candidate in candidates if candidate in known_source_files]


def resolve_script_dependencies(
    current_file: Path,
    imports: list[PythonImportReference | str],
    known_source_files: dict[str, Path],
) -> list[str]:
    """Resolve internal JS/TS imports to known project files."""

    resolved: list[str] = []
    for raw_import in imports:
        if not isinstance(raw_import, str) or not raw_import.startswith("."):
            continue
        matched = match_script_import(current_file, raw_import, known_source_files)
        if matched:
            resolved.append(matched)
    current_path_key = to_report_path(current_file)
    return deduplicate_strings(path for path in resolved if path != current_path_key)


def match_script_import(
    current_file: Path,
    raw_import: str,
    known_source_files: dict[str, Path],
) -> str | None:
    """Resolve a relative JS/TS import to a known file."""

    normalized_base = current_file.parent.joinpath(Path(raw_import))
    candidates = [normalized_base]
    if normalized_base.suffix.lower() not in SCRIPT_EXTENSIONS:
        candidates.extend(normalized_base.with_suffix(extension) for extension in sorted(SCRIPT_EXTENSIONS))
        candidates.extend(
            normalized_base / f"index{extension}"
            for extension in sorted(SCRIPT_EXTENSIONS)
        )

    for candidate in candidates:
        candidate_str = to_report_path(candidate)
        if candidate_str in known_source_files:
            return candidate_str
    return None


def get_git_executable() -> str | None:
    """Locate the git executable in a cross-platform way."""

    return shutil.which("git") or shutil.which("git.exe")


def discover_git_root(root: Path) -> Path | None:
    """Return the git root for the target, if one exists."""

    git_executable = get_git_executable()
    if git_executable is None:
        return None

    result = subprocess.run(
        [git_executable, "rev-parse", "--show-toplevel"],
        cwd=str(root),
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    return Path(result.stdout.strip())


def get_git_metadata(file_path: Path, git_root: Path | None) -> GitMetadata:
    """Read the latest git author and timestamp for a file."""

    git_executable = get_git_executable()
    if git_root is None or git_executable is None:
        return GitMetadata(author=None, last_modified=None)

    try:
        relative_to_git = to_report_path(file_path.resolve().relative_to(git_root.resolve()))
    except ValueError:
        return GitMetadata(author=None, last_modified=None)

    result = subprocess.run(
        [git_executable, "log", "-1", "--format=%aI%x1f%an", "--", relative_to_git],
        cwd=str(git_root),
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return GitMetadata(author=None, last_modified=None)

    timestamp, _, author = result.stdout.strip().partition("\x1f")
    return GitMetadata(
        author=author or None,
        last_modified=timestamp or None,
    )


def build_folder_tree(context: ScanContext) -> str:
    """Render an ASCII tree for the target directory."""

    lines = [f"{context.root.name}/"]

    def walk(directory: Path, prefix: str) -> None:
        entries = [
            entry
            for entry in sorted(directory.iterdir(), key=lambda item: (not item.is_dir(), item.name.lower()))
            if not should_exclude_path(context, entry, is_dir=entry.is_dir())
        ]
        for index, entry in enumerate(entries):
            connector = "└── " if index == len(entries) - 1 else "├── "
            lines.append(f"{prefix}{connector}{entry.name}{'/' if entry.is_dir() else ''}")
            if entry.is_dir():
                extension = "    " if index == len(entries) - 1 else "│   "
                walk(entry, prefix + extension)

    walk(context.root, "")
    return "\n".join(lines)


def build_watch_snapshot(context: ScanContext) -> dict[str, tuple[int, int]]:
    """Capture a snapshot of watched files for change detection."""

    snapshot: dict[str, tuple[int, int]] = {}
    for file_path in iter_watchable_files(context):
        try:
            stat = file_path.stat()
        except OSError:
            continue
        snapshot[to_report_path(file_path.relative_to(context.root))] = (stat.st_mtime_ns, stat.st_size)
    return snapshot


def run_watch_mode(
    target_root: Path,
    output_path: Path,
    use_json: bool,
    dashboard,
) -> int:
    """Run the watch loop in either terminal or GUI mode."""

    context = build_scan_context(target_root)
    snapshot = build_watch_snapshot(context)
    interval_seconds = get_watch_poll_seconds()
    max_cycles = get_optional_env_int("REPOINSPECTOR_WATCH_CYCLES")

    if dashboard is not None:
        print("Opened RepoInspector GUI dashboard.")
        dashboard.start_watch(
            callback=lambda: refresh_if_changed(target_root, output_path, use_json, dashboard, snapshot),
            interval_ms=max(int(interval_seconds * 1000), 100),
            max_cycles=max_cycles,
        )
        dashboard.run()
        return 0

    print(f"Watching {target_root} for changes. Press Ctrl+C to stop.")
    cycles = 0
    try:
        while True:
            if max_cycles is not None and cycles >= max_cycles:
                break
            time.sleep(interval_seconds)
            refresh_if_changed(target_root, output_path, use_json, None, snapshot)
            cycles += 1
    except KeyboardInterrupt:
        print("\nStopped watching.")
    return 0


def refresh_if_changed(
    target_root: Path,
    output_path: Path,
    use_json: bool,
    dashboard,
    snapshot: dict[str, tuple[int, int]],
) -> None:
    """Refresh the report if the watched snapshot changed."""

    context = build_scan_context(target_root)
    next_snapshot = build_watch_snapshot(context)
    if next_snapshot == snapshot:
        return

    snapshot.clear()
    snapshot.update(next_snapshot)
    report = build_and_write_report(target_root, output_path, use_json)
    if report is None:
        return
    if dashboard is not None:
        dashboard.update_report(report)
    print(f"Refreshed report at {output_path} ({report.totals['processed_files']} files processed).")


def get_watch_poll_seconds() -> float:
    """Return the watch polling interval in seconds."""

    raw_value = os.environ.get("REPOINSPECTOR_WATCH_POLL_SECONDS")
    if raw_value is None:
        return 1.0
    try:
        return max(float(raw_value), 0.1)
    except ValueError:
        LOGGER.warning(
            "Ignoring invalid REPOINSPECTOR_WATCH_POLL_SECONDS value: %s",
            raw_value,
        )
        return 1.0


def get_optional_env_int(name: str) -> int | None:
    """Parse an optional positive integer environment variable."""

    raw_value = os.environ.get(name)
    if raw_value is None:
        return None
    try:
        return max(int(raw_value), 0)
    except ValueError:
        LOGGER.warning("Ignoring invalid %s value: %s", name, raw_value)
        return None


def calculate_loc(source: str, suffix: str) -> LocMetrics:
    """Calculate code, comment, and blank line counts."""

    if suffix == ".py":
        return calculate_python_loc(source)
    return calculate_script_loc(source)


def calculate_python_loc(source: str) -> LocMetrics:
    """Count Python lines of code using simple comment rules."""

    code = comments = blank = 0
    for raw_line in source.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            blank += 1
        elif stripped.startswith("#"):
            comments += 1
        else:
            code += 1
    return LocMetrics(code=code, comments=comments, blank=blank)


def calculate_script_loc(source: str) -> LocMetrics:
    """Count JS/TS lines of code using line and block comment rules."""

    code = comments = blank = 0
    in_block_comment = False

    for raw_line in source.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            blank += 1
            continue

        if in_block_comment:
            comments += 1
            if "*/" in stripped:
                in_block_comment = False
            continue

        if stripped.startswith("//"):
            comments += 1
            continue

        if stripped.startswith("/*"):
            comments += 1
            if "*/" not in stripped:
                in_block_comment = True
            continue

        code += 1

    return LocMetrics(code=code, comments=comments, blank=blank)


def find_technical_debt(source: str, relative_path: Path) -> list[DebtItem]:
    """Collect TODO, FIXME, and BUG markers."""

    debt_items: list[DebtItem] = []
    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        match = DEBT_PATTERN.search(raw_line)
        if not match:
            continue
        debt_items.append(
            DebtItem(
                path=to_report_path(relative_path),
                line_number=line_number,
                tag=match.group(1),
                text=raw_line.strip(),
            )
        )
    return debt_items


def detect_script_declaration(line: str, inside_class: bool) -> tuple[str | None, str | None]:
    """Detect whether a line defines a class, function, or class method."""

    class_match = CLASS_PATTERN.match(line)
    if class_match:
        return "class", class_match.group(1)

    if inside_class:
        for pattern in METHOD_PATTERNS:
            match = pattern.match(line)
            if match:
                name = match.group(1)
                if name not in CONTROL_KEYWORDS:
                    return "method", name

    for pattern in FUNCTION_PATTERNS:
        match = pattern.match(line)
        if match:
            return "function", match.group(1)

    return None, None


def deduplicate_definitions(definitions: list[Definition]) -> list[Definition]:
    """Remove duplicate definitions caused by overlapping regex matches."""

    unique: list[Definition] = []
    seen: set[tuple[str, str, int, str | None]] = set()
    for definition in definitions:
        key = (
            definition.name,
            definition.kind,
            definition.line_number,
            definition.parent,
        )
        if key not in seen:
            seen.add(key)
            unique.append(definition)
    return unique


def deduplicate_strings(values) -> list[str]:
    """Preserve order while removing duplicate strings."""

    unique: list[str] = []
    seen: set[str] = set()
    for value in values:
        if value not in seen:
            seen.add(value)
            unique.append(value)
    return unique


def find_leading_comment(lines: list[str], index: int) -> str | None:
    """Find a nearby leading comment block for a JS/TS declaration."""

    if index == 0:
        return None

    position = index - 1
    comment_lines: list[str] = []
    saw_comment = False

    while position >= 0:
        candidate = lines[position].strip()
        if not candidate:
            if saw_comment:
                break
            position -= 1
            continue
        if candidate.startswith("//"):
            saw_comment = True
            comment_lines.append(candidate[2:].strip())
            position -= 1
            continue
        if candidate.endswith("*/"):
            saw_comment = True
            block_lines = [candidate]
            position -= 1
            while position >= 0:
                block_lines.append(lines[position].strip())
                if lines[position].strip().startswith("/*"):
                    break
                position -= 1
            cleaned = [clean_block_comment_line(line) for line in reversed(block_lines)]
            return " ".join(part for part in cleaned if part).strip() or None
        break

    if not comment_lines:
        return None
    comment_lines.reverse()
    return " ".join(part for part in comment_lines if part).strip() or None


def clean_block_comment_line(line: str) -> str:
    """Normalize a single block-comment line."""

    cleaned = line.strip()
    cleaned = cleaned.removeprefix("/*").removesuffix("*/").strip()
    cleaned = cleaned.removeprefix("*").strip()
    return cleaned


def sanitize_line_for_braces(line: str) -> str:
    """Remove simple comments and quoted strings before counting braces."""

    sanitized = re.sub(r"//.*", "", line)
    sanitized = re.sub(r"/\*.*?\*/", "", sanitized)
    sanitized = re.sub(r"'(?:\\.|[^'\\])*'", "''", sanitized)
    sanitized = re.sub(r'"(?:\\.|[^"\\])*"', '""', sanitized)
    sanitized = re.sub(r"`(?:\\.|[^`\\])*`", "``", sanitized)
    return sanitized


def summary_from_text(text: str | None) -> str | None:
    """Collapse docstrings or comments into a single sentence."""

    if not text:
        return None
    cleaned = re.sub(r"\s+", " ", text).strip(" .")
    if not cleaned:
        return None
    sentence = re.split(r"(?<=[.!?])\s", cleaned, maxsplit=1)[0].strip()
    if sentence and sentence[-1] not in ".!?":
        sentence = f"{sentence}."
    return sentence


def infer_summary(name: str, kind: str) -> str:
    """Infer a simple one-line summary from an identifier."""

    if kind == "class":
        return f"Represents {identifier_to_phrase(name)}."
    if name == "__init__":
        return "Initializes the class instance."
    if name.startswith("__") and name.endswith("__"):
        return f"Provides {name} special behavior."

    words = split_identifier(name.lstrip("#"))
    if not words:
        return "Implements application logic."

    first = words[0].lower()
    rest = words[1:]
    subject = " ".join(rest) if rest else identifier_to_phrase(name)

    templates = {
        "build": "Builds {subject}.",
        "calculate": "Calculates {subject}.",
        "check": "Checks {subject}.",
        "collect": "Collects {subject}.",
        "create": "Creates {subject}.",
        "delete": "Deletes {subject}.",
        "discover": "Discovers {subject}.",
        "extract": "Extracts {subject}.",
        "fetch": "Fetches {subject}.",
        "find": "Finds {subject}.",
        "format": "Formats {subject}.",
        "generate": "Generates {subject}.",
        "get": "Gets {subject}.",
        "handle": "Handles {subject}.",
        "load": "Loads {subject}.",
        "match": "Matches {subject}.",
        "parse": "Parses {subject}.",
        "process": "Processes {subject}.",
        "read": "Reads {subject}.",
        "render": "Renders {subject}.",
        "resolve": "Resolves {subject}.",
        "scan": "Scans {subject}.",
        "set": "Sets {subject}.",
        "summarize": "Summarizes {subject}.",
        "transform": "Transforms {subject}.",
        "update": "Updates {subject}.",
        "validate": "Validates {subject}.",
        "walk": "Walks {subject}.",
        "write": "Writes {subject}.",
    }
    if first in {"is", "has", "can", "should"}:
        return f"Checks whether {subject}."
    if first in templates:
        return templates[first].format(subject=subject or identifier_to_phrase(name))
    return f"Handles {identifier_to_phrase(name)}."


def split_identifier(name: str) -> list[str]:
    """Split an identifier into component words."""

    normalized = name.replace("-", "_")
    parts: list[str] = []
    for chunk in normalized.split("_"):
        if not chunk:
            continue
        parts.extend(re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|\d+|[A-Z]+", chunk))
    return [part.lower() for part in parts]


def identifier_to_phrase(name: str) -> str:
    """Convert an identifier into a readable phrase."""

    words = split_identifier(name)
    if not words:
        return name
    return " ".join(words)


class DashboardController:
    """Tkinter dashboard wrapper with live-update support."""

    def __init__(self, report: ProjectReport) -> None:
        import tkinter as tk
        from tkinter import scrolledtext, ttk

        self._tk = tk
        self._ttk = ttk
        self._scrolledtext = scrolledtext
        self.root = tk.Tk()
        self.root.title("RepoInspector Dashboard")
        self.root.geometry("1180x800")
        self.root.minsize(960, 680)
        self.root.configure(bg="#EEF2F7")

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", font=(UI_FONT_FAMILY, 11))
        style.configure("Dashboard.TFrame", background="#EEF2F7")
        style.configure("Shell.TFrame", background="#FFFFFF")
        style.configure("Card.TFrame", background="#F8F9FA", borderwidth=1, relief="solid")
        style.configure("Panel.TFrame", background="#FFFFFF", borderwidth=1, relief="solid")
        style.configure(
            "Header.TLabel",
            background="#FFFFFF",
            foreground="#101828",
            font=(UI_FONT_FAMILY, 26, "bold"),
        )
        style.configure(
            "Subheader.TLabel",
            background="#FFFFFF",
            foreground="#667085",
            font=(UI_FONT_FAMILY, 11),
        )
        style.configure(
            "CardTitle.TLabel",
            background="#F8F9FA",
            foreground="#667085",
            font=(UI_FONT_FAMILY, 10, "bold"),
        )
        style.configure(
            "CardValue.TLabel",
            background="#F8F9FA",
            foreground="#101828",
            font=(UI_FONT_FAMILY, 21, "bold"),
        )
        style.configure(
            "PanelTitle.TLabel",
            background="#FFFFFF",
            foreground="#101828",
            font=(UI_FONT_FAMILY, 13, "bold"),
        )
        style.configure(
            "Body.TLabel",
            background="#FFFFFF",
            foreground="#475467",
            font=(UI_FONT_FAMILY, 11),
        )

        container = ttk.Frame(self.root, padding=24, style="Dashboard.TFrame")
        container.pack(fill="both", expand=True)

        shell = ttk.Frame(container, padding=24, style="Shell.TFrame")
        shell.pack(fill="both", expand=True)

        header_frame = ttk.Frame(shell, style="Shell.TFrame")
        header_frame.pack(fill="x")
        ttk.Label(header_frame, text="RepoInspector Dashboard", style="Header.TLabel").pack(anchor="w")
        self.subtitle_label = ttk.Label(header_frame, style="Subheader.TLabel")
        self.subtitle_label.pack(anchor="w", pady=(6, 0))

        stats_frame = ttk.Frame(shell, style="Shell.TFrame")
        stats_frame.pack(fill="x", pady=(20, 18))
        self.stat_labels: dict[str, object] = {}
        for column, label in enumerate(("Total Files", "Total Lines", "Code Lines", "Comment Lines")):
            card = ttk.Frame(stats_frame, padding=(18, 18), style="Card.TFrame")
            card.grid(row=0, column=column, sticky="nsew", padx=(0, 14 if column < 3 else 0))
            stats_frame.columnconfigure(column, weight=1)
            ttk.Label(card, text=label, style="CardTitle.TLabel").pack(anchor="w")
            value_label = ttk.Label(card, style="CardValue.TLabel")
            value_label.pack(anchor="w", pady=(10, 0))
            self.stat_labels[label] = value_label

        ratio_card = ttk.Frame(shell, padding=(18, 18), style="Card.TFrame")
        ratio_card.pack(fill="x", pady=(0, 18))
        ttk.Label(ratio_card, text="Code vs. Comment Breakdown", style="PanelTitle.TLabel").pack(anchor="w")
        self.ratio_label = ttk.Label(
            ratio_card,
            style="Body.TLabel",
            justify="left",
            anchor="w",
            wraplength=1040,
        )
        self.ratio_label.pack(anchor="w", pady=(10, 0), fill="x")

        panels = ttk.Panedwindow(shell, orient="horizontal")
        panels.pack(fill="both", expand=True)

        debt_panel = ttk.Frame(panels, padding=18, style="Panel.TFrame")
        tree_panel = ttk.Frame(panels, padding=18, style="Panel.TFrame")
        panels.add(debt_panel, weight=3)
        panels.add(tree_panel, weight=2)

        ttk.Label(debt_panel, text="Technical Debt Tracker", style="PanelTitle.TLabel").pack(anchor="w")
        self.debt_text = scrolledtext.ScrolledText(
            debt_panel,
            wrap="word",
            font=(UI_MONO_FAMILY, 11),
            background="#FFFFFF",
            foreground="#101828",
            relief="flat",
            borderwidth=0,
            insertbackground="#101828",
            padx=12,
            pady=12,
        )
        self.debt_text.pack(fill="both", expand=True, pady=(12, 0))

        ttk.Label(tree_panel, text="Folder Tree", style="PanelTitle.TLabel").pack(anchor="w")
        self.tree_text = scrolledtext.ScrolledText(
            tree_panel,
            wrap="none",
            font=(UI_MONO_FAMILY, 11),
            background="#FFFFFF",
            foreground="#101828",
            relief="flat",
            borderwidth=0,
            insertbackground="#101828",
            padx=12,
            pady=12,
        )
        self.tree_text.pack(fill="both", expand=True, pady=(12, 0))

        self.update_report(report)
        configure_dashboard_auto_close(self.root, LOGGER)

    def update_report(self, report: ProjectReport) -> None:
        """Refresh the GUI with a new report."""

        self.subtitle_label.configure(text=f"Report generated for {report.target_directory}")
        self.stat_labels["Total Files"].configure(text=str(report.totals["total_files"]))
        self.stat_labels["Total Lines"].configure(text=str(report.totals["loc_total"]))
        self.stat_labels["Code Lines"].configure(text=str(report.totals["loc_code"]))
        self.stat_labels["Comment Lines"].configure(text=str(report.totals["loc_comments"]))
        self.ratio_label.configure(text=build_code_comment_breakdown(report))
        replace_text_widget(self.debt_text, build_technical_debt_text(report))
        replace_text_widget(self.tree_text, report.folder_tree)

    def start_watch(self, callback, interval_ms: int, max_cycles: int | None = None) -> None:
        """Start polling from the GUI event loop."""

        state = {"cycles": 0}

        def tick() -> None:
            if not self.root.winfo_exists():
                return
            callback()
            state["cycles"] += 1
            if max_cycles is not None and state["cycles"] >= max_cycles:
                self.root.after(0, self.root.destroy)
                return
            self.root.after(interval_ms, tick)

        self.root.after(interval_ms, tick)

    def run(self) -> None:
        """Run the GUI event loop."""

        self.root.mainloop()


def create_gui_dashboard(report: ProjectReport) -> DashboardController | None:
    """Create a tkinter dashboard when the environment supports it."""

    try:
        return DashboardController(report)
    except ImportError as exc:
        LOGGER.warning("Tkinter is not available for GUI mode: %s", exc)
        return None
    except Exception as exc:  # noqa: BLE001
        if exc.__class__.__name__ == "TclError":
            LOGGER.warning("Tkinter GUI could not start in this environment: %s", exc)
            return None
        raise


def configure_dashboard_auto_close(root, logger: logging.Logger) -> None:
    """Apply the optional auto-close testing hook."""

    auto_close_ms = os.environ.get("REPOINSPECTOR_GUI_AUTOCLOSE_MS")
    if auto_close_ms is None:
        return
    try:
        root.after(max(int(auto_close_ms), 1), root.destroy)
    except ValueError:
        logger.warning(
            "Ignoring invalid REPOINSPECTOR_GUI_AUTOCLOSE_MS value: %s",
            auto_close_ms,
        )


def replace_text_widget(widget, text: str) -> None:
    """Replace the full contents of a text widget."""

    widget.configure(state="normal")
    widget.delete("1.0", "end")
    widget.insert("1.0", text)
    widget.configure(state="disabled")


def build_code_comment_breakdown(report: ProjectReport) -> str:
    """Build a short summary of code and comment proportions."""

    code_lines = report.totals["loc_code"]
    comment_lines = report.totals["loc_comments"]
    total_non_blank = code_lines + comment_lines
    if total_non_blank == 0:
        return "No non-blank lines were detected in the scanned source files."
    code_pct = (code_lines / total_non_blank) * 100
    comment_pct = (comment_lines / total_non_blank) * 100
    return (
        f"{code_lines} code lines ({code_pct:.1f}%) and "
        f"{comment_lines} comment lines ({comment_pct:.1f}%) "
        f"across {report.totals['total_files']} scanned files."
    )


def build_technical_debt_text(report: ProjectReport) -> str:
    """Format project-wide technical debt items for the GUI."""

    if not report.technical_debt:
        return "No TODO, FIXME, or BUG markers found."
    return "\n\n".join(
        f"{item.tag}  {item.path}:{item.line_number}\n{item.text}"
        for item in report.technical_debt
    )


def render_markdown(report: ProjectReport) -> str:
    """Render markdown for the full project report."""

    lines = [
        "# Repository Summary",
        "",
        f"- Target directory: `{report.target_directory}`",
        f"- Generated: `{report.generated_at}`",
        f"- Processed files: `{report.totals['processed_files']}`",
        f"- Skipped files: `{report.totals['skipped_files']}`",
        f"- Total definitions: `{report.totals['definitions']}`",
        f"- Technical debt items: `{report.totals['technical_debt_items']}`",
        f"- LoC totals: `code={report.totals['loc_code']}`, `comments={report.totals['loc_comments']}`, `blank={report.totals['loc_blank']}`",
        "",
        "## Folder Layout",
        "",
        "```text",
        report.folder_tree,
        "```",
        "",
        "## Internal Dependency Map",
        "",
    ]

    if report.dependency_map:
        for path, dependencies in sorted(report.dependency_map.items()):
            lines.append(f"- `{path}` -> {', '.join(f'`{dependency}`' for dependency in dependencies)}")
    else:
        lines.append("No internal file dependencies were detected.")

    lines.extend(["", "## Technical Debt Tracker", ""])
    if report.technical_debt:
        for item in report.technical_debt:
            lines.append(f"- `{item.path}:{item.line_number}` [{item.tag}] {item.text}")
    else:
        lines.append("No TODO, FIXME, or BUG markers found.")

    lines.extend(["", "## Processed Files", ""])
    if not report.processed_files:
        lines.append("No supported source files were successfully processed.")
        lines.append("")
    else:
        for analysis in sorted(report.processed_files, key=lambda item: to_report_path(item.path)):
            lines.append(f"### `{to_report_path(analysis.path)}`")
            lines.append("")
            lines.append(f"- Language: {analysis.language}")
            lines.append(
                "- Git: "
                + (
                    f"{analysis.git.author} on {analysis.git.last_modified}"
                    if analysis.git.author and analysis.git.last_modified
                    else "No git history available."
                )
            )
            lines.append(
                f"- LoC: code `{analysis.loc.code}`, comments `{analysis.loc.comments}`, blank `{analysis.loc.blank}`, total `{analysis.loc.total}`"
            )
            if analysis.internal_dependencies:
                lines.append(
                    "- Internal dependencies: "
                    + ", ".join(f"`{dependency}`" for dependency in analysis.internal_dependencies)
                )
            else:
                lines.append("- Internal dependencies: None")
            if analysis.technical_debt:
                lines.append(
                    "- Technical debt markers: "
                    + ", ".join(
                        f"`{item.tag}` at line {item.line_number}" for item in analysis.technical_debt
                    )
                )
            else:
                lines.append("- Technical debt markers: None")
            lines.append(f"- Definitions found: {len(analysis.definitions)}")
            if analysis.definitions:
                lines.append("")
                lines.append("#### Definitions")
                lines.append("")
                for definition in analysis.definitions:
                    lines.append(
                        f"- `{definition.display_name}` ({definition.kind}, line {definition.line_number}): {definition.summary}"
                    )
            else:
                lines.append("- No function or class definitions found.")
            lines.append("")

    lines.append("## Skipped Files")
    lines.append("")
    if not report.skipped_files:
        lines.append("No files were skipped.")
    else:
        for skipped in sorted(report.skipped_files, key=lambda item: item.path):
            lines.append(f"- `{skipped.path}` ({skipped.language}): {skipped.error}")
    lines.append("")
    return "\n".join(lines)


def render_json(report: ProjectReport) -> str:
    """Render the full project report as JSON."""

    return json.dumps(project_report_to_dict(report), indent=2) + "\n"


def project_report_to_dict(report: ProjectReport) -> dict[str, object]:
    """Convert a project report into JSON-safe primitives."""

    return {
        "target_directory": report.target_directory,
        "generated_at": report.generated_at,
        "folder_tree": report.folder_tree,
        "dependency_map": report.dependency_map,
        "totals": report.totals,
        "technical_debt": [asdict(item) for item in report.technical_debt],
        "processed_files": [file_analysis_to_dict(analysis) for analysis in report.processed_files],
        "skipped_files": [asdict(skipped) for skipped in report.skipped_files],
    }


def file_analysis_to_dict(analysis: FileAnalysis) -> dict[str, object]:
    """Convert a file analysis into JSON-safe primitives."""

    return {
        "path": to_report_path(analysis.path),
        "language": analysis.language,
        "git": asdict(analysis.git),
        "loc": {
            "code": analysis.loc.code,
            "comments": analysis.loc.comments,
            "blank": analysis.loc.blank,
            "total": analysis.loc.total,
        },
        "internal_dependencies": analysis.internal_dependencies,
        "technical_debt": [asdict(item) for item in analysis.technical_debt],
        "definitions": [
            {
                "name": definition.name,
                "display_name": definition.display_name,
                "kind": definition.kind,
                "line_number": definition.line_number,
                "summary": definition.summary,
                "parent": definition.parent,
            }
            for definition in analysis.definitions
        ],
        "error": analysis.error,
    }
