# resume-deslopper

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-111111?style=flat)](./SKILL.md)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat&logo=python&logoColor=white)](./scripts/slop_linter.py)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-Zero-2ea44f?style=flat)](./scripts/slop_linter.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat)](./LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/imtify/resume-deslopper?style=flat)](https://github.com/imtify/resume-deslopper/stargazers)

An open Agent Skill and zero-dependency Python linter that strips **AI resume slop**—buzzword inflation, gerund tails, Rule-of-Three padding, fabricated metrics, and bloated templates—out of software engineering resumes.

---

## Why `resume-deslopper`?

Recruiters and engineering managers spot LLM-generated resumes in seconds. Lines like _"spearheaded robust, cutting-edge solutions, ensuring seamless scalability"_ signal automation instead of engineering depth.

`resume-deslopper` pairs a **3-pass Agent Skill workflow** with a **deterministic Python linter** so every bullet passes the peer test before you hit submit:

1. **Pass 1 — Fact Extraction:** Pulls only verified stack, scale, and outcomes (zero fabricated metrics).
2. **Pass 2 — De-Slop Rewrite:** Strips banned clichés, gerund tails, JD parroting, and fluff.
3. **Pass 3 — Deterministic Lint Gate:** Runs `slop_linter.py --strict` until the Slop Score hits `0`.

---

## Installation

### Option 1: One-Command Install (Agent Skills CLI)

Works with Claude Code, Cursor, OpenCode, and other compatible coding agents:

```bash
npx skills add imtify/resume-deslopper
```

### Option 2: Manual Install (Global Skill)

**Windows (PowerShell):**

```powershell
# Claude Code
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) "$HOME\.claude\skills\resume-deslopper"

# OpenCode / Antigravity / Cursor
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) "$HOME\.agents\skills\resume-deslopper"
```

**macOS / Linux:**

```bash
# Claude Code
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) ~/.claude/skills/resume-deslopper

# OpenCode / Antigravity / Cursor
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) ~/.agents/skills/resume-deslopper
```

### Option 3: Standalone Linter Only (No AI Agent Required)

Requires Python 3.9+ with zero external packages:

```bash
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git)
cd resume-deslopper
python scripts/slop_linter.py sample_resume.md --strict
```

### Option 4: Web AI Users (Claude / ChatGPT / Gemini)

Upload `SKILL.md` and `references/slop-patterns.md` to your Project, Custom GPT, or Gem instructions, then paste your resume and target job description.

---

## Usage

### With an AI Coding Agent

Invoke the skill in either `global-remote` (default) or `local-onsite` formatting mode:

```text
Use resume-deslopper in global-remote mode to audit and rewrite my resume.
```

```text
Use resume-deslopper in local-onsite mode to tailor my resume to this job description.
```

### With the Standalone Linter

```bash
# Standard human-readable audit
python scripts/slop_linter.py my_resume.md

# Fail with exit code 1 if any ERROR exists (useful for agent loops & CI)
python scripts/slop_linter.py my_resume.md --strict

# Machine-readable JSON output + custom bullet word cap
python scripts/slop_linter.py my_resume.md --max-words 22 --json
```

**Sample Output (`sample_resume.md`):**

```text
Resume De-Slopper Report — sample_resume.md
========================================================
Slop Score : 100/100  [AI SLOP DETECTED]
Checked    : 3 bullets | 13 errors | 1 warnings
--------------------------------------------------------
[ERROR] Line   5 | banned-word      | AI cliché detected: 'robust'
[ERROR] Line   9 | banned-word      | AI cliché detected: 'spearheaded'
[ERROR] Line   9 | gerund-tail      | Trailing gerund clause detected: ', ensuring'
[WARN ] Line   9 | bullet-long      | Bullet has 22 words (target <= 20)
```

---

## Before vs. After

| AI Slop                                                                                                                                 | De-Slopped Human Engineer                                                                                                           |
| :-------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------- |
| Engineered a deterministic AI orchestration engine using direct SDKs, enabling transparent debugging and granular failure recovery.     | Built a custom state machine directly on OpenAI and Anthropic SDKs instead of LangChain to control tool-call retries and fallbacks. |
| Streamlined CI/CD pipelines on AWS EC2, driving operational excellence and reducing manual intervention.                                | Automated build, test, and AWS EC2 deployments with GitHub Actions, replacing manual SSH releases.                                  |
| Spearheaded the optimization of mission-critical PostgreSQL queries, ensuring high-performance data retrieval and seamless scalability. | Added composite indexes and rewrote slow joins on order tables, cutting PostgreSQL query latency by 30%.                            |

---

## Repository Structure

```text
resume-deslopper/
├── SKILL.md                     # Core 3-pass Agent Skill workflow
├── references/
│   ├── slop-patterns.md         # Banned vocabulary & structural AI traps
│   ├── before-after.md          # Role-specific concrete rewrite examples
│   └── regional-norms.md        # global-remote vs. local-onsite layout rules
├── scripts/
│   └── slop_linter.py           # Zero-dependency Python linter & Slop Score
├── templates/
│   ├── modern-dev.html          # Clean monochrome print-to-PDF HTML template
│   └── jakes-clean.tex          # Minimal single-column LaTeX template
└── sample_resume.md             # Sloppy resume fixture for quick testing
```

---

## Contributing

Found a new AI cliché or structural pattern that slips past the linter? Open an issue or submit a PR updating `references/slop-patterns.md` and `scripts/slop_linter.py`.

## License

MIT © [imtify](./LICENSE)
