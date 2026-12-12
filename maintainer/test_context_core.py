"""Tests of the core library skills/context/context_core (slice S1 of context-core).

Expected values come from the spec context-log: the eleven envelope fields, `v` is 1,
the fields of the type are in `body`, and `run` is the folder name.
Assumptions: `type_v` is checked as a positive integer (the spec gives no number);
`append` returns the record as a dict.
"""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "context"))

ENVELOPE = {"v", "id", "at", "run", "phase", "type", "type_v", "by", "source", "about", "body"}


class AppendEnvelopeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)

    def last_line(self):
        with open(os.path.join(self.run_dir, "log.jsonl"), encoding="utf-8") as f:
            return json.loads(f.read().splitlines()[-1])

    def test_written_record_has_the_whole_envelope(self):
        import context_core
        context_core.append(self.run_dir, "want", {"text": "Keep wombats", "idea": True}, by="owner")
        line = self.last_line()
        self.assertEqual(set(line), ENVELOPE)
        self.assertEqual(line["v"], 1)
        self.assertIsInstance(line["type_v"], int)
        self.assertGreaterEqual(line["type_v"], 1)
        self.assertEqual(line["type"], "want")
        self.assertEqual(line["body"], {"text": "Keep wombats", "idea": True})

    def test_run_field_holds_the_folder_name(self):
        import context_core
        context_core.append(self.run_dir, "want", {"text": "Keep wombats"}, by="agent")
        self.assertEqual(self.last_line()["run"], "my-run")

    def test_append_returns_the_record_that_was_written(self):
        import context_core
        record = context_core.append(self.run_dir, "want", {"text": "Keep wombats"}, by="agent")
        self.assertEqual(record, self.last_line())


if __name__ == "__main__":
    unittest.main()
