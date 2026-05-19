"""Tests for the RepoInspector CLI."""

from __future__ import annotations

import json
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from repoinspector.cli import main, to_report_path


class RepoInspectorCliTests(unittest.TestCase):
    """Exercise the upgraded repository report behaviors."""

    def test_generates_markdown_with_tree_dependencies_metrics_and_git_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            repo_root = self._build_sample_project(root)
            self._initialize_git_repo(repo_root)

            exit_code = main([str(repo_root)])

            self.assertEqual(exit_code, 0)
            summary = (repo_root / "SUMMARY.md").read_text(encoding="utf-8")

            self.assertIn("## Folder Layout", summary)
            self.assertIn("sample_repo/", summary)
            self.assertIn("src/", summary)
            self.assertNotIn("scratch/", summary)
            self.assertNotIn("ignored_local.py", summary)
            self.assertIn("## Internal Dependency Map", summary)
            self.assertIn("`src/main.py` -> `src/helpers.py`", summary)
            self.assertIn("`web/index.ts` -> `web/util.ts`", summary)
            self.assertIn("## Technical Debt Tracker", summary)
            self.assertIn("[TODO]", summary)
            self.assertIn("[FIXME]", summary)
            self.assertIn("[BUG]", summary)
            self.assertIn("LoC: code `6`, comments `1`, blank `3`, total `10`", summary)
            self.assertIn("Git: Test User on", summary)
            self.assertIn("`AppRunner.run`", summary)
            self.assertNotIn("ignored.js", summary)

    def test_exports_json_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            repo_root = self._build_sample_project(root)
            output_path = repo_root / "report.json"

            exit_code = main([str(repo_root), "--json", "--output", str(output_path)])

            self.assertEqual(exit_code, 0)
            payload = json.loads(output_path.read_text(encoding="utf-8"))

            self.assertEqual(payload["totals"]["processed_files"], 5)
            self.assertEqual(payload["totals"]["technical_debt_items"], 3)
            self.assertIn("src/main.py", payload["dependency_map"])
            self.assertEqual(payload["dependency_map"]["src/main.py"], ["src/helpers.py"])
            self.assertEqual(payload["dependency_map"]["web/index.ts"], ["web/util.ts"])
            processed = {item["path"]: item for item in payload["processed_files"]}
            self.assertNotIn("ignored_local.py", processed)
            self.assertEqual(processed["src/main.py"]["loc"]["comments"], 1)
            self.assertEqual(processed["src/main.py"]["loc"]["blank"], 3)
            self.assertEqual(processed["src/main.py"]["git"]["author"], None)
            self.assertEqual(processed["web/index.ts"]["definitions"][0]["name"], "bootApp")

    def test_reports_skipped_files_for_parse_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "broken.py").write_text("def broken(:\n", encoding="utf-8")

            exit_code = main([str(root)])

            self.assertEqual(exit_code, 0)
            summary = (root / "SUMMARY.md").read_text(encoding="utf-8")
            self.assertIn("Skipped files: `1`", summary)
            self.assertIn("`broken.py` (Python): Unable to parse file", summary)

    def test_gui_flag_launches_dashboard_hook(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            repo_root = self._build_sample_project(root)
            fake_dashboard = Mock()

            with patch("repoinspector.cli.create_gui_dashboard", return_value=fake_dashboard) as mock_gui:
                exit_code = main([str(repo_root), "--gui"])

            self.assertEqual(exit_code, 0)
            self.assertTrue((repo_root / "SUMMARY.md").exists())
            mock_gui.assert_called_once()
            fake_dashboard.run.assert_called_once()

    def test_watch_flag_uses_watch_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            repo_root = self._build_sample_project(root)

            with patch("repoinspector.cli.run_watch_mode", return_value=0) as mock_watch:
                exit_code = main([str(repo_root), "--watch"])

            self.assertEqual(exit_code, 0)
            self.assertTrue((repo_root / "SUMMARY.md").exists())
            mock_watch.assert_called_once()

    def test_report_path_normalization_uses_forward_slashes(self) -> None:
        self.assertEqual(
            to_report_path(("src", "nested", "module.py")),
            "src/nested/module.py",
        )

    def _build_sample_project(self, root: Path) -> Path:
        root = root / "sample_repo"
        root.mkdir()
        (root / "src").mkdir()
        (root / "web").mkdir()
        (root / "node_modules").mkdir()
        (root / "scratch").mkdir()

        (root / ".gitignore").write_text(
            textwrap.dedent(
                """
                scratch/
                ignored_local.py
                """
            ).strip()
            + "\n",
            encoding="utf-8",
        )

        (root / "src" / "__init__.py").write_text("", encoding="utf-8")

        (root / "src" / "helpers.py").write_text(
            textwrap.dedent(
                """
                def parse_config():
                    \"\"\"Parse the project configuration.\"\"\"
                    return {}
                """
            ).strip()
            + "\n",
            encoding="utf-8",
        )
        (root / "src" / "main.py").write_text(
            textwrap.dedent(
                """
                from .helpers import parse_config

                # TODO: replace placeholder runner
                class AppRunner:
                    def run(self):
                        return parse_config()


                def build_report():
                    return AppRunner().run()
                """
            ).strip()
            + "\n",
            encoding="utf-8",
        )
        (root / "web" / "util.ts").write_text(
            textwrap.dedent(
                """
                export function buildClient() {
                  return "client";
                }
                """
            ).strip()
            + "\n",
            encoding="utf-8",
        )
        (root / "web" / "index.ts").write_text(
            textwrap.dedent(
                """
                import { buildClient } from "./util";

                // FIXME: tighten browser bootstrap
                export function bootApp() {
                  return buildClient();
                }

                // BUG: remove demo fallback
                export class WebRunner {
                  run() {
                    return bootApp();
                  }
                }
                """
            ).strip()
            + "\n",
            encoding="utf-8",
        )
        (root / "node_modules" / "ignored.js").write_text(
            "export function ignored() {}\n",
            encoding="utf-8",
        )
        (root / "ignored_local.py").write_text(
            "def ignored_local():\n    return True\n",
            encoding="utf-8",
        )
        (root / "scratch" / "ignored.ts").write_text(
            "export function ignoredScratch() { return true; }\n",
            encoding="utf-8",
        )
        return root

    def _initialize_git_repo(self, repo_root: Path) -> None:
        self._run_git(repo_root, "init")
        self._run_git(repo_root, "config", "user.name", "Test User")
        self._run_git(repo_root, "config", "user.email", "test@example.com")
        self._run_git(repo_root, "add", ".")
        self._run_git(repo_root, "commit", "-m", "Initial sample commit")

    def _run_git(self, cwd: Path, *args: str) -> None:
        subprocess.run(
            ["git", *args],
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True,
        )


if __name__ == "__main__":
    unittest.main()
