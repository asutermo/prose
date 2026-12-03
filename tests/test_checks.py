"""Regression tests for the public guardrail and style checkers."""

import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import check_prose, ste_check


class ScannerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.blocklist = self.root / "scripts" / "private-blocklist.local"
        self.blocklist.parent.mkdir()
        self.enterContext(mock.patch.object(check_prose, "REPO", str(self.root)))
        self.enterContext(mock.patch.object(check_prose, "BLOCKLIST_PATH", str(self.blocklist)))

    def run_main(self, sync: bool = False) -> tuple[int, str]:
        output = io.StringIO()
        argv = ["check_prose.py"] + (["--sync"] if sync else [])
        with mock.patch("sys.argv", argv), contextlib.redirect_stdout(output):
            status = check_prose.main()
        return status, output.getvalue()

    def test_public_output_redacts_matches_and_blocklist_entries(self) -> None:
        cases = [
            ("aws-access-key", "AKIA" + "A" * 16),
            ("github-token", "gh" + "p_" + "B" * 24),
            ("openai-key", "sk" + "-" + "C" * 24),
            ("slack-token", "xox" + "b-" + "D" * 16),
            ("private-key-block", "-----BEGIN " + "RSA PRIVATE KEY-----"),
            ("bearer-token", "bearer " + "E" * 30),
            ("generic-assignment", "password=" + "F" * 24),
        ]
        private_entry = "private-" + "project-" + "sentinel"
        self.blocklist.write_text(private_entry + "\n", encoding="utf-8")
        text = "\n".join(value for _, value in cases) + "\n" + private_entry.upper()
        (self.root / "sample.txt").write_text(text, encoding="utf-8")
        status, output = self.run_main()
        self.assertEqual(status, 1)
        for number, (label, value) in enumerate(cases, 1):
            with self.subTest(label=label):
                self.assertIn(f"sample.txt:{number}  secret-shaped: {label}", output)
                self.assertNotIn(value[:24], output)
        self.assertIn("sample.txt:8  forbidden content", output)
        self.assertNotIn(private_entry.lower(), output.lower())

    def test_unreadable_input_fails_without_exception_contents(self) -> None:
        path = self.root / "unreadable.txt"
        path.write_text("Text.", encoding="utf-8")
        with mock.patch.object(check_prose, "open", side_effect=PermissionError("sensitive-detail")):
            status, output = self.run_main()
        self.assertEqual(status, 1)
        self.assertIn("unreadable.txt: unable to read", output)
        self.assertNotIn("sensitive-detail", output)

    def test_missing_blocklist_warns_and_still_scans(self) -> None:
        (self.root / "sample.txt").write_text("sk" + "-" + "G" * 24, encoding="utf-8")
        status, output = self.run_main()
        self.assertEqual(status, 1)
        self.assertIn("WARNING no scripts/private-blocklist.local", output)
        self.assertIn("secret-shaped: openai-key", output)

    def test_requested_sync_without_target_fails(self) -> None:
        with mock.patch.dict(os.environ, {"HERMES_SKILLS_DIR": ""}), mock.patch.object(check_prose.os.path, "isdir", return_value=False):
            status, output = self.run_main(sync=True)
        self.assertEqual(status, 1)
        self.assertIn("sync: no installed skill copy found", output)

    def test_explicit_missing_sync_target_fails(self) -> None:
        with mock.patch.dict(os.environ, {"HERMES_SKILLS_DIR": str(self.root / "absent")}):
            status, output = self.run_main(sync=True)
        self.assertEqual(status, 1)
        self.assertIn("sync:", output)

    def test_sync_includes_scanner_and_redacts_drift(self) -> None:
        self.assertIn("scripts/check_prose.py", check_prose.SYNC_PAIRS)
        installed = self.root / "installed"
        for rel in check_prose.SYNC_PAIRS:
            for root in (self.root, installed):
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("Same text.\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"HERMES_SKILLS_DIR": str(installed)}):
            self.assertEqual(check_prose.check_sync(), [])
            scanner = installed / "scripts" / "check_prose.py"
            changed = "private-" + "drift-" + "sentinel"
            scanner.write_text(changed, encoding="utf-8")
            status, output = self.run_main(sync=True)
            self.assertEqual(status, 1)
            self.assertIn("sync: differs: scripts/check_prose.py", output)
            self.assertNotIn(changed, output)
            scanner.unlink()
            self.assertEqual(check_prose.check_sync(), ["sync: installed copy missing: scripts/check_prose.py"])
            (self.root / "scripts" / "check_prose.py").unlink()
            self.assertEqual(check_prose.check_sync(), ["sync: repo file missing: scripts/check_prose.py"])

    def test_scanner_and_tests_scan_clean_without_exemption(self) -> None:
        source_root = Path(__file__).resolve().parents[1]
        scanner = self.root / "scripts" / "check_prose.py"
        scanner.write_text((source_root / "scripts" / "check_prose.py").read_text(encoding="utf-8"), encoding="utf-8")
        (self.root / "test_checks.py").write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
        status, output = self.run_main()
        self.assertEqual(status, 0, output)
        with scanner.open("a", encoding="utf-8") as handle:
            handle.write("\n# " + "sk" + "-" + "H" * 24 + "\n")
        status, output = self.run_main()
        self.assertEqual(status, 1)
        self.assertIn("scripts/check_prose.py:", output)


class ModalAdviceTests(unittest.TestCase):
    def test_strict_modal_advice_preserves_meaning(self) -> None:
        cases = {
            "may": ("You may leave.", ("permission", "uncertainty")),
            "might": ("The request might fail.", ("uncertainty",)),
            "could": ("The request could fail.", ("ability", "permission", "uncertainty", "conditions")),
            "should": ("You should save a copy.", ("advice", "expectation")),
            "shall": ("The supplier shall send a copy.", ("obligation",)),
            "would": ("The request would fail if the server stopped.", ("conditions", "uncertainty")),
        }
        for word, (text, meanings) in cases.items():
            with self.subTest(word=word):
                findings = [f for f in ste_check.check(text, strict=True) if f.rule == "word" and f.message.startswith(f"'{word}'")]
                self.assertEqual(len(findings), 1)
                message = findings[0].message
                self.assertIn("preserve", message)
                for meaning in meanings:
                    self.assertIn(meaning, message)
                self.assertNotIn("->", message)
                self.assertFalse(any(f.rule == "word" and f.message.startswith(f"'{word}'") for f in ste_check.check(text, strict=False)))


class SyncPairCoverageTests(unittest.TestCase):
    def test_all_reference_and_script_files_are_in_sync_pairs(self) -> None:
        source_root = Path(__file__).resolve().parents[1]
        expected = set()
        for folder in ("references", "scripts"):
            for path in (source_root / folder).iterdir():
                if not path.is_file():
                    continue
                if path.name.startswith(".") or path.name.endswith(".local"):
                    continue
                expected.add(f"{folder}/{path.name}")
        missing = sorted(expected - set(check_prose.SYNC_PAIRS))
        self.assertEqual(missing, [], f"Missing from SYNC_PAIRS: {missing}")
        for rel in check_prose.SYNC_PAIRS:
            self.assertTrue((source_root / rel).exists(), f"SYNC_PAIRS entry missing on disk: {rel}")


class NewTellsAndTerseTests(unittest.TestCase):
    def test_wikipedia_2026_and_comment_tells(self) -> None:
        cases = [
            ("Rather than simply replacing the build tool, it wraps CI.", "not-x-but-y"),
            ("No setup, no config, just speed.", "not-x-but-y"),
            ("The benchmark should be treated as illustrative rather than definitive.", "source-disclaimer"),
            ("This run does not by itself establish readiness.", "source-disclaimer"),
            ("Company records identify the service as a proxy.", "source-filler"),
            ("Docs identify the service as a proxy.", "source-filler"),
            ("The change has shaped discussions about latency.", "inflation"),
            ("The project maintains an active digital presence.", "inflation"),
            ("You have no tests yet. And that's okay.", "reassurance"),
            ("Interestingly, the queue stayed empty.", "opener-tic"),
            ("Results were mixed. Interestingly, adoption went up.", "opener-tic"),
            ("Moving forward, we will cache the token.", "cliche"),
            ("It turns out the cache expired early.", "cliche"),
            ("Refined the section for clarity and flow.", "edit-assurance"),
            ("Improved readability across the guide.", "edit-assurance"),
            ("Ensured that the guide adheres to project rules.", "edit-assurance"),
            ("Fixed the bug while preserving the existing flags.", "unchanged-note"),
            ("Retained existing formatting and avoided breaking changes.", "unchanged-note"),
            ("I carefully reviewed your patch. Please point out any specific issues.", "clerk-tone"),
            ("Apologies for any inconvenience this may have caused.", "clerk-tone"),
            ("Overall, latency dropped by half.", "section-wrapup"),
            ("Latency dropped. Overall, the patch helped.", "section-wrapup"),
            ("Shipped on 2026-XX-XX by [Insert owner].", "placeholder"),
            ("See the [guide](https://example.com/doc?utm_source=chatgpt.com).", "tracking-url"),
            ("| [guide](https://example.com/doc?utm_source=chatgpt) |", "tracking-url"),
            ("[](https://example.com/doc?utm_source=claude_ai)", "tracking-url"),
        ]
        for text, expected_rule in cases:
            with self.subTest(rule=expected_rule, text=text):
                rules = {f.rule for f in ste_check.check(text)}
                self.assertIn(expected_rule, rules)

    def test_negative_cases_avoid_false_positives(self) -> None:
        self.assertNotIn("source-filler", {f.rule for f in ste_check.check("DNS records identify the mail server.")})
        self.assertNotIn("placeholder", {f.rule for f in ste_check.check("See [Add item][1] and [Your settings][cfg].")})
        self.assertNotIn("tracking-url", {f.rule for f in ste_check.check("Strip `?utm_source=chatgpt.com` and `` ?utm_source=chatgpt.com `` from links.")})
        self.assertNotIn("ing-form", {f.rule for f in ste_check.check("Blocking: fix line 42.")})

    def test_actually_is_flagged_in_default_mode(self) -> None:
        msgs = [f.message for f in ste_check.check("The cache actually holds 10 items.") if f.rule == "word"]
        self.assertTrue(any("'actually'" in m for m in msgs))

    def test_tldr_does_not_trigger_semicolon_rule(self) -> None:
        self.assertFalse(any(f.rule == "semicolon" for f in ste_check.check("Open with a short tl;dr and link tl;drs.")))
        self.assertTrue(any(f.rule == "semicolon" for f in ste_check.check("Keep tl;dr short; split other clauses.")))

    def test_wordy_wrappers_and_terse_mode(self) -> None:
        wrapper = "The script is able to run in terms of local files."
        word_msgs = [f.message for f in ste_check.check(wrapper) if f.rule == "word"]
        self.assertTrue(any("'is able to'" in m for m in word_msgs))
        self.assertTrue(any("'in terms of'" in m for m in word_msgs))

        long_terse = "The worker reads one message from the queue and writes one record to the primary database table every single minute."
        self.assertFalse(any(f.rule == "sentence-length" for f in ste_check.check(long_terse, terse=False)))
        self.assertTrue(any(f.rule == "sentence-length" for f in ste_check.check(long_terse, terse=True)))

        intensifier = "This patch is very fast and really clean."
        self.assertFalse(any("'very'" in f.message for f in ste_check.check(intensifier, terse=False)))
        terse_msgs = [f.message for f in ste_check.check(intensifier, terse=True) if f.rule == "word"]
        self.assertTrue(any("'very'" in m for m in terse_msgs))
        self.assertTrue(any("'really'" in m for m in terse_msgs))

    def test_strict_and_terse_are_mutually_exclusive(self) -> None:
        with self.assertRaises(ValueError):
            ste_check.check("Short line.", strict=True, terse=True)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            ste_check.main(["--strict", "--terse", "-"])
        self.assertEqual(cm.exception.code, 2)

    def test_cli_terse_and_json_output(self) -> None:
        import json

        buf = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO("This patch is very fast.\n")), contextlib.redirect_stdout(buf):
            code = ste_check.main(["--terse", "--json", "-"])
        self.assertEqual(code, 1)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload[0]["file"], "-")
        self.assertTrue(any("'very'" in item["message"] for item in payload[0]["findings"]))


if __name__ == "__main__":
    unittest.main()
