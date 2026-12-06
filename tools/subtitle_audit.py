#!/usr/bin/env python3
"""Prepare transcripts and apply reviewed edits to local SRT subtitles."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re


@dataclass(frozen=True)
class Cue:
    number: int
    start: float
    end: float
    text: str


def compact_script(text, limit=5000):
    lines = [re.sub(r"[ \t]+", " ", line.strip()) for line in text.splitlines() if line.strip()]
    if not lines:
        raise ValueError("The transcript is empty")
    cleaned = "\n".join(lines)
    if len(cleaned) <= limit:
        return cleaned

    han = r"[\u3400-\u9fff]"
    space_between_han = rf"(?<={han}) (?={han})"
    cleaned = re.sub(space_between_han, "", cleaned)
    if len(cleaned) <= limit:
        return cleaned

    space_at_script_boundary = rf"(?<={han}) (?=[a-zA-Z0-9])|(?<=[a-zA-Z0-9]) (?={han})"
    cleaned = re.sub(space_at_script_boundary, "", cleaned)
    if len(cleaned) > limit:
        raise ValueError(f"{len(cleaned)} characters after compaction, over the {limit}-character limit")
    return cleaned


TIMESTAMP = r"(\d{2,}):([0-5]\d):([0-5]\d)[,.](\d{3})"
INTERVAL = re.compile(rf"{TIMESTAMP}\s*-->\s*{TIMESTAMP}(?:\s+.*)?")


def read_srt(text):
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        raise ValueError("The SRT contains no cues")
    cues = []
    for block in re.split(r"\n[ \t]*\n+", text):
        lines = block.split("\n")
        if len(lines) < 3 or not lines[0].isdigit() or not "\n".join(lines[2:]).strip():
            raise ValueError("SRT blocks must contain a cue number, timecode and text")
        number = int(lines[0])
        interval = INTERVAL.fullmatch(lines[1].strip())
        if not interval:
            raise ValueError(f"Invalid timecode in cue {number}")

        def seconds(parts):
            hour, minute, second, milliseconds = map(int, parts)
            return hour * 3600 + minute * 60 + second + milliseconds / 1000

        start = seconds(interval.groups()[:4])
        end = seconds(interval.groups()[4:])
        if end <= start:
            raise ValueError(f"Invalid time interval in cue {number}")
        if cues and (start < cues[-1].start or number <= cues[-1].number):
            raise ValueError(f"Unordered cue {number}")
        cues.append(Cue(number, start, end, "\n".join(lines[2:])))
    return cues


def restore_spacing(cues, transcript):
    lines = [line.strip() for line in transcript.splitlines() if line.strip()]
    if len(cues) != len(lines):
        raise ValueError("The number of native cues differs from the number of transcript lines")
    restored = []
    for cue, line in zip(cues, lines):
        if re.sub(r"\s+", "", cue.text) != re.sub(r"\s+", "", line):
            raise ValueError(f"Native cue {cue.number} differs from the corresponding transcript line")
        restored.append(Cue(cue.number, cue.start, cue.end, line))
    return restored


def retime(cues, changes):
    if not isinstance(changes, dict) or not changes:
        raise ValueError("Changes must map cue numbers to edited millisecond boundaries")
    existing = {str(cue.number) for cue in cues}
    for number, fields in changes.items():
        if number not in existing:
            raise ValueError(f"Cue {number} does not exist")
        if (not isinstance(fields, dict) or not fields or fields.keys() - {"start_ms", "end_ms"}
                or any(type(value) is not int or value < 0 for value in fields.values())):
            raise ValueError(f"Cue {number} needs nonnegative integer millisecond boundaries")

    edited = []
    for cue in cues:
        fields = changes.get(str(cue.number), {})
        start = fields.get("start_ms", round(cue.start * 1000)) / 1000
        end = fields.get("end_ms", round(cue.end * 1000)) / 1000
        if end <= start:
            raise ValueError(f"Invalid time interval in cue {cue.number}")
        if edited and edited[-1].end > start:
            raise ValueError(f"Cues {edited[-1].number} and {cue.number} overlap")
        edited.append(Cue(cue.number, start, end, cue.text))
    return edited


def write_srt(cues):
    def timestamp(seconds):
        milliseconds = round(seconds * 1000)
        minutes, milliseconds = divmod(milliseconds, 60000)
        hours, minutes = divmod(minutes, 60)
        seconds, milliseconds = divmod(milliseconds, 1000)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

    return "\r\n\r\n".join(
        f"{cue.number}\r\n{timestamp(cue.start)} --> {timestamp(cue.end)}\r\n{cue.text}"
        for cue in cues) + "\r\n\r\n"


def save_text(path, text):
    with path.open("x", encoding="utf-8", newline="") as file:
        file.write(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    compact = sub.add_parser("compact", help="Fit a transcript to a character limit while keeping line breaks")
    compact.add_argument("source", type=Path)
    compact.add_argument("output", type=Path)
    compact.add_argument("--limit", type=int, default=5000)
    spacing = sub.add_parser("restore-spacing", help="Restore exact transcript spacing with native timing")
    spacing.add_argument("srt", type=Path)
    spacing.add_argument("script", type=Path)
    spacing.add_argument("output", type=Path)
    edit = sub.add_parser("retime", help="Apply separately reviewed cue boundaries from JSON")
    edit.add_argument("srt", type=Path)
    edit.add_argument("changes", type=Path)
    edit.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "compact":
            text = compact_script(args.source.read_text(encoding="utf-8-sig"), args.limit)
            save_text(args.output, text)
            print(f"{len(text)} characters, {len(text.splitlines())} lines")
        elif args.command == "restore-spacing":
            cues = read_srt(args.srt.read_text(encoding="utf-8-sig"))
            restored = restore_spacing(cues, args.script.read_text(encoding="utf-8-sig"))
            save_text(args.output, write_srt(restored))
            print(f"{len(restored)} cues, original spacing restored, native timecodes preserved")
        elif args.command == "retime":
            cues = read_srt(args.srt.read_text(encoding="utf-8-sig"))
            changes = json.loads(args.changes.read_text(encoding="utf-8-sig"))
            updated = retime(cues, changes)
            save_text(args.output, write_srt(updated))
            print(f"{sum(before != after for before, after in zip(cues, updated))} cues changed")
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
