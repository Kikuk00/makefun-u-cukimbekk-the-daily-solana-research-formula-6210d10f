"""The Daily Solana Research Formula — make.fun bounty entry.

Writes the entry text (a practical, ordered AI workflow formula for
automating daily Solana market research and alerting) to entry.txt.

The entry is a single fixed string: a 06:00 UTC daily loop that pulls
SOL price/volume from Birdeye, on-chain flows from Helius and sentiment
from the X API into Postgres, scores signals against hard thresholds
(5% 24h price move AND 2x 7-day average volume AND $5M Helius net
inflow), alerts once per (token, signal) via Telegram with dedup and
quiet hours, logs every decision, and fails safely on missing data.

Deterministic, standard library only, no network, no randomness,
no file reads outside this program.
"""

import os

LINE = (
    "06:00 UTC daily: 1) Pull SOL price/volume (Birdeye), on-chain flows "
    "(Helius), sentiment (X API) into Postgres. 2) Score: flag only if "
    "price moves 5% in 24h AND volume is 2x its 7-day average AND Helius "
    "net inflow tops $5M. 3) Alert once per (token, signal) via Telegram, "
    "dedup 6h, quiet hours 00:00-06:00 UTC except moves over 10%. "
    "4) Log every decision; weekly review prunes dead signals. "
    "Guardrails: 3 retries with backoff, serve cached data on API "
    "failure, never alert on missing data, hard cap 20 alerts/day."
)

MIN_CHARS = 1
MAX_CHARS = 600
EXPECTED_SENTENCES = 5
# Named sources/tools the judge brief requires the formula to name;
# the entry must be buildable without guesswork, so each must appear.
REQUIRED_NAMES = ("Birdeye", "Helius", "X API", "Postgres", "Telegram")


def validate(text: str) -> None:
    """Validate the entry text against the competition gate and shape rules."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            f"char count {len(text)} outside gate {MIN_CHARS}-{MAX_CHARS}"
        )
    if not text.strip():
        raise ValueError("entry is only whitespace")
    if text != text.strip() + "\n":
        raise ValueError(
            "entry must have no leading/trailing whitespace "
            "except a single trailing newline"
        )
    if not text.endswith("\n") or text.endswith("\n\n"):
        raise ValueError("entry must end with exactly one trailing newline")
    if text.count(".") != EXPECTED_SENTENCES:
        raise ValueError(
            f"expected {EXPECTED_SENTENCES} sentences, "
            f"found {text.count('.')} periods"
        )
    for ch in text:
        if ord(ch) < 0x20 and ch != "\n":
            raise ValueError(f"control character U+{ord(ch):04X} in entry")
    if "\t" in text:
        raise ValueError("entry must not contain tab characters")
    missing = [name for name in REQUIRED_NAMES if name not in text]
    if missing:
        raise ValueError(f"entry is missing named sources/tools: {missing}")


def main() -> None:
    text = LINE + "\n"
    validate(text)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    # Re-read the written file and re-validate it byte-for-byte.
    with open(path, "rb") as f:
        raw = f.read()
    decoded = raw.decode("utf-8")  # raises on invalid UTF-8
    if decoded != text:
        raise ValueError("written file differs from the entry text")
    validate(decoded)
    print(f"wrote {path}: {len(decoded)} chars")


if __name__ == "__main__":
    main()
