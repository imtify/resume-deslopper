# General (Non-Tech) Resume Profile

Load this file **only** when Pass 0 detects a non-engineering resume (HR, Admin,
Accounts, Finance, Marketing, Sales, Operations, Supply Chain, Customer Support,
Legal, Healthcare Admin, or General Management). Never load this file for software,
DevOps, data, QA, or AI/ML resumes.

## What Stays 100% Strict (Unchanged from Core Rules)

- **Zero Hallucination & Title Integrity:** Never invent revenue, headcount, budget,
  conversion rates, or savings. Mark at most 2–3 high-impact gaps with `[NEEDS METRIC: ...]`.
- **Content Slop:** Zero banned AI verbs/adjectives, zero gerund tails (`, ensuring...`,
  `, driving...`, `, fostering...`), zero passive openers (`Responsible for`, `Duties included`,
  `Assisted in`), and zero Rule-of-Three abstract chains.
- **Formatting Slop:** Zero bold-colon bullet prefixes outside Skills, zero emojis,
  zero skill progress bars/ratings (`90%`, `4/5`, stars), and zero raw `https://...` URLs.
- **Density & Verb Caps:** 3–5 bullets per role (hard cap 6), 12–20 words per bullet
  (hard cap 24), max 2 repeats of the same opening verb.
- **PDF/DOCX Link Guard:** Extract, unwrap redirects/tracking params, re-embed, and
  post-export verify every link that *is* present (LinkedIn, portfolio, Behance,
  publications, `mailto:`, `tel:`).

## Non-Tech Overrides (Where `general` Differs from `engineering`)

1. **Peer Test (Tone):**
   - Write as an experienced department head or hiring manager speaks over coffee—plain,
     concrete operational language, not corporate brochure copy and not software jargon.
2. **Additional Non-Tech Fluff to Cut:**
   - Remove generic filler: `results-oriented`, `detail-oriented`, `hardworking`,
     `self-motivated`, `team player`, `go-getter`, `dynamic professional`,
     `proven track record`, `fast-paced environment`, `think outside the box`,
     `wear many hats`, `go above and beyond`.
3. **Section Naming:**
   - Use **`Skills`**, **`Core Competencies`**, or **`Tools & Systems`** instead of
     `Technical Skills` (e.g., `MS Excel (Pivot Tables, XLOOKUP)`, `TallyPrime`, `SAP`,
     `QuickBooks`, `HRIS`, `Oracle ERP`, `Meta Ads Manager`, `GA4`, `HubSpot`).
4. **Projects & Link Hard-Stop Exemption:**
   - Do **not** trigger the Zero-URL Hard Stop for missing GitHub or public project links;
     most corporate, HR, finance, and operations initiatives are internal.
   - Still trigger the Hard Stop if a **visible link label** (`LinkedIn`, `Portfolio`,
     `Behance`, `Website`, `Live`) appears in the resume with no resolved URL attached.
5. **Local Corporate Section Norms (`local-onsite` & `preserve-layout`):**
   - Always remove `Declaration`, `Hobbies`, `Marital Status`, `Date of Birth`, `Religion`,
     `Father's/Mother's Name`, and `National ID / Passport`.
   - Replace generic `Career Objective` with a 2-line factual `Summary` (unless explicitly
     kept in `preserve-layout`).
   - **Photo & References:** In `global-remote`, always strip both. In `local-onsite` or
     `preserve-layout`, if the source resume already includes a professional headshot or
     `References` (common for local corporate, RMG, banking, and NGO roles), preserve them
     cleanly—or note in Open Questions that they can be removed to tighten page count.

## Tone Calibration (Non-Tech Before -> After)

- **HR & Admin**
  - *Slop:* `**Employee Onboarding:** Responsible for spearheading onboarding workflows and attendance tracking in HRIS, ensuring seamless compliance and employee satisfaction.`
  - *Human:* `Managed new-hire onboarding paperwork, attendance logs, and leave records in HRIS.`
- **Accounts & Finance**
  - *Slop:* `**Accounts Reconciliation:** Leveraged TallyPrime and Excel to streamline monthly vendor billing and ledger reconciliation, driving financial accuracy and operational excellence.`
  - *Human:* `Reconciled monthly ledgers and vendor invoices in TallyPrime and Excel, resolving billing discrepancies before month-end close.`
- **Marketing & Growth**
  - *Slop:* `**Campaign Execution:** Orchestrated high-impact Meta Ads campaigns across key demographics, maximizing brand visibility and driving robust lead generation.`
  - *Human:* `Ran paid Meta Ads campaigns, testing ad creatives and audience segments to lower cost per lead [NEEDS METRIC: % reduction or lead count].`