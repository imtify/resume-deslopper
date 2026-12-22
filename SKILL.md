---
name: resume-deslopper
description: >
  Audits, rewrites, and formats technical and software engineering resumes to remove
  AI-generated phrasing ("resume slop"), fabricated metrics, buzzword inflation, and
  cluttered layouts. Use when a user asks to de-slop, humanize, polish, or rewrite a
  resume/CV for engineering roles without sounding AI-generated.
license: MIT
metadata:
  author: imtify
  version: "1.0.0"
  category: career-engineering
---

# Resume De-Slopper

Transform AI-sounding or bloated engineering resumes into concise, concrete,
human-written documents that pass both technical hiring managers and ATS parsers.

## Core Principles

1. **Zero Hallucination:** Never invent percentages, latency numbers, revenue figures,
   team sizes, or tools the user did not explicitly provide. If a bullet lacks measurable
   impact, either state the concrete technical mechanism or insert `[NEEDS METRIC: ...]`.
2. **Evidence Over Adjectives:** Replace vague self-praise with what was built, how it
   worked, and what constraint it solved.
3. **The Peer Test:** Every bullet must sound natural if spoken aloud to a senior engineer
   over coffee. If it sounds like a press release, rewrite it.
4. **No Job-Description Parroting:** Never copy JD buzzwords verbatim into the Summary
   (e.g., copying "fundamentals-first" as "Fundamentals-driven engineer"). Prove the
   trait through project and experience bullets instead.

## Context Modes

Read `references/regional-norms.md` and infer or ask for the target market before formatting:

- **`global-remote` (default):** Name-only header (omit role subtitle to avoid repetition),
  compact single-column monochrome layout, clean short URLs (`github.com/handle`).
- **`local-onsite`:** Left-aligned header with the target role title directly beneath the
  name for fast HR screening, clickable project names (`Project Name ↗`), print-safe contrast.

## 3-Pass Workflow

### Pass 1: Fact Extraction & Audit
1. Read the user's raw resume and (optional) target job description.
2. Extract only verified facts: roles, dates, tech stack, systems built, scale, and real outcomes.
3. Flag red flags before rewriting: overlapping full-time dates (suggest marking contract/part-time),
   weak agency/portfolio filler projects, or role-title mismatches.

### Pass 2: De-Slop Rewrite
1. Read `references/slop-patterns.md` and `references/before-after.md` before drafting any text.
2. Rewrite Summary, Experience, and Projects under these hard constraints:
   - **Zero banned AI words** (see `references/slop-patterns.md`).
   - **No gerund tails** (never end bullets with `, ensuring...`, `, enabling...`, `, driving...`, `, resulting in...`).
   - **No Rule-of-Three padding** (do not chain three abstract nouns like `scalability, reliability, and maintainability`).
   - **Word cap:** Target 12-20 words per bullet; hard cap at 24 words.
   - **Verb variety:** Never start more than 2 bullets in the same role with the same verb.
   - **No em-dash spam:** Avoid `—` inside bullet bodies.

### Pass 3: Deterministic Lint Gate
1. Save the rewritten resume as Markdown and run:
   ```bash
   python scripts/slop_linter.py <draft_resume.md> --strict
   ```
2. If the linter reports any `ERROR` or a Slop Score > 10, fix the flagged lines and re-run
   until the score is `0` (or every remaining `WARN` is explicitly justified).
3. If Python execution is unavailable in the current environment, manually audit every
   bullet against `references/slop-patterns.md` before outputting.

## Output Format

1. **Audit Summary (max 5 bullets):** Slop Score (Before -> After) and the biggest structural fixes made.
2. **De-Slopped Resume:** Clean Markdown (or formatted HTML/PDF/LaTeX using `templates/`), ready to use.
3. **Open Questions (only if needed):** List any `[NEEDS METRIC]` placeholders or date overlaps the user should clarify.
