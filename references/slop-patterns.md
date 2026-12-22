# AI Resume Slop Patterns & Rewrite Reference

Load this file during Pass 2 to eliminate linguistic tells that signal AI-generated resumes.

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

## 2. Structural AI Traps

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

### E. Agency / UI Fluff on Systems Roles
When targeting backend, full-stack, or systems roles, cut filler phrasing like `pixel-perfect UI`, `immersive browsing experience`, and `cross-browser compatibility` unless applying for a dedicated UI/Design Engineer role.

## 3. Formatting & Layout Anti-Slop Rules
- **Single column only** (two-column templates break older ATS parsers and scream Canva/AI template).
- **Monochrome palette** (black text, dark gray metadata, thin hairline dividers — no skill progress bars, icons, or colored sidebars).
- **Clean links:** Use clickable project names (`Project Name ↗`) or short readable handles (`github.com/user`) instead of raw `https://...` URLs.
