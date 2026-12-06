import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from subtitle_audit import Cue, compact_script, read_srt, restore_spacing, retime


class SubtitleAuditTest(unittest.TestCase):
    def test_compaction_preserves_breaks_and_english_word_spacing(self):
        text = "這是 Sound Bar\n看  電影\n"
        self.assertEqual(compact_script(text, 15), "這是Sound Bar\n看電影")
        with self.assertRaisesRegex(ValueError, "over"):
            compact_script(text, 9)

    def test_restore_whitespace_preserves_native_timecodes_and_rejects_mistranscription(self):
        matched = [Cue(1, 0.2, 2.5, "這是Sound Bar")]
        self.assertEqual(restore_spacing(matched, "這是 Sound Bar\n"), [Cue(1, 0.2, 2.5, "這是 Sound Bar")])
        with self.assertRaisesRegex(ValueError, "differs"):
            restore_spacing(matched, "這聲音 Sound Bar")

    def test_retime_changes_an_explicit_boundary_without_rewriting_text(self):
        cues = [Cue(1, 1.0, 2.0, "One"), Cue(2, 2.0, 3.0, "Two")]
        changes = {"1": {"end_ms": 1900}, "2": {"start_ms": 1900}}
        self.assertEqual(retime(cues, changes), [Cue(1, 1.0, 1.9, "One"), Cue(2, 1.9, 3.0, "Two")])
        with self.assertRaisesRegex(ValueError, "overlap"):
            retime(cues, {"2": {"start_ms": 1900}})
        with self.assertRaisesRegex(ValueError, "does not exist"):
            retime(cues, {"9": {"end_ms": 1200}})

    def test_srt_reports_invalid_ranges_and_keeps_multiple_lines(self):
        valid = "1\r\n00:01:02,333 --> 00:01:03,400\r\nA\r\nB\r\n"
        self.assertEqual(read_srt(valid), [Cue(1, 62.333, 63.4, "A\nB")])
        with self.assertRaisesRegex(ValueError, "interval"):
            read_srt("1\n00:00:03,000 --> 00:00:02,000\n文字")


    def test_cli_restores_spacing_then_retimes_without_overwriting(self):
        tool = Path(__file__).resolve().parents[1] / "tools" / "subtitle_audit.py"
        with TemporaryDirectory() as directory:
            work = Path(directory)
            transcript = work / "original.txt"
            raw = work / "native.srt"
            compact = work / "compact.txt"
            corrected = work / "corrected.srt"
            changes = work / "changes.json"
            retimed = work / "retimed.srt"
            transcript.write_text("這是 Sound Bar\n", encoding="utf-8")
            raw.write_text("1\n00:00:00,000 --> 00:00:02,000\n這是Sound Bar\n", encoding="utf-8")
            changes.write_text('{"1":{"end_ms":1900}}', encoding="utf-8")

            def run(*args):
                return subprocess.run(
                    [sys.executable, str(tool), *map(str, args)],
                    capture_output=True, text=True
                )

            self.assertEqual(run("compact", transcript, compact, "--limit", 11).returncode, 0)
            self.assertEqual(compact.read_text(encoding="utf-8"), "這是Sound Bar")
            self.assertEqual(run("restore-spacing", raw, transcript, corrected).returncode, 0)
            self.assertEqual(run("retime", corrected, changes, retimed).returncode, 0)
            self.assertEqual(read_srt(retimed.read_text(encoding="utf-8")), [Cue(1, 0, 1.9, "這是 Sound Bar")])
            self.assertEqual(run("retime", corrected, changes, retimed).returncode, 1)
            self.assertEqual(read_srt(raw.read_text(encoding="utf-8")), [Cue(1, 0, 2, "這是Sound Bar")])


if __name__ == "__main__":
    unittest.main()
