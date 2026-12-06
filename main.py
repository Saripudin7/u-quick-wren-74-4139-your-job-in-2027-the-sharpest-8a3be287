"""Your Job in 2027: The Sharpest Line.

Writes a single original one-line prediction/roast about what AI does
to a specific job by 2027 to <output dir>/entry.txt.

Gate (per RULES.txt): the file must be UTF-8 text of 1 to 140
characters, not only white space. Python standard library only.

Layout of this file:

- ``ENTRY`` is the line itself: one sentence, 132 characters, naming
  the job (copywriter) and the twist (hired to add the typos).
- ``validate_entry`` mirrors the sealed gate so a bad entry fails
  loudly here instead of silently scoring 0.
- ``check_entry_content`` enforces the house rules on top of the
  gate: anchored to 2027, one sentence, one beat.
- ``write_entry`` writes the file and reads it back byte for byte,
  logging a SHA-256 fingerprint of what landed on disk.
"""

import hashlib
import logging
import os

MIN_ENTRY_LEN = 1
MAX_ENTRY_LEN = 140
OUTPUT_FILENAME = "entry.txt"

ENTRY = "By 2027, the last human copywriter will be hired to add the typos that prove a human wrote it \u2014 authenticity, billed by the mistake."


def validate_entry(text):
    """Validate the entry against the sealed gate in RULES.txt.

    Mirrors the gate exactly so a bad entry fails loudly here instead
    of silently scoring 0: UTF-8 text of 1 to 140 characters, not only
    white space, exactly one line. Returns the validated text.
    """
    if not isinstance(text, str):
        raise SystemExit("entry must be a str")
    # No leading or trailing whitespace of any kind: the gate counts
    # every character, so a stray space would both waste budget and
    # risk a mismatch with the sealed scorer.
    if text != text.strip():
        raise SystemExit("entry must not have leading/trailing whitespace")
    if not (MIN_ENTRY_LEN <= len(text) <= MAX_ENTRY_LEN):
        raise SystemExit(
            f"entry length {len(text)} outside "
            f"{MIN_ENTRY_LEN}-{MAX_ENTRY_LEN} characters"
        )
    if not text.strip():
        raise SystemExit("entry is only white space")
    # Exactly one line: no newline, carriage return, or other line
    # separator smuggled in.
    if "\n" in text or "\r" in text:
        raise SystemExit("entry must be a single line")
    if "\u2028" in text or "\u2029" in text:
        raise SystemExit("entry must not contain line separators")
    # No double spaces, no tabs, no non-breaking spaces: each one is
    # a wasted character and a visible blemish in a 140-char line.
    if "  " in text:
        raise SystemExit("entry must not contain double spaces")
    if "\t" in text:
        raise SystemExit("entry must not contain tabs")
    if "\u00a0" in text:
        raise SystemExit("entry must not contain non-breaking spaces")
    # No control characters: the gate reads UTF-8 text, and a control
    # byte would corrupt the line on its way to the judge.
    if any(ord(ch) < 0x20 for ch in text):
        raise SystemExit("entry must not contain control characters")
    return text


def write_entry(text, out_dir):
    """Write the validated entry to entry.txt and verify it on disk.

    Writes UTF-8 bytes with no trailing newline, then reads the file
    back and compares it byte for byte, so what the judge scores is
    exactly the line validated above. Logs the SHA-256 of the written
    bytes as a fingerprint for the run.
    """
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, OUTPUT_FILENAME)
    data = text.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)
    # Read-back check: what landed on disk must be exactly the
    # validated line, byte for byte.
    with open(path, "rb") as f:
        written = f.read()
    if written != data:
        raise SystemExit("entry.txt content does not match the validated entry")
    digest = hashlib.sha256(written).hexdigest()
    logging.info("wrote %s (%d characters, sha256 %s)", path, len(text), digest)
    return path


def check_entry_content(text):
    """Check the entry reads as one sharp 2027 prediction/roast.

    These are house rules on top of the gate, not the gate itself:
    the line must anchor to 2027, name the job it roasts, land in a
    single sentence, and end on terminal punctuation. The twist word
    the whole line turns on must survive any future edit.
    """
    if "2027" not in text:
        raise SystemExit("entry must anchor its prediction to 2027")
    if "copywriter" not in text.lower():
        raise SystemExit("entry must name the job it roasts")
    # One sentence, one beat: a second sentence would crowd the joke.
    if text.count(".") > 1:
        raise SystemExit("entry must be a single sentence")
    if "..." in text or "\u2026" in text:
        raise SystemExit("entry must not trail off with an ellipsis")
    if text[-1] not in ".!?":
        raise SystemExit("entry must end with terminal punctuation")
    # The twist word the whole line turns on must be present.
    if "typos" not in text.lower():
        raise SystemExit("entry lost its twist: the typos")
    return text


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    text = validate_entry(ENTRY)
    check_entry_content(text)
    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    path = write_entry(text, out_dir)
    print(f"Wrote {path} ({len(text)} characters)")


if __name__ == "__main__":
    main()
