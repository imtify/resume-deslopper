#!/usr/bin/env python3
"""
Deterministic AI-Slop Linter for Engineering Resumes.
Zero external dependencies (Python 3.9+ stdlib only).

Usage:
    python scripts/slop_linter.py resume.md
    python scripts/slop_linter.py resume.md --strict --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

BANNED_WORDS: tuple[str, ...] = (
    # Verbs
    "spearheaded",
    "orchestrated",
    "leveraged",
    "fostered",
    "championed",
    "pioneered",
    "catalyzed",
    "synergized",
    "bolstered",
    "elevated",
    "harnessed",
    "streamlined",
    "revolutionized",
    "delved",
    "masterminded",
    "supercharged",
    # Adjectives & filler nouns
    "robust",
    "seamless",
    "seamlessly",
    "deterministic",
    "granular",
    "cutting-edge",
    "pixel-perfect",
    "high-performance",
    "mission-critical",
    "state-of-the-art",
    "bespoke",
    "holistic",
    "innovative",
    "next-generation",
    "world-class",
    "synergy",
    "paradigm",
    "tapestry",
)

GERUND_TAIL_RE = re.compile(
    r",\s*(ensuring|enabling|driving|facilitating|resulting in|allowing|"
    r"fostering|leading to|maximizing|minimizing|delivering|creating)\b",
    re.IGNORECASE,
)

RULE_OF_THREE_RE = re.compile(
    r"\b[a-z-]+(?:ity|ance|ence|ment|tion|ness|ing)\b,\s+"
    r"(?:[a-z-]+\s+)?[a-z-]+(?:ity|ance|ence|ment|tion|ness|ing)\b,\s+and\s+"
    r"(?:[a-z-]+\s+)?[a-z-]+(?:ity|ance|ence|ment|tion|ness|ing)\b",
    re.IGNORECASE,
)

BULLET_PREFIX_RE = re.compile(r"^\s*(?:[-*•])\s+(.*)$")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
MD_STYLE_RE = re.compile(r"[`*_~]+")


@dataclass
class Issue:
    line: int
    severity: str  # "ERROR" | "WARN"
    rule: str
    message: str
    points: int
    excerpt: str


def strip_markdown(text: str) -> str:
    """Remove Markdown link targets and inline emphasis for accurate word counting."""
    text = MD_LINK_RE.sub(r"\1", text)
    text = MD_STYLE_RE.sub("", text)
    return text.strip()


def lint_resume(content: str, max_words: int = 24, warn_words: int = 20) -> dict:
    issues: list[Issue] = []
    opening_verbs: Counter[str] = Counter()
    bullet_count = 0
    bullet_em_dashes = 0

    lines = content.splitlines()

    for idx, raw_line in enumerate(lines, start=1):
        clean_line = strip_markdown(raw_line)
        if not clean_line:
            continue

        # 1. Check banned AI words across the entire document
        for word in BANNED_WORDS:
            if re.search(rf"\b{re.escape(word)}\b", clean_line, re.IGNORECASE):
                issues.append(
                    Issue(
                        line=idx,
                        severity="ERROR",
                        rule="banned-word",
                        message=f"AI cliché detected: '{word}'",
                        points=10,
                        excerpt=clean_line[:90],
                    )
                )

        # 2. Check Rule-of-Three abstract chains
        triad = RULE_OF_THREE_RE.search(clean_line)
        if triad:
            issues.append(
                Issue(
                    line=idx,
                    severity="WARN",
                    rule="rule-of-three",
                    message=f"Abstract 'Rule of Three' chain: '{triad.group(0)}'",
                    points=5,
                    excerpt=clean_line[:90],
                )
            )

        # Bullet-specific checks
        bullet_match = BULLET_PREFIX_RE.match(raw_line)
        if not bullet_match:
            continue

        bullet_count += 1
        bullet_text = strip_markdown(bullet_match.group(1))
        words = bullet_text.split()

        # 3. Gerund tail trap
        gerund = GERUND_TAIL_RE.search(bullet_text)
        if gerund:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="gerund-tail",
                    message=f"Trailing gerund clause detected: '{gerund.group(0).strip()}'",
                    points=10,
                    excerpt=bullet_text[:90],
                )
            )

        # 4. Bullet length cap
        if len(words) > max_words:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="bullet-too-long",
                    message=f"Bullet has {len(words)} words (hard cap: {max_words})",
                    points=6,
                    excerpt=bullet_text[:90],
                )
            )
        elif len(words) > warn_words:
            issues.append(
                Issue(
                    line=idx,
                    severity="WARN",
                    rule="bullet-long",
                    message=f"Bullet has {len(words)} words (target <= {warn_words})",
                    points=2,
                    excerpt=bullet_text[:90],
                )
            )

        # 5. Track opening verb repetition
        if words:
            first_word = re.sub(r"[^a-zA-Z]", "", words[0]).lower()
            if first_word:
                opening_verbs[first_word] += 1

        # 6. Track em-dash usage inside bullet bodies
        if "—" in bullet_text:
            bullet_em_dashes += 1

    # Flag repeated opening verbs (3+ times)
    for verb, count in opening_verbs.items():
        if count >= 3:
            issues.append(
                Issue(
                    line=0,
                    severity="WARN",
                    rule="repeated-verb",
                    message=f"Opening verb '{verb}' repeated {count} times across bullets",
                    points=4,
                    excerpt="(document-level)",
                )
            )

    # Flag excessive em-dashes inside bullets
    if bullet_em_dashes >= 2:
        issues.append(
            Issue(
                line=0,
                severity="WARN",
                rule="em-dash-overuse",
                message=f"Em-dash ('—') used inside {bullet_em_dashes} bullets",
                points=3,
                excerpt="(document-level)",
            )
        )

    raw_score = sum(i.points for i in issues)
    slop_score = min(100, raw_score)
    error_count = sum(1 for i in issues if i.severity == "ERROR")
    warn_count = sum(1 for i in issues if i.severity == "WARN")

    if slop_score == 0:
        verdict = "CLEAN"
    elif slop_score <= 15 and error_count == 0:
        verdict = "MOSTLY CLEAN"
    elif slop_score <= 35:
        verdict = "NEEDS POLISH"
    else:
        verdict = "AI SLOP DETECTED"

    return {
        "slop_score": slop_score,
        "verdict": verdict,
        "bullets_checked": bullet_count,
        "errors": error_count,
        "warnings": warn_count,
        "issues": [asdict(i) for i in issues],
    }


def print_human_report(report: dict, filepath: Path) -> None:
    print(f"\nResume De-Slopper Report — {filepath.name}")
    print("=" * 56)
    print(f"Slop Score : {report['slop_score']}/100  [{report['verdict']}]")
    print(
        f"Checked    : {report['bullets_checked']} bullets | "
        f"{report['errors']} errors | {report['warnings']} warnings"
    )
    print("-" * 56)

    if not report["issues"]:
        print("No AI-slop patterns detected. Ready to ship.")
        return

    for item in report["issues"]:
        loc = f"Line {item['line']:>3}" if item["line"] > 0 else "Global  "
        print(f"[{item['severity']:<5}] {loc} | {item['rule']:<16} | {item['message']}")
        if item["excerpt"] != "(document-level)":
            print(f"        -> {item['excerpt']}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lint a Markdown or text resume for AI-slop patterns."
    )
    parser.add_argument("file", type=Path, help="Path to resume (.md or .txt)")
    parser.add_argument(
        "--max-words", type=int, default=24, help="Hard cap per bullet (default: 24)"
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any ERROR is found",
    )
    parser.add_argument(
        "--json", action="store_true", help="Output report as JSON"
    )
    args = parser.parse_args()

    if not args.file.is_file():
        print(f"Error: File not found: {args.file}", file=sys.stderr)
        return 2

    content = args.file.read_text(encoding="utf-8")
    report = lint_resume(content, max_words=args.max_words)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report, args.file)

    if args.strict and report["errors"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
