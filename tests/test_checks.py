"""Regression tests for the public guardrail and style checkers."""

import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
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

    def run_main(self, *extra_args: str, sync: bool = False) -> tuple[int, str]:
        output = io.StringIO()
        argv = ["check_prose.py"] + (["--sync"] if sync else []) + list(extra_args)
        with mock.patch("sys.argv", argv), contextlib.redirect_stdout(output):
            status = check_prose.main()
        return status, output.getvalue()

    def test_public_output_redacts_matches_and_blocklist_entries(self) -> None:
        cases = [
            ("aws-access-key", "AKIA" + "A" * 16),
            ("github-token", "gh" + "p_" + "B" * 24),
            ("github-pat", "github_" + "pat_" + "C" * 24),
            ("gitlab-pat", "gl" + "pat-" + "D" * 24),
            ("anthropic-key", "sk-" + "ant-" + "E" * 24),
            ("openai-key", "sk" + "-" + "F" * 24),
            ("google-api-key", "AI" + "za" + "G" * 35),
            ("slack-token", "xox" + "b-" + "H" * 16),
            ("private-key-block", "-----BEGIN " + "RSA PRIVATE KEY-----"),
            ("bearer-token", "bearer " + "I" * 30),
            ("generic-assignment", "password=" + "J" * 24),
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
        self.assertNotIn("sample.txt:5  secret-shaped: openai-key", output)
        self.assertIn(f"sample.txt:{len(cases) + 1}  forbidden content", output)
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
                if path.suffix in check_prose.BINARY_EXT:
                    path.write_bytes(b"\x89PNG\r\n\x1a\n")
                else:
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

    def test_apply_sync_requires_sync_flag_and_blocks_on_secret_findings(self) -> None:
        status, output = self.run_main("--apply")
        self.assertEqual(status, 1)
        self.assertIn("--apply requires --sync", output)

        installed = self.root / "installed"
        installed.mkdir()
        for rel in check_prose.SYNC_PAIRS:
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.suffix in check_prose.BINARY_EXT:
                path.write_bytes(b"\x89PNG\r\n\x1a\nDATA")
            else:
                path.write_text("Clean text.\n", encoding="utf-8")
        self.blocklist.write_text("never-copy-this\n", encoding="utf-8")

        with mock.patch.dict(os.environ, {"HERMES_SKILLS_DIR": str(installed)}):
            status, output = self.run_main("--sync", "--apply")
            self.assertEqual(status, 0, output)
            self.assertFalse((installed / "scripts" / "private-blocklist.local").exists())
            self.assertEqual((installed / "assets" / "ste100-overview.png").read_bytes(), b"\x89PNG\r\n\x1a\nDATA")

            (self.root / "README.md").write_text("sk" + "-" + "Z" * 24 + "\n", encoding="utf-8")
            status, output = self.run_main("--sync", "--apply")
            self.assertEqual(status, 1)
            self.assertIn("refused to apply", output)
            self.assertEqual((installed / "README.md").read_text(encoding="utf-8"), "Clean text.\n")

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
                self.assertEqual(findings[0].rule_id, "S9")
                message = findings[0].message
                self.assertIn("preserve", message)
                for meaning in meanings:
                    self.assertIn(meaning, message)
                self.assertNotIn("->", message)
                self.assertFalse(any(f.rule == "word" and f.message.startswith(f"'{word}'") for f in ste_check.check(text, strict=False)))


class SyncPairCoverageTests(unittest.TestCase):
    def test_all_asset_reference_and_script_files_are_in_sync_pairs(self) -> None:
        source_root = Path(__file__).resolve().parents[1]
        expected = set()
        for folder in ("assets", "references", "scripts"):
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
    def test_wikipedia_2026_and_structural_tells(self) -> None:
        cases = [
            ("Rather than simply replacing the build tool, it wraps CI.", "not-x-but-y", "\u00a71"),
            ("No setup, no config, just speed.", "not-x-but-y", "\u00a71"),
            ("The migration \u2013 which took six weeks \u2013 is done.", "dash", "\u00a78"),
            ("The fix - small and targeted - landed today.", "dash", "\u00a78"),
            ("The benchmark should be treated as illustrative rather than definitive.", "source-disclaimer", "\u00a723"),
            ("This run does not by itself establish readiness.", "source-disclaimer", "\u00a723"),
            ("Company records identify the service as a proxy.", "source-filler", "\u00a717"),
            ("Docs identify the service as a proxy.", "source-filler", "\u00a717"),
            ("The change has shaped discussions about latency.", "inflation", "\u00a713"),
            ("The project maintains an active digital presence.", "inflation", "\u00a717"),
            ("The tool features three modes and offers fast search.", "word", "\u00a718"),
            ("What makes an API good? It comes down to clarity.", "rhetorical-qa", "\u00a729"),
            ("So, we moved the queue.", "opener-tic", "\u00a730"),
            ("Look, the latency dropped.", "opener-tic", "\u00a730"),
            ("Actually, the cache holds 10 items.", "opener-tic", "\u00a730"),
            ("Honestly? The cache is small.", "opener-tic", "\u00a730"),
            ("Interestingly, the queue stayed empty.", "opener-tic", "\u00a730"),
            ("Results were mixed. Interestingly, adoption went up.", "opener-tic", "\u00a730"),
            ("You have no tests yet. And that's okay.", "reassurance", "\u00a731"),
            ("Moving forward, we will cache the token.", "cliche", "\u00a731"),
            ("It turns out the cache expired early.", "cliche", "\u00a731"),
            ("We help teams to navigate complex deployments.", "cliche", "\u00a712"),
            ("Refined the section for clarity and flow.", "edit-assurance", "\u00a732"),
            ("Improved readability across the guide.", "edit-assurance", "\u00a732"),
            ("Ensured that the guide adheres to project rules.", "edit-assurance", "\u00a732"),
            ("Fixed the bug while preserving the existing flags.", "unchanged-note", "\u00a733"),
            ("Retained existing formatting and avoided breaking changes.", "unchanged-note", "\u00a733"),
            ("I carefully reviewed your patch. Please point out any specific issues.", "clerk-tone", "\u00a734"),
            ("Apologies for any inconvenience this may have caused.", "clerk-tone", "\u00a734"),
            ("Overall, latency dropped by half.", "section-wrapup", "\u00a735"),
            ("Latency dropped. Overall, the patch helped.", "section-wrapup", "\u00a735"),
            ("Shipped on 2026-XX-XX by [Insert owner].", "placeholder", "\u00a736"),
            ("Fill in [TODO: add metric] before launch.", "placeholder", "\u00a736"),
            ("See the [guide](https://example.com/doc?utm_source=chatgpt.com).", "tracking-url", "\u00a736"),
            ("| [guide](https://example.com/doc?utm_source=gemini) |", "tracking-url", "\u00a736"),
            ("[](https://example.com/doc?utm_source=deepseek)", "tracking-url", "\u00a736"),
            ("On the one hand SQL is strict, and on the other hand NoSQL is flexible.", "both-sides", "\u00a737"),
            ("Ultimately, the right choice depends on your team needs.", "both-sides", "\u00a737"),
            ("You're spot on! We should ship the fix.", "sycophancy", "\u00a738"),
            ("Great catch! I fixed the typo.", "sycophancy", "\u00a738"),
            ("The new index dramatically reduces query latency.", "ungrounded-quant", "\u00a739"),
            ("Caching makes lookups orders of magnitude faster.", "ungrounded-quant", "\u00a739"),
            ("We plan to harness the new runtime.", "word", "\u00a712"),
        ]
        for text, expected_rule, expected_id in cases:
            with self.subTest(rule=expected_rule, text=text):
                matches = [f for f in ste_check.check(text) if f.rule == expected_rule]
                self.assertTrue(matches, f"Expected {expected_rule} for {text!r}")
                self.assertTrue(any(f.rule_id == expected_id for f in matches))

    def test_decorative_headings_and_bold_label_lists(self) -> None:
        title_case = ste_check.check("## Getting Started With The CLI\n")
        self.assertTrue(any(f.rule == "decorative-heading" and f.rule_id == "\u00a720" for f in title_case))

        emoji_heading = ste_check.check("## \U0001F680 Launch checklist\n")
        self.assertTrue(any(f.rule == "decorative-heading" and f.rule_id == "\u00a720" for f in emoji_heading))

        ok_headings = ste_check.check("## Pass 1: AI tells\n\n## Using the CLI\n\n## Keeping the installed skill in sync\n")
        self.assertEqual(ok_headings, [])

        redundant = ste_check.check("- **Performance:** Performance improved by 20%.\n")
        self.assertTrue(any(f.rule == "bold-label" and f.rule_id == "\u00a719" for f in redundant))

        four_bold = ste_check.check(
            "- **Speed:** Loads in 50 ms.\n"
            "- **Safety:** Validates every input.\n"
            "- **Cost:** Uses one worker.\n"
            "- **Scope:** Handles CSV only.\n"
        )
        self.assertTrue(any(f.rule == "bold-label-list" and f.rule_id == "\u00a719" for f in four_bold))

        three_key_value = ste_check.check(
            "- **One-way door:** hard to roll back.\n"
            "- **Two-way door:** cheap to revert.\n"
            "- **Blast radius:** one-word scope.\n"
        )
        self.assertFalse(any(f.rule == "bold-label-list" for f in three_key_value))

    def test_negative_cases_avoid_false_positives(self) -> None:
        self.assertNotIn("source-filler", {f.rule for f in ste_check.check("DNS records identify the mail server.")})
        self.assertNotIn("placeholder", {f.rule for f in ste_check.check("See [Add item][1] and [Your settings][cfg].")})
        self.assertNotIn("tracking-url", {f.rule for f in ste_check.check("Strip `?utm_source=chatgpt.com` and `` ?utm_source=chatgpt.com `` from links.")})
        self.assertNotIn("ing-form", {f.rule for f in ste_check.check("Blocking: fix line 42.")})
        self.assertEqual(ste_check.check("The evaluation harness runs all checks, including local tests."), [])
        self.assertEqual(ste_check.check("Verify the output with the CLI."), [])
        self.assertTrue(any("'verify'" in f.message for f in ste_check.check("Verify the output with the CLI.", strict=True)))
        self.assertEqual(ste_check.check("The dashboard has three features."), [])

    def test_actually_is_terse_only_mid_sentence(self) -> None:
        text = "List commands you actually ran."
        self.assertFalse(any("'actually'" in f.message for f in ste_check.check(text, terse=False)))
        self.assertTrue(any("'actually'" in f.message for f in ste_check.check(text, terse=True)))

    def test_straight_quotes_are_protected_by_default(self) -> None:
        quoted = 'The customer wrote: "It should utilize the old path; leverage it."'
        self.assertEqual(ste_check.check(quoted, check_quotes=False), [])
        flagged = ste_check.check(quoted, check_quotes=True)
        self.assertTrue(any(f.rule == "semicolon" for f in flagged))
        self.assertTrue(any("'utilize'" in f.message for f in flagged))

        curly_in_quote = 'The customer wrote: \u201cUse the old path.\u201d'
        self.assertTrue(any(f.rule == "curly-quotes" for f in ste_check.check(curly_in_quote)))

    def test_parser_handles_list_continuations_colons_and_suppression(self) -> None:
        wrapped_list = (
            "1. First step does work.\n"
            "    We utilize the old cache.\n"
        )
        self.assertTrue(any("'utilize'" in f.message for f in ste_check.check(wrapped_list)))

        top_level_code = "Intro line.\n\n    utilize_old_cache()\n"
        self.assertEqual(ste_check.check(top_level_code), [])

        short_label = "Note: The server restarts after 5 seconds."
        self.assertEqual(len(ste_check.sentences(short_label)), 1)

        suppressed = (
            "<!-- ste-check-disable -->\n"
            "Great question! Leverage this robust seamless tool.\n"
            "<!-- ste-check-enable -->\n"
            "Use the plain tool.\n"
        )
        self.assertEqual(ste_check.check(suppressed), [])

        ignore_one = (
            "<!-- ste-check-disable-next-line -->\n"
            "Great question! Leverage this robust tool.\n"
            "Use the plain tool.\n"
        )
        self.assertEqual(ste_check.check(ignore_one), [])

        quoted_bullets = (
            "> Lead line here.\n"
            "> - First bullet item with short text.\n"
            "> - Second bullet item with short text.\n"
        )
        self.assertEqual(len(ste_check.paragraphs(ste_check.strip_markdown(quoted_bullets))), 3)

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

    def test_cli_terse_check_quotes_and_json_output(self) -> None:
        buf = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO("This patch is very fast.\n")), contextlib.redirect_stdout(buf):
            code = ste_check.main(["--terse", "--json", "-"])
        self.assertEqual(code, 1)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload[0]["file"], "-")
        self.assertTrue(any("'very'" in item["message"] and item["rule_id"] for item in payload[0]["findings"]))

        buf2 = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO('Quote: "utilize it"\n')), contextlib.redirect_stdout(buf2):
            code2 = ste_check.main(["--check-quotes", "-"])
        self.assertEqual(code2, 1)
        self.assertIn("utilize", buf2.getvalue())


class UpstreamSte80PortTests(unittest.TestCase):
    """Tests for checker features ported from Dodaios/ste80-humanizer v4.1 and v4.2 (MIT)."""

    def test_compare_numbers_units_bounds_and_ranges(self) -> None:
        for before, after in (
            ("30seconds", "20seconds"),
            ("-2.5\u00b0C", "2.5\u00b0C"),
            ("50 ms", "50 s"),
            ("10 %", "10"),
            ("12 MB", "12 Mb"),
            ("\u22123", "3"),
            ("up to 60%", "60%"),
            ("2048x2048", "1024x2048"),
            ("2026-01-02", "2026-02-01"),
        ):
            with self.subTest(before=before):
                hits = ste_check.compare_texts(f"Use {before}.", f"Use {after}.")
                self.assertEqual([f.rule for f in hits], ["fidelity-number"])

        for before, after in (
            ("Wait 10\u201315 minutes.", "Wait 10 to 15 minutes."),
            ("Wait 10-15 minutes.", "Wait 10 to 15 minutes."),
            ("Try 50 ms, 10 % and \u22123 \u00b0C.", "Try 50ms, 10% and -3\u00b0C."),
            ("Allow up to 60%.", "Allow at most 60%."),
        ):
            with self.subTest(equal=before):
                self.assertEqual(ste_check.compare_texts(before, after, check_additions=True), [])

    def test_compare_additions_identifiers_quotes_and_hedges(self) -> None:
        rewrite = (
            "Ready.\n"
            "It took 15 ms.\n"
            "Run `main()` with --fast.\n"
            "Read [the notes](docs/v2.md).\n"
            "He said \u201cOK\u201d.\n"
            "```sh\n"
            "example --run\n"
            "```\n"
        )
        self.assertEqual(ste_check.compare_texts("Ready.", rewrite), [])
        hits = ste_check.compare_texts("Ready.", rewrite, check_additions=True)
        self.assertEqual(
            [(h.line, h.rule) for h in hits],
            [
                (2, "fidelity-number"),
                (3, "fidelity-code"),
                (3, "fidelity-code"),
                (4, "fidelity-url"),
                (5, "fidelity-quote"),
                (6, "fidelity-code"),
            ],
        )
        self.assertTrue(all(isinstance(h, ste_check.ComparisonFinding) and h.side == "rewrite" for h in hits))

        source = "Read legacy_orders and CACHE_TTL."
        formatted = "Read `legacy_orders` and `CACHE_TTL`."
        self.assertEqual(ste_check.compare_texts(source, formatted, check_additions=True), [])
        renamed = formatted.replace("legacy_orders", "new_orders")
        rename_hits = ste_check.compare_texts(source, renamed, check_additions=True)
        self.assertEqual(
            [(h.side, h.rule) for h in rename_hits if isinstance(h, ste_check.ComparisonFinding)],
            [("original", "fidelity-code"), ("rewrite", "fidelity-code")],
        )

        self.assertEqual(ste_check.compare_texts("On May 2 it ran.", "It ran on 2 May."), [])
        hedge_hits = ste_check.compare_texts("It might fail.\nIt could restart.", "It fails.\nIt could restart.")
        self.assertEqual([(h.line, h.rule) for h in hedge_hits], [(1, "fidelity-certainty")])

    def test_compare_cli_flags_and_utf8_pipes(self) -> None:
        with self.assertRaises(SystemExit) as cm, contextlib.redirect_stderr(io.StringIO()):
            ste_check.main(["--check-additions", "-"])
        self.assertEqual(cm.exception.code, 2)

        with tempfile.TemporaryDirectory() as tmp:
            draft = Path(tmp, "draft.md")
            draft.write_text("Old.\nWait 10 ms.", encoding="utf-8")
            buf = io.StringIO()
            with mock.patch("sys.stdin", io.StringIO("Wait 20 ms.\nUse --new.")), contextlib.redirect_stdout(buf):
                status = ste_check.main([
                    "--compare", str(draft), "-",
                    "--check-additions",
                    "--select", "fidelity-number",
                    "--max-findings", "2",
                    "--json",
                ])
            self.assertEqual(status, 0)
            data = json.loads(buf.getvalue())
            self.assertEqual([(h["side"], h["line"]) for h in data["findings"]], [("original", 2), ("rewrite", 1)])

            rew = Path(tmp, "rewrite.md")
            rew.write_text("A label.", encoding="utf-8")
            original = 'The label reads "\u041f\u0440\u0430\u0432\u0434\u0430" next to \u22124 \u00b0C.\n'
            proc = subprocess.run(
                [sys.executable, ste_check.__file__, "--compare", "-", str(rew)],
                input=original.encode("utf-8"),
                capture_output=True,
                env={**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"},
            )
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(proc.stderr, b"")
            decoded = proc.stdout.decode("utf-8")
            self.assertIn("\u041f\u0440\u0430\u0432\u0434\u0430", decoded)
            self.assertIn("\u22124 \u00b0C", decoded)

    def test_rule_filtering_directives_and_parsing_hardening(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = ste_check.main(["--list-rules", "--json"])
        self.assertEqual(code, 0)
        rules = set(json.loads(buf.getvalue()))
        self.assertIn("fidelity-number", rules)
        self.assertIn("both-sides", rules)
        self.assertIn("directive", rules)

        scoped = (
            "<!-- ste-check-disable passive -->\n"
            "The token is validated. We utilize the tool.\n"
            "<!-- ste-check-enable passive -->\n"
            "The token is validated.\n"
        )
        hits = ste_check.check(scoped)
        self.assertEqual([(h.line, h.rule) for h in hits], [(2, "word"), (4, "passive")])

        bad_directive = "<!-- ste-check-disable not-a-real-rule -->\nPlain text.\n"
        dir_hits = ste_check.check(bad_directive)
        self.assertEqual([(h.line, h.rule) for h in dir_hits], [(1, "directive")])

        nested_fence = (
            "````markdown\n"
            "```html\n"
            "<!-- ste-check-disable -->\n"
            "```\n"
            "````\n"
            "The token is validated.\n"
        )
        self.assertEqual([(h.line, h.rule) for h in ste_check.check(nested_fence)], [(6, "passive")])

        inline_directive = "Use `` <!-- ste-check-disable --> `` here.\nThe token is validated.\n"
        self.assertEqual([(h.line, h.rule) for h in ste_check.check(inline_directive)], [(2, "passive")])

        self.assertEqual(ste_check.count_words("Jos\u00e9 M\u00fcller fixed it."), 4)
        self.assertEqual(ste_check.count_words("Don\u2019t re-open the file."), 4)
        self.assertEqual(ste_check.count_words("(" * 2000 + "Try again."), 2)

        sec_text = "No. It applies to \u00a76. See item No. 5. Ask Dr. Smith. \u00dcberpr\u00fcfe das."
        self.assertEqual(
            ste_check.sentences(sec_text),
            ["No.", "It applies to \u00a76.", "See item No. 5.", "Ask Dr. Smith.", "\u00dcberpr\u00fcfe das."],
        )

        curly = "Let\u2019s dive in.\nIt\u2019s not just a tool, it\u2019s a platform.\nDon\u2019t wait."
        curly_hits = {(h.line, h.rule) for h in ste_check.check(curly, strict=True)}
        self.assertIn((1, "run-up"), curly_hits)
        self.assertIn((2, "not-x-but-y"), curly_hits)
        self.assertIn((3, "contraction"), curly_hits)
        self.assertIn((3, "curly-quotes"), curly_hits)
        self.assertEqual(ste_check.check("Use `\u201cdon\u2019t\u201d`.", strict=True), [])

        dash_range = "The job \u2013 if it starts \u2013 runs for 2\u20133 hours.\nRun `a -- b` in 2\u20133 hours."
        dash_hits = ste_check.check(dash_range, select={"dash"})
        self.assertEqual([h.line for h in dash_hits], [1])


if __name__ == "__main__":
    unittest.main()
