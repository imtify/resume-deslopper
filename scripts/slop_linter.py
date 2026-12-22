#!/usr/bin/env python3
"""
Deterministic AI-Slop & Structure Linter for Engineering Resumes (v1.1.0).
Zero external dependencies (Python 3.9+ stdlib only).

Checks both linguistic AI slop AND structural/formatting AI tells:
  - Banned AI buzzwords & inflated verbs
  - Trailing gerund clauses (", ensuring...", ", enabling...")
  - Rule-of-Three abstract noun chains
  - Bold lead-in bullet spam ("- **Topic:** ...") outside Skills
  - Passive/weak bullet openers ("Responsible for", "Worked on", ...)
  - Outdated/non-engineering sections (Career Objective, Declaration, References, etc.)
  - Emoji / decorative icon clutter
  - Raw bare URLs (https://...) in visible text
  - Skill self-ratings / progress bars (90%, 4/5, stars)
  - Bullet word caps, bullet density per role, and total word count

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
    # Overused AI verbs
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
    # Empty adjectives & filler nouns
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

PASSIVE_OPENER_RE = re.compile(
    r"^(responsible for|worked on|assisted (?:in|with)|helped (?:to|with)|"
    r"tasked with|involved in|participated in|duties included)\b",
    re.IGNORECASE,
)

# Matches "- **Bold Label:** ..." or "- **Bold Label**: ..." (classic LLM bullet formatting)
BOLD_LEADIN_RE = re.compile(
    r"^\s*(?:[-*•])\s+(?:\*\*[^*]{2,45}:\*\*|\*\*[^*]{2,45}\*\*\s*[:\-])\s+"
)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
BULLET_PREFIX_RE = re.compile(r"^\s*(?:[-*•])\s+(.*)$")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
MD_STYLE_RE = re.compile(r"[`*_~]+")
RAW_URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)

OUTDATED_SECTION_RE = re.compile(
    r"^(?:career\s+objective|objective|references|declaration|"
    r"hobbies(?:\s*(?:&|and)\s*interests)?|interests|"
    r"personal\s+(?:details|information|profile))$",
    re.IGNORECASE,
)

OUTDATED_LINE_RE = re.compile(
    r"\b(?:references\s+available\s+upon\s+request|"
    r"i\s+hereby\s+declare|"
    r"marital\s+status\s*:|"
    r"father(?:'s)?\s+name\s*:|"
    r"mother(?:'s)?\s+name\s*:|"
    r"date\s+of\s+birth\s*:|"
    r"religion\s*:)\b",
    re.IGNORECASE,
)

SKILLS_SECTION_RE = re.compile(
    r"\b(?:skills|technologies|tech\s+stack|tools|competencies|languages)\b",
    re.IGNORECASE,
)

SKILL_RATING_RE = re.compile(
    r"(?:\b\d{2,3}%|[★☆⭐█▓░]{2,}|\b[1-5]/5\b|\b(?:[1-9]|10)/10\b)"
)

# Common Unicode emoji/pictograph ranges (intentionally allows ↗, •, –, —, ·)
EMOJI_RE = re.compile(
    r"[\U0001F300-\U0001FAFF\u2600-\u26FF\u2700-\u27BF]"
)


@dataclass
class Issue:
    line: int
    severity: str  # "ERROR" | "WARN"
    rule: str
    message: str
    points: int
    excerpt: str


def strip_markdown(text: str) -> str:
    """Remove Markdown link targets and inline emphasis for accurate text analysis."""
    text = MD_LINK_RE.sub(r"\1", text)
    text = MD_STYLE_RE.sub("", text)
    return text.strip()


def lint_resume(
    content: str,
    max_words: int = 24,
    warn_words: int = 20,
    max_bullets_per_role: int = 6,
    max_total_words: int = 750,
) -> dict:
    issues: list[Issue] = []
    opening_verbs: Counter[str] = Counter()
    bullet_count = 0
    bullet_em_dashes = 0
    total_words = 0

    current_section = ""
    current_entry_title = ""
    current_entry_line = 0
    current_entry_bullets = 0
    bold_leadin_lines: list[int] = []

    def flush_entry_density() -> None:
        if current_entry_bullets > max_bullets_per_role:
            issues.append(
                Issue(
                    line=current_entry_line,
                    severity="WARN",
                    rule="bullet-overload",
                    message=(
                        f"'{current_entry_title}' has {current_entry_bullets} bullets "
                        f"(target <= {max_bullets_per_role})"
                    ),
                    points=5,
                    excerpt=current_entry_title[:90],
                )
            )

    lines = content.splitlines()

    for idx, raw_line in enumerate(lines, start=1):
        clean_line = strip_markdown(raw_line)
        if not clean_line:
            continue

        # Count total visible words (strip leading markdown heading hashes & bullet markers)
        visible_text = re.sub(r"^(?:#{1,6}|[-*•])\s+", "", clean_line)
        total_words += len(visible_text.split())

        # Track section & role/project headings
        heading_match = HEADING_RE.match(raw_line.strip())
        if heading_match:
            level = len(heading_match.group(1))
            heading_text = strip_markdown(heading_match.group(2)).strip()
            heading_plain = EMOJI_RE.sub("", heading_text).strip()

            flush_entry_density()
            current_entry_bullets = 0

            if level <= 2:
                current_section = heading_plain
                current_entry_title = heading_plain
                current_entry_line = idx
            else:
                current_entry_title = heading_plain
                current_entry_line = idx

            if OUTDATED_SECTION_RE.match(heading_plain):
                issues.append(
                    Issue(
                        line=idx,
                        severity="ERROR",
                        rule="outdated-section",
                        message=f"Remove outdated/non-engineering section: '{heading_plain}'",
                        points=8,
                        excerpt=clean_line[:90],
                    )
                )

        # Check outdated personal/declaration boilerplate lines
        outdated_line = OUTDATED_LINE_RE.search(clean_line)
        if outdated_line:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="outdated-section",
                    message=f"Remove outdated resume boilerplate: '{outdated_line.group(0)}'",
                    points=8,
                    excerpt=clean_line[:90],
                )
            )

        # Check emoji / decorative icon clutter
        if EMOJI_RE.search(raw_line):
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="emoji-usage",
                    message="Emoji or decorative icon detected (breaks ATS & looks templated)",
                    points=8,
                    excerpt=clean_line[:90],
                )
            )

        # Check raw bare URLs exposed in visible text
        raw_url = RAW_URL_RE.search(clean_line)
        if raw_url:
            issues.append(
                Issue(
                    line=idx,
                    severity="WARN",
                    rule="raw-url",
                    message=f"Raw URL in visible text ('{raw_url.group(0)[:45]}'): use anchor text or short handle",
                    points=4,
                    excerpt=clean_line[:90],
                )
            )

        # Check skill progress bars / self-ratings inside Skills section
        in_skills = bool(SKILLS_SECTION_RE.search(current_section))
        if in_skills and not heading_match:
            rating = SKILL_RATING_RE.search(clean_line)
            if rating:
                issues.append(
                    Issue(
                        line=idx,
                        severity="WARN",
                        rule="skill-rating-slop",
                        message=f"Subjective skill rating/bar detected: '{rating.group(0)}'",
                        points=5,
                        excerpt=clean_line[:90],
                    )
                )

        # Check banned AI words across the entire document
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

        # Check Rule-of-Three abstract chains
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
        if not in_skills:
            current_entry_bullets += 1

        # Bold lead-in bullet formatting check (outside Skills section)
        has_bold_leadin = bool(not in_skills and BOLD_LEADIN_RE.match(raw_line))
        if has_bold_leadin:
            bold_leadin_lines.append(idx)

        bullet_text = strip_markdown(bullet_match.group(1))
        words = bullet_text.split()

        # Check passive opener even if hidden behind a bold "Label:" prefix
        effective_bullet = (
            re.sub(r"^[^:]{2,45}:\s+", "", bullet_text)
            if has_bold_leadin
            else bullet_text
        )

        # Passive / weak bullet opener
        passive = PASSIVE_OPENER_RE.search(effective_bullet)
        if passive:
            issues.append(
                Issue(
                    line=idx,
                    severity="ERROR",
                    rule="passive-opener",
                    message=f"Weak passive opener detected: '{passive.group(0)}'",
                    points=6,
                    excerpt=bullet_text[:90],
                )
            )

        # Gerund tail trap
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

        # Bullet length cap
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

        # Track opening verb repetition (outside Skills)
        if words and not in_skills:
            first_word = re.sub(r"[^a-zA-Z]", "", words[0]).lower()
            if first_word:
                opening_verbs[first_word] += 1

        # Track em-dash usage inside bullet bodies
        if "—" in bullet_text:
            bullet_em_dashes += 1

    # Flush final role/project entry density
    flush_entry_density()

    # Flag bold lead-in colon spam (2+ bullets outside Skills is a classic AI fingerprint)
    if len(bold_leadin_lines) >= 2:
        line_str = ", ".join(str(n) for n in bold_leadin_lines[:6])
        if len(bold_leadin_lines) > 6:
            line_str += ", ..."
        issues.append(
            Issue(
                line=bold_leadin_lines[0],
                severity="ERROR",
                rule="bold-leadin-spam",
                message=(
                    f"AI formatting pattern: bold 'Label:' prefix on {len(bold_leadin_lines)} "
                    f"bullets outside Skills (lines {line_str})"
                ),
                points=10,
                excerpt="(structural/formatting)",
            )
        )
    elif len(bold_leadin_lines) == 1:
        issues.append(
            Issue(
                line=bold_leadin_lines[0],
                severity="WARN",
                rule="bold-leadin",
                message="Avoid bold 'Label:' prefix on experience/project bullets",
                points=3,
                excerpt="(structural/formatting)",
            )
        )

    # Flag total resume length (1-page density check)
    if total_words > max_total_words:
        issues.append(
            Issue(
                line=0,
                severity="WARN",
                rule="resume-too-long",
                message=(
                    f"Total length is {total_words} words (target <= {max_total_words} "
                    f"for a tight 1-page resume; pass --max-total-words for 2-page)"
                ),
                points=4,
                excerpt="(document-level)",
            )
        )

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
        "total_words": total_words,
        "bullets_checked": bullet_count,
        "errors": error_count,
        "warnings": warn_count,
        "issues": [asdict(i) for i in issues],
    }


def print_human_report(report: dict, filepath: Path) -> None:
    print(f"\nResume De-Slopper Report — {filepath.name}")
    print("=" * 60)
    print(f"Slop Score : {report['slop_score']}/100  [{report['verdict']}]")
    print(
        f"Checked    : {report['total_words']} words | {report['bullets_checked']} bullets | "
        f"{report['errors']} errors | {report['warnings']} warnings"
    )
    print("-" * 60)

    if not report["issues"]:
        print("No AI-slop or structural issues detected. Ready to ship.")
        return

    for item in report["issues"]:
        loc = f"Line {item['line']:>3}" if item["line"] > 0 else "Global  "
        print(f"[{item['severity']:<5}] {loc} | {item['rule']:<18} | {item['message']}")
        if item["excerpt"] not in ("(document-level)", "(structural/formatting)"):
            print(f"        -> {item['excerpt']}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lint a Markdown or text resume for AI-slop and structural formatting issues."
    )
    parser.add_argument("file", type=Path, help="Path to resume (.md or .txt)")
    parser.add_argument(
        "--max-words", type=int, default=24, help="Hard word cap per bullet (default: 24)"
    )
    parser.add_argument(
        "--max-bullets-per-role",
        type=int,
        default=6,
        help="Max bullets per role/project before warning (default: 6)",
    )
    parser.add_argument(
        "--max-total-words",
        type=int,
        default=750,
        help="Target max total word count before warning (default: 750; use 1100 for 2-page)",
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
    report = lint_resume(
        content,
        max_words=args.max_words,
        max_bullets_per_role=args.max_bullets_per_role,
        max_total_words=args.max_total_words,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report, args.file)

    if args.strict and report["errors"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
