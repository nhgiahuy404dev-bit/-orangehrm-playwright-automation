---
description: "Heal a failed CI run end-to-end: read the failures, fix test-script issues, verify locally (headless), open a draft PR, and list product bugs."
argument-hint: "<ci run URL or run ID>"
---

Heal the `<CI>` run: **$ARGUMENTS**

Do the whole flow below without stopping to ask, except where a step says to ask. Stay inside the commands this guide uses (`gh run`, `gh pr create`, `git`, `jq`, `npx tsc`, `npx playwright test`) and never use `git push --force`, `git reset --hard` or `rm` outside `.heal/`. Write every message to the user in the language they write in. Follow `<AGENTS.md>`, especially the **Enforced Quality Rules** (no sleeps, `<TIMEOUT_SHORT>`/`<TIMEOUT_LONG>` only, every test ends with an assertion, headless only).

## 1. Identify the run

- Take the run ID from the argument (the number after `/runs/`). If no argument was given, ask for the run URL and stop.
- `gh` must be installed and logged in. If `gh` is missing or `gh auth status` fails, tell the user to install it and run `gh auth login`, then stop.
- `gh run view <id> --json workflowName,headBranch,headSha,conclusion,url,createdAt`
- Map the workflow to its suite and env file:

  | Workflow | Suite folder | `<ENV_VAR>` |
  |---|---|---|
  | `<suite-a>-e2e-test` | `<TESTS_DIR>/<suite-a>` | `<env-a>` |
  | `<suite-b>-e2e-test` | `<TESTS_DIR>/<suite-b>` | `<env-b>` |
  | … | … | … |

## 2. Collect the failures

Use the scratch folder `.heal/<id>/` in the repo root (git-ignored); call it `<scratch>` below.

- Preferred: `gh run download <id> -n <results-artifact> -D <scratch>` gives `results.json`. List failed and flaky tests with:
  ```bash
  jq -r '.. | objects | select(has("specs")) | .specs[] | select(any(.tests[]?; .status == "unexpected" or .status == "flaky")) | "\(.tests[0].status)\t\(.file):\(.line)\t\(.title)"' results.json
  ```
  Each test's `results[]` holds every attempt with `error.message` and the failing line; read all attempts, since a flaky test fails first and passes on retry.
- Fallback (older runs without that artifact): `gh run view <id> --log`. Do not trust the run's green/red conclusion: some workflows finish "success" even when scenarios failed, so always read the test results.
- **Evidence is mandatory for every failure**, not only unclear ones. Download it (`gh run list`/`gh api repos/{owner}/{repo}/actions/runs/<id>/artifacts` shows the names):
  - Playwright suites: `gh run download <id> -n <evidence-artifact> -D <scratch>/evidence` → each test's `error-context.md` (page snapshot at the failure) and `test-failed-*.png`.
  - BDD suites: `gh run download <id> -n <bdd-artifact> -D <scratch>/evidence` → screenshots in the report's `data/*.png`, step results in `cucumber-results/part-*.json`.
  - Look at the screenshot of every failed attempt and write down what the page shows (an app error message? a spinner still running? the form unchanged? a different page?). If the artifacts have expired or contain nothing for that test, say "no evidence" for it.

## 3. Check whether it is already fixed

`git fetch origin` and compare the run's `headSha` with `origin/main`. If commits since then touched the failing spec or its POM, read them; a failure already fixed on main needs no new change, so say so.

## 4. Classify each failure

Use the Type A / B / C definitions in `<repo>/commands/<test-healer>.md` (Step 4): A = test script, B = product bug, C = infrastructure/flaky. Read the failing test, its POM methods and locators before deciding. Look in particular for:
- tests acting on shared data that parallel workers also change (for example "row 1" of a shared list), instead of the record the test created;
- actions taken before the UI or form has loaded (typing before an API fill, clicking before the list is interactive);
- reads of a table or list before it has refreshed after an action.

Base the class on what the evidence shows, not on a guess about timing. Classify as **A only if the evidence supports a test-side cause** (for example the snapshot shows the expected UI was there but the test looked for a stale selector, or acted on another worker's record). In particular:
- "it probably takes longer than the timeout" is only A if the evidence shows the app still working (spinner, loading text, pending request) when the test gave up; if the screenshot shows the app idle with nothing happening, it is not a timing problem.
- the app showing an error, or not reacting to a correct action, is B.
- if the evidence is missing or does not settle it, the class is **undetermined**: do not edit code for it; report what the screenshot shows and what to check next.

Never weaken an assertion, remove a wait, or raise a timeout to hide a product bug.

## 5. Fix the Type A failures

- Always work on a new branch, never on `main`. Do not ask, whatever branch is checked out:
  ```bash
  git fetch origin
  git checkout -b <branch> origin/main   # if the name exists, append -2
  ```
  Name the branch so a reader knows what and where without opening it: `fix/<suite>-<where>-<cause>`, lowercase kebab-case, at most ~50 characters, no run ID. `<where>` is the page/feature or POM helper fixed, `<cause>` the root cause in 2–4 words. Examples: `fix/<suite>-<page>-shared-row-data`, `fix/<suite>-<page>-form-not-loaded`, `fix/<suite>-<page>-item-not-selected`. When one PR fixes several unrelated causes, name the main one.
  Uncommitted changes already in the working tree come along but are not yours: never stage or commit them (stage only the files you changed). If the checkout fails because of a conflict with them, stop and report it.
- Fix at the shared POM helper when several tests share the cause; keep diffs small and in the surrounding style.
- Name new variables and helpers short and self-explanatory, in the file's existing style (camelCase, same prefixes as nearby code): `rowName`, `saved`, `openRowEdit`, not `x`, `tmp2` or `theNameOfTheFirstRowInTheTable`. A name should say what it holds or does, so it needs no comment.
- Do not add code comments in the change; the cause goes in the PR description. Remove any comment that your change made wrong.
- Type-check each changed spec (whole-project `tsc` runs out of memory):
  ```bash
  npx tsc --noEmit --skipLibCheck --resolveJsonModule --esModuleInterop --target es2020 --moduleResolution node --module commonjs <spec files>
  ```

## 6. Verify locally (headless)

The local env file may force `<ENV_VAR>` regardless of the shell, so setting it inline can still hit the wrong app. Use a scratch config that loads the suite's env file last (do not edit the local env file):

```js
// <scratch>/suite.config.js — replace ENV_NAME with the <ENV_VAR> value from step 1
const repo = "<absolute repo path>"
const path = require("path")
const dotenv = require(path.join(repo, "node_modules/dotenv"))
const load = () => {
  dotenv.config({ path: path.join(repo, ".env.ENV_NAME"), override: true })
  process.env.ENV_VAR_NAME = "ENV_NAME"
}
load()
const base = require(path.join(repo, "playwright.config.ts")).default
load()
module.exports = {
  ...base,
  testDir: path.join(repo, "<TESTS_DIR>"),
  outputDir: path.join(__dirname, "results"),
  reporter: [["line"]],
  use: { ...base.use, baseURL: process.env.BASE_URL },
}
```

Rerun **exactly the tests that failed in the run** (the same spec/scenario and tag), not a related or easier one: a different test passing proves nothing about the fix. Run from the repo root, twice each:

```bash
npx playwright test -c <scratch>/suite.config.js <spec files> --project=chromium -g "<case-id>|<case-id>" --repeat-each=2
```

Long runs go in the background; never use `--headed`. For BDD suites, run their headless npm script with the failed scenario's tag or name instead. If a fix still fails, read the new screenshot/error, adjust, and rerun. Report honestly if it cannot be made to pass.

**If the failed test cannot be run locally** (it needs a fresh wallet seed, a live OTP inbox, data that cannot be recreated, …), the fix is **unverified**: undo the code change (`git checkout -- <files>`), and put the proposed change and the reason it could not be run under "Unverified" in the report. Never substitute another test's result for it.

## 7. Open a draft PR

Only for Type A fixes whose own failing test passed locally (step 6). Nothing else goes in the PR: no unverified or undetermined changes. If no fix qualifies, open no PR and skip to step 8.

```bash
git add <changed files>
git commit -m "fix(<suite>): <where> — <cause, short>"
git push -u origin <branch>
gh pr create --draft --base main --title "fix(<suite>): <where> — <cause, short>" --body-file <scratch>/pr-body.md
```

The PR body is the report from step 8, plus the source run URL.

Commits, branches, PR titles, PR bodies and code comments contain only what changed and why. Add no attribution, footer or link for any tool used to produce them.

## 8. Report

End with this report (in the user's language):

```
## Heal report — <workflow> run <id>
Failed: N, flaky: M

### Fixed (test script) — PR: <link>
- `file:line` <case-id> — evidence (what the screenshot/snapshot showed) → cause → change; local result of that same test (e.g. 2/2 passed)

### Unverified (not in the PR)
- `file:line` <case-id> — evidence → suspected cause → proposed change; why the test could not be run locally

### Undetermined (needs a person)
- `file:line` <case-id> — what the evidence shows, why it does not settle A vs B, what to check next

### Product bugs (raise with dev)
- `file:line` <case-id> — expected vs actual, evidence

### Infrastructure / already fixed on main / not fixed
- `file:line` <case-id> — reason

### For you
- [ ] Review the draft PR, remove leftovers, mark it ready and merge
- [ ] Raise the product bugs above with the dev team
```
