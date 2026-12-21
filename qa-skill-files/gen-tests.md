---
description: "Read requirements from an issue tracker, shared doc, design file, web page or local file, write test cases, wait for review, then implement them (web or API), run them headless and open a draft PR."
argument-hint: "<tracker/design URL or file path> [more sources] [suite name]"
---

Generate tests from: **$ARGUMENTS**

Write every message to the user in the language they write in. Follow `<AGENTS.md>`, especially the **Enforced Quality Rules** (no sleeps, `<TIMEOUT_SHORT>`/`<TIMEOUT_LONG>` only, every test ends with an assertion, headless only, compact code, tests go through page objects). Use the scratch folder `.gen-tests/<slug>/` in the repo root (git-ignored), where `<slug>` is a short kebab-case name for the feature.

## 1. Read the sources

Each argument can be one of the following. Read all of them before writing anything.

| Source | How to read it |
|---|---|
| Issue or document in `<ISSUE_TRACKER>` | Tracker connector (`get_issue` with comments and attachments, `get_document`). Also read the linked parent/sub-issues and any doc, design or chat link inside it |
| Shared cloud doc | `<DOCS_TOOL>` connector (`read_file_content`) |
| Published artifact / note | Docs connector (`read`) |
| Design file | `<DESIGN_TOOL>` connector (`get_design_context`, `get_screenshot`) for labels, states, error texts |
| Chat thread | `<CHAT_TOOL>` connector (`slack_read_thread`) |
| Swagger/OpenAPI (`.json`/`.yaml` file or URL) | Read the file, or WebFetch the URL |
| Other public URL | WebFetch |
| Local `.pdf` / `.docx` / `.md` / `.txt` | Read the file (use the pdf/docx skill for those formats) |
| Other SaaS trackers | Use the connector if it is connected. If it needs authorization, tell the user to authorize it in connector settings, ask them to paste the content or export it, and stop |

If no argument was given, ask for the link and stop. If a source cannot be opened, say which one and why, and continue only if the rest is enough.

When there are several sources:
- Arguments are separated by spaces; read every one of them. Also follow the doc, design and chat links found inside the sources, one level deep, and skip links already read.
- Note for each rule which source it came from, so each test case can point to its source.
- When two sources disagree (for example the ticket says 50 characters and the design shows 30), do not pick one: add it to **Open questions** with both values and their sources.
- If they describe more than one feature, write one section per feature in `cases.md`, and ask before implementing whether they go into one PR or separate PRs.

Write a short summary into `.gen-tests/<slug>/source.md`: the feature, the rules it states (validation, limits, roles, error messages, states), the API endpoints with request/response shapes, and the links read.

## 2. Pick the suite and the test type

- Work out the product from the source and map it to a suite:

  | Product | Suite folder | POM folder | Locators | `<ENV_VAR>` |
  |---|---|---|---|---|
  | `<PRODUCT_A>` | `<TESTS_DIR>/<suite-a>` | `<POM_DIR>/<suite-a>` | `<LOCATOR_DIR>/<suite-a>` | `<env-a>` |
  | `<PRODUCT_B>` | `<TESTS_DIR>/<suite-b>` | `<POM_DIR>/<suite-b>` | `<LOCATOR_DIR>/<suite-b>` | `<env-b>` |
  | … | … | … | … | … |

  If the user named a suite, use it. If the product is unclear or not in this table, ask.
- **API** tests when the source describes endpoints or the user asks for API tests; **web** tests otherwise. Both are fine for one source.
- Read the existing specs, POM classes and locator files of that suite. Search them for the feature (titles, tags, endpoint paths) and list what is **already covered**, so new cases do not duplicate it.

## 3. Write the test cases

Write `.gen-tests/<slug>/cases.md` with one table row per case:

| ID | Title | Type | Priority | Preconditions | Steps | Expected result | Source |
|---|---|---|---|---|---|---|---|

- **Type**: positive, negative, boundary, permission, UI, or API.
- **Priority**: P1 (the main flow and anything that loses data or money), P2 (validation and error handling), P3 (cosmetic).
- **Source**: the section or comment of the source the case comes from.
- Cover the main flow, every validation rule and error message, the limits (min, max, empty, too long, wrong format), the roles and permissions, and the states (loading, empty, disabled). For API cases also cover status codes, required fields, auth (missing or invalid token) and the response schema.
- Only write expected results the source states. When the source does not say what should happen, do not guess: list it under **Open questions** at the end of the file.
- Mark cases that already exist in the suite as "covered by `<file>:<line>`" instead of writing them again.

## 4. Stop for review

Show the user the table (or a short version of it if it is long), the open questions, and the path to `cases.md`. Ask with AskUserQuestion: implement all P1+P2 cases (recommended), implement all cases, or let them choose. Wait for the answer. If they edit `cases.md` or answer the open questions, re-read it before continuing.

## 5. Implement

Create a new branch from an up-to-date `main` (`test/<suite>-<slug>`); never work on `main`.

**Web (non-BDD)**
- Put the spec in the suite folder. Use plain Playwright `test()` with tags (`@regression`, plus the case ID from the source, e.g. `@<case-id>`, when the source has one).
- Put every action and check in the suite's POM class, and every selector in the suite's locator JSON. Reuse existing methods and locators first.
- For new selectors, look at the real page instead of guessing: write a short probe spec in `<TESTS_DIR>/<suite>/_tmp/` that opens the page headless and prints the elements' `data-testid`, role, label and text, then delete it. Prefer `data-testid`, then role + name, then text.
- Use the suite's helpers for login, OTP (`<UTILS_DIR>/<otp-helper>.ts` through the suite's `otpHelper`), email aliases (`<UTILS_DIR>/emailHelper.ts`) and fake data (`<UTILS_DIR>/fakerHelper.ts`). Wallet tests use `<FIXTURE_DIR>/<wallet>Fixture.ts` and the `@<wallet>` tag.

**BDD suite**
- Add scenarios to `<TESTS_DIR>/<suite>/features/<feature>.feature`, steps to `step_definitions/*.steps.ts`, actions to `<POM_DIR>/<suite>/<page>Page.ts`, selectors to `<LOCATOR_DIR>/<suite>/*.json`. The last `Then` of each scenario must assert something.

**API**
- Put specs in `<TESTS_DIR>/<suite>/api/`. Create a small client class in `<POM_DIR>/<suite>/api/<name>Api.ts` that builds requests with `playwright.request.newContext({ baseURL: envs.<API_BASE_URL_VAR> })` and exposes one method per endpoint. Specs call these methods and assert on status and body.
- Keep request bodies and expected error messages in `<DATA_DIR>/<suite>/api/*.json`.
- Never copy an old API spec style that uses `waitForTimeout`. Wait for the OTP with the `<email-service>` helper instead.

Every test must end with an assertion that checks the expected result of its case.

## 6. Run and fix

- Check the types with `NODE_OPTIONS=--max-old-space-size=8192 npx tsc --noEmit -p .` and count the errors in the files you touched.
- The local env file may override the shell's `<ENV_VAR>`. Back it up to the scratch folder, set `<ENV_VAR>` to the suite's value, run, and always restore it afterwards (use `trap`).
- Run only the new tests, headless: `npx playwright test <spec> --project=chromium --workers=1 --reporter=list`. BDD suites: `npx playwright test <TESTS_DIR>/<suite>/<bdd-runner>.spec.ts --project=chromium -g '<scenario>'` without `--headed`.
- When a test fails, read the error, the screenshot and the trace. Fix test-side problems (selectors, waits for a real condition, test data) and run again, at most 3 rounds.
- If the app does not do what the source says, that is a **product bug** or a gap in the source, not a test problem. Never weaken the assertion to make it pass. Mark the test with `test.fail()` and a one-line reason that links the source, and list it in the report.
- Test environments may rate-limit OTP emails. If signups fail with a rate-limit error, wait a few minutes between runs instead of changing the test.
- Delete `<TESTS_DIR>/<suite>/_tmp/` before committing.

## 7. Open a draft PR

- Commit with a message like `test(<suite>): <feature> — <n> cases from <source>`. Push and open a **draft** PR.
- PR body: the source links; a table mapping each case ID to the test (`file:line`) and its result (passed / `test.fail` product bug / not implemented and why); the open questions; and the local run command and result.
- Commits, branches, PR titles, PR bodies and code comments contain only what changed and why. Add no attribution, footer or link for any tool used to produce them.

## 8. Report to the user

Give the PR link, how many cases were written and implemented, the local results, the product bugs found (with the case and what the app did), and the open questions still waiting for an answer.
