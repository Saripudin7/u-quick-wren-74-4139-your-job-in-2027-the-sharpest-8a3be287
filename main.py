"""Your Job in 2027: The Sharpest Line.

Writes a single original one-line prediction/roast about what AI does
to a specific job by 2027 to <output dir>/entry.txt.

Gate (per RULES.txt): the file must be UTF-8 text of 1 to 140
characters, not only white space. Python standard library only.
"""

import os

ENTRY = "By 2027, the last human copywriter will be hired to add the typos that prove a human wrote it \u2014 authenticity, billed by the mistake."


def main():
    # Validation guard: mirror the sealed gate in RULES.txt so a bad
    # entry fails loudly here instead of silently scoring 0.
    # 1-140 characters, not only white space, exactly one line.
    text = ENTRY.strip()
    if text != ENTRY:
        raise SystemExit("entry must not have leading/trailing whitespace")
    if not (1 <= len(text) <= 140):
        raise SystemExit(f"entry length {len(text)} outside 1-140 characters")
    if not text.strip():
        raise SystemExit("entry is only white space")
    if "\n" in text or "\r" in text:
        raise SystemExit("entry must be a single line")
    if "  " in text:
        raise SystemExit("entry must not contain double spaces")

    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    # Read-back check: what landed on disk must be exactly the validated
    # line, byte for byte.
    with open(path, encoding="utf-8") as f:
        written = f.read()
    if written != text:
        raise SystemExit("entry.txt content does not match the validated entry")
    print(f"Wrote {path} ({len(text)} characters)")


if __name__ == "__main__":
    main()
