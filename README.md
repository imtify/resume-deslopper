# resume-deslopper

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-111111?style=flat)](./SKILL.md)
[![Web Prompt](https://img.shields.io/badge/Web_Chat-WEB__PROMPT.md-6f42c1?style=flat)](./WEB_PROMPT.md)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat&logo=python&logoColor=white)](./scripts/slop_linter.py)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-Zero-2ea44f?style=flat)](./scripts/slop_linter.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat)](./LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/imtify/resume-deslopper?style=flat)](https://github.com/imtify/resume-deslopper/stargazers)

An open Agent Skill, zero-dependency Python linter, and standalone web chat prompt that remove both **AI content slop** and **templated AI formatting** from software engineering resumes—while enforcing deterministic linting, hyperlink preservation, and ATS-safe export verification. **Engineering-first by default**, with zero-overhead automatic detection for non-tech resumes (HR, Admin, Accounts, Finance, Marketing, Sales, Operations).

![Resume De-Slopper Before vs. After](./assets/before-after.jpeg)

---

## What It Catches

Recruiters and hiring managers spot AI-generated resumes not just by buzzwords, but by **identical formatting fingerprints**. `resume-deslopper` enforces a 3-pass workflow backed by a deterministic linter covering both:

**Content Slop**

- Banned AI clichés (`spearheaded`, `orchestrated`, `leveraged`, `robust`, `seamless`, `granular`, etc.) with `--allow` and inline `<!-- slop-ignore -->` exemptions for genuine technical terms
- Generic non-tech corporate filler under `--profile general` (`results-oriented`, `detail-oriented`, `hardworking`, `team player`, `dynamic professional`, `proven track record`)
- Trailing gerund clauses (`, ensuring...`, `, enabling...`, `, driving...`)
- Abstract Rule-of-Three padding (`reliability, scalability, and maintainability`)
- Passive openers (`Responsible for`, `Worked on`, `Assisted in`), fabricated metrics, and silent title inflation

**Formatting & Structural Slop**

- **Bold lead-in bullet spam** (`- **API Architecture:** Built...` outside Skills — the #1 LLM formatting tell)
- **Outdated sections** (`Career Objective`, `References available upon request`, `Declaration`, `Marital Status`, `Hobbies`)
- **Emoji / icon clutter** (`📧`, `🚀`, `✅`) and **skill progress bars / ratings** (`90%`, `4/5`, `★★★★☆`)
- **Raw bare URLs** (`https://...` in visible text) and **wall-of-text density** (> 6 bullets per role or > 750 words for 1-page resumes)

---

## Domain Profiles (`v1.3.0`)

To support non-tech resumes without diluting software engineering quality, `resume-deslopper` uses a **Zero-Overhead Default + Lazy-Loaded Profile** architecture:

- **`engineering` (default):** Software, DevOps, Data, QA, AI/ML, and IT Infrastructure. Runs `SKILL.md` and `slop_linter.py` directly with 100% strict engineering standards—never loads non-tech rules into context.
- **`general` (auto-detected for non-tech roles):** HR, Admin, Accounts, Finance, Marketing, Sales, Operations, Supply Chain, and General Management. Automatically loads [`references/profile-general.md`](./references/profile-general.md) and runs `slop_linter.py --profile general`:
  - Keeps all AI cliché, gerund-tail, bold-colon spam, `[NEEDS METRIC]`, and PDF/DOCX link checks 100% strict, plus flags corporate filler phrases.
  - Uses `Skills` / `Core Competencies` / `Tools & Systems` instead of `Technical Skills` and plain hiring-manager language instead of engineering jargon.
  - Exempts internal corporate initiatives from GitHub/public project URL hard stops (while still verifying any visible LinkedIn/Portfolio/Behance links).
  - Preserves an existing headshot or `References` section in `local-onsite` or `preserve-layout` when appropriate for local corporate norms (still strips `Declaration`, `Hobbies`, `Marital Status`, `DOB`, `Religion`, and `NID`).

---

## Integrity & Edge-Case Safeguards

Real-world resume workflows fail silently in ways plain text prompts miss. `SKILL.md` (`v1.3.0`) and `slop_linter.py` add pre-rewrite and post-export gates for:

- **Zero-Dependency PDF & DOCX Link Extraction & Parity:** Extracts clickable `/URI` annotations from PDFs (using `pypdf` if available or a pure-stdlib `zlib` fallback) and OpenXML hyperlinks + anchor labels from DOCX files (body, headers, footers, `.rels`, DrawingML, and `HYPERLINK` fields) via `--extract-links` (or `--extract-pdf-links`), automatically re-embeds them, and re-verifies every clickable link in exported PDF/DOCX files.
- **Auto-Locate & Zero-URL Anchor Hard Stop:** If a PDF or DOCX is pasted as plain text/OCR without link metadata, the agent searches the workspace for the source file first. If profile/social anchors (`GitHub`, `LinkedIn`, `Portfolio`, `Kaggle`, `Blog`, `↗`) or public engineering projects still lack URLs, it stops and asks instead of shipping dead links.
- **Redirect & Tracking Unwrapper:** Detects and unwraps `google.com/url?q=...`, Outlook SafeLinks, Facebook redirects, shorteners, and `utm_*` tracking params, while catching leftover template placeholders (`example.com`, `username`, `#`).
- **Fact, Title & Casing Parity:** Preserves exact contact info, role titles (no silent inflation), dates, degrees, certifications, verified metrics, and brand casing (`Next.js`, `FastAPI`, `C#`, `TallyPrime`, `SAP`). Respects NDA/private projects and caps `[NEEDS METRIC]` flags.
- **Broken Input & ATS Checks:** Catches two-column reading-order issues, broken ligatures (`fi`/`fl`), stray Private Use Area glyphs (`\uE000–\uF8FF`, `\uFFFD`), scanned/image-only PDFs, and unescaped LaTeX/HTML characters.
- **Prompt-Injection & File Safety:** Treats resume text strictly as untrusted data (ignoring hidden/white-text instructions), writes outputs to new filenames (`<name>_deslopped.md` / `.pdf` / `.docx`), and cleans up temporary scratch files.

---

## Installation & Quick Start

> [!TIP]
> **Best experience:** Use `SKILL.md` inside a local AI coding agent (Claude Code, OpenCode, Cursor, Windsurf, Antigravity IDE) where `scripts/slop_linter.py` runs automatically as a deterministic gatekeeper.
> **Using ChatGPT, Claude.ai, or Gemini in the browser?** Jump straight to [Option 4: Web Chat Users](#option-4-web-chat-users-chatgpt--claudeai--gemini) and copy [`WEB_PROMPT.md`](./WEB_PROMPT.md).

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

# OpenCode / Cursor
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) "$HOME\.agents\skills\resume-deslopper"

# Antigravity IDE
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) "$HOME\.gemini\config\skills\resume-deslopper"
```

**macOS / Linux:**

```bash
# Claude Code
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) ~/.claude/skills/resume-deslopper

# OpenCode / Cursor
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) ~/.agents/skills/resume-deslopper

# Antigravity IDE
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git) ~/.gemini/config/skills/resume-deslopper
```

### Option 3: Standalone Linter Only (No AI Agent Required)

Requires Python 3.9+ with zero external packages:

```bash
git clone [https://github.com/imtify/resume-deslopper.git](https://github.com/imtify/resume-deslopper.git)
cd resume-deslopper
python scripts/slop_linter.py sample_resume.md --strict
```

### Option 4: Web Chat Users (ChatGPT / Claude.ai / Gemini)

No coding agent or local setup needed (works for both engineering and non-tech resumes):

1. Open [`WEB_PROMPT.md`](./WEB_PROMPT.md) and click the **Copy** button on the prompt block.
2. Paste it into **ChatGPT**, **Claude.ai**, or **Gemini** (or save it as a **Custom GPT**, **Claude Project**, or **Gemini Gem**).
3. Upload your **PDF or DOCX** (or paste your resume text). If your chat has Python/code execution enabled, clickable links are extracted and re-embedded automatically; otherwise, also paste your **profile, social, publication, certification, and project URLs** (standard web uploads without code execution often strip clickable links).

---

## Usage

### With an AI Coding Agent

> [!IMPORTANT]
> **Tip for PDFs & DOCX:** Pass the **local file path** (e.g., `Shift + Right-click` -> `Copy as path` on Windows) or `@mention` a PDF/DOCX stored inside your open workspace folder instead of attaching screenshots or pasting plain text, so the linter can automatically extract and preserve every clickable hyperlink.

Invoke the skill in `global-remote` (default), `local-onsite`, or `preserve-layout` (keep your existing header, section order & layout; de-slop content only) mode:

```text
Use resume-deslopper in global-remote mode to audit and rewrite "C:\Users\you\Desktop\resume.pdf".
```

```text
Use resume-deslopper in local-onsite mode to tailor @resume.md to this job description.
```

```text
Use resume-deslopper in preserve-layout mode to clean up "C:\Users\you\Desktop\resume.pdf" without changing my layout.
```

### With the Standalone Linter

```bash
# Standard human-readable audit (engineering profile by default)
python scripts/slop_linter.py my_resume.md

# Fail with exit code 1 if any ERROR exists (useful for agent loops & CI)
python scripts/slop_linter.py my_resume.md --strict

# Lint a non-tech resume (HR, Admin, Accounts, Finance, Marketing, Sales, Operations)
python scripts/slop_linter.py hr_resume.md --profile general --strict

# Extract and verify clickable hyperlinks inside a PDF or DOCX (--extract-pdf-links also supported)
python scripts/slop_linter.py my_resume.pdf --extract-links
python scripts/slop_linter.py my_resume.docx --extract-links

# Exempt valid domain terminology and allow 2-page length with JSON output
python scripts/slop_linter.py my_resume.md --allow deterministic --max-total-words 1100 --json
```

**Sample Output (`sample_resume.md`):**

```text
Resume De-Slopper Report - sample_resume.md
============================================================
Slop Score : 100/100  [AI SLOP DETECTED]
Checked    : 137 words | 9 bullets | 22 errors | 3 warnings
------------------------------------------------------------
[ERROR] Line   3 | emoji-usage        | Emoji or decorative icon detected (breaks ATS & looks templated)
[ERROR] Line   3 | placeholder-link   | Template placeholder or empty link detected: 'example.com'
[WARN ] Line   3 | raw-url            | Raw URL in visible text ('[https://github.com/alexrahman](https://github.com/alexrahman)'): use anchor text or short handle
[ERROR] Line   5 | outdated-section   | Remove outdated/non-engineering section: 'Career Objective'
[WARN ] Line   9 | skill-rating-slop  | Subjective skill rating/bar detected: '90%'
[ERROR] Line  14 | banned-word        | AI cliché detected: 'spearheaded'
[ERROR] Line  16 | passive-opener     | Weak passive opener detected: 'Responsible for'
[WARN ] Line  13 | bullet-overload    | 'Software Engineer | Acme Corp' has 7 bullets (target <= 6)
[ERROR] Line  14 | bold-leadin-spam   | AI formatting pattern: bold 'Label:' prefix on 3 bullets outside Skills (lines 14, 15, 16)
```

---

## Before vs. After

| AI Slop | De-Slopped Human Engineer |
| :--- | :--- |
| **AI Architecture:** Engineered a deterministic AI orchestration engine using direct SDKs, enabling transparent debugging and granular failure recovery. | Built a custom state machine directly on OpenAI and Anthropic SDKs instead of LangChain to control tool-call retries and fallbacks. |
| **DevOps Automation:** Streamlined CI/CD pipelines on AWS EC2, driving operational excellence and reducing manual intervention. | Automated build, test, and AWS EC2 deployments with GitHub Actions, replacing manual SSH releases. |
| **Database Optimization:** Spearheaded the optimization of mission-critical PostgreSQL queries, ensuring high-performance data retrieval and seamless scalability. | Added composite indexes and rewrote slow joins on order tables, cutting PostgreSQL query latency by 30%. |

---

## Repository Structure

```text
resume-deslopper/
├── SKILL.md                     # Core 3-pass Agent Skill workflow (content, structure & integrity gates)
├── WEB_PROMPT.md                # Standalone 1-click copy-paste prompt for ChatGPT, Claude.ai & Gemini
├── assets/
│   └── before-after.jpeg        # Before vs. After visual comparison card
├── references/
│   ├── slop-patterns.md         # Banned vocabulary, linguistic & formatting AI traps
│   ├── before-after.md          # Role-specific concrete rewrite examples
│   ├── regional-norms.md        # global-remote, local-onsite & preserve-layout rules
│   └── profile-general.md       # Lazy-loaded non-tech profile (HR, Admin, Accounts, Marketing, Ops)
├── scripts/
│   └── slop_linter.py           # Zero-dependency Python slop, structure & PDF/DOCX link linter
├── templates/
│   ├── modern-dev.html          # Clean monochrome print-to-PDF HTML template
│   ├── classic-ats.html         # Traditional serif Harvard/Jake's-style print-to-PDF HTML template
│   ├── compact-1page.html       # Tight 1-page print-to-PDF HTML template for 600–750 word resumes
│   └── jakes-clean.tex          # Minimal single-column LaTeX template
└── sample_resume.md             # Sloppy resume fixture for quick testing
```

---

## Contributing

Found a new AI cliché, formatting pattern, or PDF/DOCX extraction edge case that slips past the checks? Open an issue or submit a PR updating `SKILL.md`, `WEB_PROMPT.md`, `references/slop-patterns.md`, `references/profile-general.md`, or `scripts/slop_linter.py`.

## License

MIT © [imtify](./LICENSE)