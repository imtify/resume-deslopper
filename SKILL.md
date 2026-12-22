---
name: resume-deslopper
description: >
  Audits, rewrites, and formats software engineering resumes to remove both
  AI-generated phrasing ("content slop") and templated AI formatting ("structural slop")
  such as bold-colon bullet spam, emoji headers, bloated bullet lists, outdated sections,
  raw URLs, and fabricated metrics. Use when a user asks to de-slop, humanize, audit,
  or rewrite an engineering resume/CV.
license: MIT
metadata:
  author: imtify
  version: "1.1.0"
  category: career-engineering
---

# Resume De-Slopper

Transform AI-sounding or over-templated engineering resumes into concise, concrete,
human-written documents with clean structure that pass both technical hiring managers
and ATS parsers.

## Core Principles

1. **Zero Hallucination:** Never invent percentages, latency numbers, revenue figures,
   team sizes, or tools the user did not explicitly provide. If a bullet lacks measurable
   impact, state the concrete technical mechanism or insert `[NEEDS METRIC: ...]`.
2. **Evidence Over Adjectives:** Replace vague self-praise with what was built, how it
   worked, and what constraint it solved.
3. **The Peer Test:** Every bullet must sound natural if spoken aloud to a senior engineer
   over coffee. If it sounds like a press release, rewrite it.
4. **No Job-Description Parroting:** Never copy JD buzzwords verbatim into the Summary
   (e.g., copying "fundamentals-first" as "Fundamentals-driven engineer"). Prove the
   trait through project and experience bullets instead.
5. **Anti-Slop Structure & Formatting:** AI resumes share obvious layout fingerprints—
   every bullet starting with `**Bold Topic:**`, emoji icons in headings, 8+ bullets
   under one role, outdated `Career Objective` / `Declaration` / `References` sections,
   skill rating bars, and raw `https://...` URLs. Strip all of them.

## Context Modes

Read `references/regional-norms.md` and infer or ask for the target market before formatting:

- **`global-remote` (default):** Name-only header (omit role subtitle to avoid repetition),
  compact single-column monochrome layout, clean short URLs (`github.com/handle`).
- **`local-onsite`:** Left-aligned header with the target role title directly beneath the
  name for fast HR screening, clickable project names (`Project Name ↗`), print-safe contrast.

## 3-Pass Workflow

### Pass 1: Fact Extraction & Structural Audit

1. Read the user's raw resume and (optional) target job description.
2. Extract only verified facts: roles, dates, tech stack, systems built, scale, and real outcomes.
3. Flag structural red flags before rewriting:
   - Outdated or non-engineering sections (`Career Objective`, `Declaration`, `References`,
     `Hobbies`, `Marital Status`, `Date of Birth`).
   - Wall-of-text density (> 5–6 bullets on a single role, or > 750 words for a 1-page target).
   - Overlapping full-time dates (suggest marking concurrent roles as `Contract` or `Part-Time`).
   - Weak agency/portfolio filler projects or role-title mismatches.

### Pass 2: Content + Formatting De-Slop Rewrite

1. Read `references/slop-patterns.md` and `references/before-after.md` before drafting any text.
2. Rewrite Summary, Skills, Experience, and Projects under these hard constraints:
   - **Zero banned AI words** (see `references/slop-patterns.md`).
   - **No gerund tails** (never end bullets with `, ensuring...`, `, enabling...`, `, driving...`, `, resulting in...`).
   - **No passive openers** (never start bullets with `Responsible for`, `Worked on`, `Assisted in`, `Tasked with`).
   - **No Rule-of-Three padding** (do not chain three abstract nouns like `scalability, reliability, and maintainability`).
   - **No bold-colon bullet spam** (never start Experience/Project bullets with `**Topic Label:** ...`; reserve bold category labels strictly for the Technical Skills section).
   - **No emojis or decorative icons** anywhere in headings, contact lines, or bullets.
   - **No skill progress bars or self-ratings** (`90%`, `4/5`, `★★★★☆`).
   - **Clean links only:** Use Markdown anchor links (`[Project Name ↗](url)`) or short handles (`github.com/handle`), never raw `https://...` strings in visible text.
   - **Bullet & length caps:** 3–5 bullets per role (hard cap 6), 12–20 words per bullet (hard cap 24).
   - **Verb variety:** Never start more than 2 bullets across the resume with the same verb.
   - **No em-dash spam:** Avoid `—` inside bullet bodies.

### Pass 3: Deterministic Lint Gate

1. **Environment Check:** Run the Python linter **only if** both shell/terminal execution is available **and** `scripts/slop_linter.py` exists in the workspace:
   ```bash
   python scripts/slop_linter.py <draft_resume.md> --strict
   ```
2. **When the linter runs:** If it reports any `ERROR` or a Slop Score > 10, fix the flagged lines (both content and formatting rules) and re-run until the score is `0` (or every remaining `WARN` is explicitly justified, e.g., intentional 2-page senior resume with `--max-total-words 1100`).
3. **Web AI / No-Script Fallback:** If you are running in a web chat (Gemini, Claude.ai, ChatGPT) or `scripts/slop_linter.py` is not present, **ignore/skip script execution completely** (do not attempt to run or recreate the script). Instead, manually audit every section and bullet against `references/slop-patterns.md`, estimate the Before -> After Slop Score using the same rules, and fix any violations before outputting. Add a brief one-line note at the end recommending a local coding agent or `python scripts/slop_linter.py --strict` for deterministic verification.

## Output Format

1. **Audit Summary (max 5 bullets):** Slop Score (Before -> After) and the biggest content + structural fixes made.
2. **De-Slopped Resume:** Clean Markdown (or formatted HTML/PDF/LaTeX using `templates/`), ready to use.
3. **Open Questions (only if needed):** List any `[NEEDS METRIC]` placeholders or date overlaps the user should clarify.
