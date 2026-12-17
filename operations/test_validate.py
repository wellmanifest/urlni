"""Conformance cases for the URLNI descriptor and its documented example."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from validate import validate


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = {
    "schema": "wellmanifest.urlni/address/v1",
    "scope": "scope://example.org/acme/inference/lab",
    "url": "https://api.example.org",
    "urn": "urn:example:model:qwen3.5%3A4b",
    "uri": "proc://device/node-01/llm/chat/v1",
}


class AddressTest(unittest.TestCase):
    def test_scopes_and_local_origins(self):
        for suffix, origin in [
            ("", "https://api.example.org"),
            ("/lab", "http://127.0.0.1:11433"),
            ("/lab/anna", "http://[::1]:11433"),
        ]:
            with self.subTest(suffix=suffix, origin=origin):
                validate({**EXAMPLE, "scope": "scope://example.org/acme/inference" + suffix, "url": origin})

    def test_declared_example(self):
        prose = (ROOT / "docs/information/addressing-workflow.md").read_text(encoding="utf-8")
        example = json.loads(prose.split("```json\n")[1].split("```")[0])
        self.assertEqual(example, EXAMPLE)
        validate(example)

    def test_invalid_descriptors(self):
        for field, value, code in [
            ("schema", "unexpected/v2", "URLNI-SHAPE"),
            ("scope", "scope://example.org/acme", "URLNI-SCOPE"),
            ("scope", "scope://example.org/acme/inference//anna", "URLNI-SCOPE"),
            ("scope", "scope://example..org/acme/inference", "URLNI-SCOPE"),
            ("scope", "scope://example.org/acme-/inference", "URLNI-SCOPE"),
            ("url", "https://user:password@api.example.org", "URLNI-URL"),
            ("url", "https://api.example.org/path", "URLNI-URL"),
            ("url", "https://api.example.org?x=sample", "URLNI-URL"),
            ("url", "https://api.example.org:65536", "URLNI-URL"),
            ("url", "http://999.0.0.1", "URLNI-URL"),
            ("urn", "urn:example:model:qwen3.5%3a4b", "URLNI-URN"),
            ("urn", "urn:example:model:d1#debug", "URLNI-URN"),
            ("urn", "urn:example:model:sk-placeholder", "URLNI-SECRET"),
            ("uri", "https://api.example.org/v1/chat/completions", "URLNI-URI"),
            ("uri", "proc://device/node-01/../chat", "URLNI-URI"),
            ("uri", "proc://device/node-01/chat?x=sample", "URLNI-URI"),
        ]:
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, code):
                validate({**EXAMPLE, field: value})
        with self.assertRaisesRegex(ValueError, "URLNI-SHAPE"):
            validate({**EXAMPLE, "unsupported": "value"})

    def test_cli_accepts_example_and_rejects_duplicate_members(self):
        command = [sys.executable, str(ROOT / "operations/validate.py"), "-"]
        encoded = json.dumps(EXAMPLE)
        valid = subprocess.run(command, input=encoded, text=True, capture_output=True, check=True)
        self.assertEqual(valid.stdout.strip(), "URLNI address valid")
        invalid = subprocess.run(
            command, input='{"url":"redacted", ' + encoded[1:], text=True, capture_output=True, check=False
        )
        self.assertEqual(invalid.returncode, 2)
        self.assertIn("duplicate JSON member", invalid.stderr)
        self.assertNotIn("redacted", invalid.stderr)


if __name__ == "__main__":
    unittest.main()
