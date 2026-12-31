import json
import os
import subprocess
import sys
import unittest

from tests.base import TempHomeCase

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class CliTests(TempHomeCase):
    def run_cli(self, *args, input_text=None):
        env = dict(os.environ)
        env["WAJEEZ_HOME"] = self.home
        env["PYTHONPATH"] = ROOT
        return subprocess.run(
            [sys.executable, "-m", "wajeez", *args],
            cwd=ROOT, env=env, capture_output=True, text=True, input=input_text,
        )

    def test_version(self):
        result = self.run_cli("version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("wajeez", result.stdout)

    def test_compile_from_arguments(self):
        result = self.run_cli("--no-history", "write a python script that cleans an excel file")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--- prompt ---", result.stdout)
        self.assertIn("tokens", result.stdout)

    def test_compile_from_stdin(self):
        result = self.run_cli("--no-history", input_text="please write a python script, thanks")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Task:", result.stdout)

    def test_compile_json(self):
        result = self.run_cli("--json", "--no-history", "اكتب سكربت بايثون")
        payload = json.loads(result.stdout)
        self.assertIn("prompt", payload)
        self.assertLessEqual(payload["after"], payload["before"] + 40)

    def test_quiet_prints_only_the_prompt(self):
        result = self.run_cli("--quiet", "--no-history", "اكتب سكربت بايثون")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("--- prompt ---", result.stdout)
        self.assertIn("Task:", result.stdout)

    def test_models(self):
        result = self.run_cli("models")
        self.assertEqual(result.returncode, 0)
        self.assertIn("coding", result.stdout)
        self.assertIn("vision", result.stdout)

    def test_models_one_task(self):
        result = self.run_cli("models", "--task", "vision")
        self.assertEqual(result.returncode, 0)
        self.assertIn("vision", result.stdout)

    def test_glossary_list(self):
        result = self.run_cli("glossary")
        self.assertEqual(result.returncode, 0)
        self.assertIn("terms", result.stdout)

    def test_glossary_add_and_use(self):
        added = self.run_cli("glossary", "add", "تست كيس", "test case")
        self.assertEqual(added.returncode, 0, added.stderr)
        compiled = self.run_cli("--quiet", "--no-history", "اكتب تست كيس")
        self.assertIn("test case", compiled.stdout)

    def test_doctor(self):
        result = self.run_cli("doctor")
        self.assertEqual(result.returncode, 0)
        self.assertIn("network", result.stdout)

    def test_history_empty_then_filled(self):
        empty = self.run_cli("history")
        self.assertIn("no runs yet", empty.stdout)
        self.run_cli("--quiet", "write a script")
        filled = self.run_cli("history")
        self.assertIn("coding", filled.stdout)

    def test_library_flow(self):
        self.run_cli("--quiet", "--no-history", "--save", "mine", "اكتب سكربت بايثون")
        listed = self.run_cli("library")
        self.assertIn("mine", listed.stdout)
        shown = self.run_cli("library", "show", "mine")
        self.assertIn("Task:", shown.stdout)

    def test_missing_file_is_a_clean_error(self):
        result = self.run_cli("compile", "-f", "/nope/missing.txt")
        self.assertEqual(result.returncode, 1)
        self.assertIn("error:", result.stderr)

    def test_help(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("offline", result.stdout)


if __name__ == "__main__":
    unittest.main()
