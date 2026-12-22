# AI Resume Slop Patterns & Rewrite Reference

Load this file during Pass 2 to eliminate both linguistic and structural tells that
signal AI-generated engineering resumes.

## 1. Banned Vocabulary (Hard Fail)

### Overused AI Verbs
- `spearheaded`, `orchestrated`, `leveraged`, `fostered`, `championed`, `pioneered`
- `catalyzed`, `synergized`, `bolstered`, `elevated`, `harnessed`, `streamlined`
- `revolutionized`, `delved`, `masterminded`, `supercharged`

**Use plain engineering verbs instead:**
`Built`, `Designed`, `Migrated`, `Reduced`, `Fixed`, `Replaced`, `Automated`, `Maintained`, `Debugged`, `Shipped`, `Split`, `Indexed`, `Integrated`, `Wrote`.

### Empty Adjectives & Buzzwords
- `robust`, `seamless`, `seamlessly`, `deterministic`, `granular`, `cutting-edge`
- `pixel-perfect`, `high-performance`, `mission-critical`, `state-of-the-art`
- `bespoke`, `holistic`, `dynamic`, `innovative`, `next-generation`, `world-class`
- `synergy`, `paradigm`, `tapestry`, `landscape`, `excellence`

## 2. Structural & Formatting AI Slop (Just as Obvious as Buzzwords)

### A. Bold Lead-In Colon Spam (The #1 LLM Formatting Fingerprint)
LLMs routinely format every experience bullet as `- **Category Label:** Action...`.
Human engineers almost never write resumes like this.
- **Slop:**
  - `**API Performance:** Optimized PostgreSQL queries on order tables.`
  - `**CI/CD Automation:** Configured GitHub Actions for AWS deployments.`
- **Clean:**
  - `Added composite indexes on order tables, cutting PostgreSQL query latency by 30%.`
  - `Automated build, test, and AWS EC2 deployments with GitHub Actions.`
*(Exception: Bold category labels like `**Languages:** Python, TypeScript` belong ONLY inside the Technical Skills section.)*

### B. Emoji & Icon Clutter
Never use emojis (`📧`, `📱`, `📍`, `🚀`, `💻`, `✅`, `🔹`) in headers, section titles,
or bullets. They break ATS text extraction and scream AI template.

### C. Outdated & Non-Engineering Sections
Remove these sections completely:
- `Career Objective` (replace with a crisp 2-line factual Summary or omit)
- `References` / `References available upon request`
- `Declaration` ("I hereby declare that the above information is true...")
- `Hobbies` / `Interests` / `Personal Details` (Date of Birth, Marital Status, Religion, Father's Name)

### D. Bullet Density & Wall-of-Text Bloat
- Keep **3–5 bullets per role** (hard cap: 6). Merge minor tasks and cut routine duties.
- Target **450–700 words** for a 1-page engineering resume (max ~1,050 words for a 2-page senior resume).

### E. Passive / Weak Openers
Never start bullets with `Responsible for`, `Worked on`, `Assisted in`, `Helped with`,
`Tasked with`, `Involved in`, or `Duties included`. Lead directly with the engineering action verb.

### F. Raw URLs & Skill Self-Ratings
- Replace raw `https://...` URLs in visible text with clickable names (`[ZensisAI ↗](https://zensisai.com)`) or short handles (`github.com/user`).
- Remove subjective skill bars or ratings (`Python 90%`, `React 4/5`, `★★★★☆`).

## 3. Linguistic AI Traps

### A. The Gerund Tail Trap
AI habitually appends a participle clause to sound impressive.
- **Slop:** `Built a Redis caching layer, ensuring low latency and seamless user experiences.`
- **Clean:** `Added a Redis cache for product lookups, cutting median API response time from 420ms to 85ms.`

### B. Rule-of-Three Abstract Inflation
AI loves ending sentences with three vague nouns (`X, Y, and Z`).
- **Slop:** `Refactored the billing service with a focus on system reliability, clean architecture, and long-term maintainability.`
- **Clean:** `Split the monolithic billing service into separate invoice and webhook workers to stop payment retries from blocking checkout.`

### C. Obvious Job-Description Mirroring
Copying exact phrases from the JD into your Summary makes the resume look auto-generated.
- **Slop (when JD asks for "fundamentals-first"):** `Fundamentals-driven Software Engineer who builds reliable systems without over-relying on framework abstractions.`
- **Clean:** `Software Engineer with 4 years of production work in TypeScript and Python, backed by 8 years in Linux server and network administration.`

### D. Vague Scope vs. Concrete Constraints
Replace fluff with actual constraints (scale, protocol, failure mode, or hardware/API name).
- **Slop:** `Engineered a deterministic AI orchestration engine using direct SDKs instead of black-box abstractions, enabling transparent debugging and granular failure recovery.`
- **Clean:** `Built a custom state machine directly on OpenAI and Anthropic SDKs instead of LangChain to control tool-call retries, fallbacks, and error states.`

## 4. Visual Layout Rules (When Exporting HTML/PDF/LaTeX)
- **Single column only** (two-column templates break older ATS parsers and scream Canva/AI template).
- **Monochrome palette** (black text, dark gray metadata, thin hairline dividers — no colored sidebars or skill charts).
