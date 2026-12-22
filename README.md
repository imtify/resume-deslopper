# resume-deslopper

An open Agent Skill + deterministic Python linter that removes **AI resume slop** (buzzword inflation, gerund tails, Rule-of-Three padding, fabricated metrics, and cluttered templates) from software engineering resumes.

## Why?
Recruiters and engineering managers spot AI-written resumes in seconds. Phrases like *"spearheaded robust, cutting-edge solutions, ensuring seamless scalability"* hurt credibility instead of helping. `resume-deslopper` enforces a strict 3-pass workflow backed by a zero-dependency linter.

## Structure
```text
resume-deslopper/
├── SKILL.md                     # Agent Skill instructions (open Agent Skills standard)
├── references/
│   ├── slop-patterns.md         # Banned clichés & structural AI traps
│   ├── before-after.md          # Concrete engineering rewrites
│   └── regional-norms.md        # Global-remote vs. local-onsite norms
├── scripts/
│   └── slop_linter.py           # Zero-dependency Python linter & Slop Score
├── templates/
│   ├── modern-dev.html          # Clean print-to-PDF HTML template
│   └── jakes-clean.tex          # Minimal monochrome LaTeX template
└── sample_resume.md             # Sample sloppy resume to test the linter
```

## Quick Test (Local)

Run the linter directly (Python 3.9+, no `pip install` needed):

```bash
python scripts/slop_linter.py sample_resume.md --strict
```

JSON output (great for CI or agent pipelines):

```bash
python scripts/slop_linter.py sample_resume.md --json
```

## Using as an Agent Skill

Copy the `resume-deslopper/` folder into your coding agent's skills directory:
- **Claude Code:** `~/.claude/skills/resume-deslopper/`
- **OpenCode / Antigravity / Cursor:** `.agents/skills/resume-deslopper/` (project or global skills folder)

Then prompt your agent:
> "Use resume-deslopper in local-onsite mode to audit and rewrite my resume against this JD."

## Before vs. After

| AI Slop | De-Slopped Human Engineer |
| :--- | :--- |
| Engineered a deterministic AI orchestration engine using direct SDKs, enabling transparent debugging and granular failure recovery. | Built a custom state machine directly on OpenAI and Anthropic SDKs instead of LangChain to control tool-call retries and fallbacks. |
| Streamlined CI/CD pipelines on AWS EC2, driving operational excellence and reducing manual intervention. | Automated build, test, and AWS EC2 deployments with GitHub Actions, replacing manual SSH releases. |

## License
MIT
