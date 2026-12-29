import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class JsonFlagTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.env = dict(os.environ, MUTEXCC_HOME=directory.name, MUTEXCC_AGENT="test")

    def cli(self, *args):
        return subprocess.check_output(
            [sys.executable, str(Path(__file__).with_name("mutexcc.py")), *args],
            env=self.env, text=True,
        ).strip()

    def test_status_accepts_either_position_and_defaults_to_text(self):
        self.assertEqual(self.cli("status"), "no locks held")
        self.assertEqual(json.loads(self.cli("--json", "status")), [])
        self.assertEqual(json.loads(self.cli("status", "--json")), [])

    def test_json_after_path_and_command_options(self):
        self.assertTrue(json.loads(self.cli("check", ".", "--json"))["free"])
        self.assertTrue(json.loads(self.cli("acquire", ".", "--no-block", "--json"))["ok"])
        self.assertEqual(json.loads(self.cli("release", "--all", "--json"))["released"], 1)
        self.assertEqual(json.loads(self.cli("gc", "--json")), {"pruned": 0})
