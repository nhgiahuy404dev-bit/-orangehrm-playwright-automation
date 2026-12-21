# QA skill files — sanitised bundle

Three reusable command/skill files for an automated test workflow. Every project-identifying
value (product names, suite folders, environment keys, CI workflow names, vendors) has been
replaced by a placeholder. Nothing about any specific product, team or repository remains.

## Files

| File | Purpose |
|---|---|
| `gen-tests.md` | Read requirements from a tracker/doc/design, write test cases, wait for review, implement them (web or API), run headless, open a draft PR |
| `heal-ci.md` | Heal a failed CI run end-to-end: read failures, classify them, fix test-script issues, verify locally, open a draft PR, list product bugs |
| `test-healer.md` | Diagnose a failed CI run from a chat thread, classify each failure, fix test issues with a PR, flag product bugs |

## Placeholders to fill in

| Placeholder | Meaning |
|---|---|
| `<PRODUCT_A>`, `<PRODUCT_B>` | Product / suite name |
| `<suite-a>`, `<suite-b>` | Test folder of a suite |
| `<env-a>`, `<env-b>` | Value of the environment variable for a suite |
| `<TESTS_DIR>`, `<POM_DIR>`, `<LOCATOR_DIR>`, `<DATA_DIR>`, `<UTILS_DIR>`, `<FIXTURE_DIR>` | Repo folders |
| `<ENV_VAR>` | Variable that selects the run environment |
| `<API_BASE_URL_VAR>` | Variable holding the API base URL |
| `<TIMEOUT_SHORT>`, `<TIMEOUT_LONG>` | Standard timeout constants of the repo |
| `<ISSUE_TRACKER>`, `<DOCS_TOOL>`, `<DESIGN_TOOL>`, `<CHAT_TOOL>` | Ticket / docs / design / chat tool |
| `<CI>` | CI system |
| `<BDD_RUNNER>` | BDD runner of the repo |
| `<email-service>` | Test email / OTP service |
| `<wallet>` | Wallet or browser extension used by tests |
| `<case-id>` | Test case id in the tracker |
| `<AGENTS.md>` | Repo quality-rules file |
| `<repo>/commands/<file>.md` | Internal commands folder |

## Before you share

- [ ] Grep all files for your own product, suite, env and vendor names — must return nothing.
- [ ] Decide whether you keep the methodology itself (the A/B/C classification, the "undetermined
      when evidence is missing" rule). That is the real value of these files and cannot be
      removed without emptying them.
- [ ] Do not attach the original quality-rules file, repo screenshots or real PR links.
