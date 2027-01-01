# asis-tobe

**English** | [한국어](docs/readme_ko.md)

[![skills.sh](https://skills.sh/b/chordpli/asis-tobe)](https://skills.sh/chordpli/asis-tobe)

A Claude Code skill that shows, on **one HTML page**, what a single change does to the data, the API, the server behavior, the screen, and the user. Give it a PR, a branch, an uncommitted working tree, a bundle of PRs across several repos, or an issue. It puts AS-IS and TO-BE side by side, links the layers by cause and effect, and writes down the rollout order.

The page is for reviewers, QA, and planners to read before they open the code. The first screen alone should tell them whether the change is safe to merge, what breaks, and whether it can be rolled back.

![Summary screen: whether the change can be merged as it is, compatibility badge and change phase, verdict, warnings, rollback, rollout order, what changes for users, and three question cards](docs/images/en/summary.png)

Full example documents: [English](examples/example-todo.en.html), [한국어](examples/example-todo.ko.html)

## Quick start

```bash
npx skills add chordpli/asis-tobe -g -a claude-code
```

As a Claude Code plugin (2.1.275 or later):

```text
/plugin install asis-tobe --marketplace chordpli/asis-tobe
```

Or clone it yourself:

```bash
git clone https://github.com/chordpli/asis-tobe.git ~/.claude/skills/asis-tobe
```

`-g` installs it at user level, for every project. Leave it out to install into the current project only. To update, run `npx skills update asis-tobe -g`, or `git pull` in a cloned folder. A plugin install does not update by itself: run `claude plugin update asis-tobe@chordpli` and restart Claude Code, or turn on auto-update for the marketplace in `/plugin`.

Then ask Claude Code in plain words.

```text
Write an AS-IS / TO-BE comparison for this PR, in English
```

The same skill answers requests like these.

```text
Show me what this branch changes on the screen
If I change the server like this, what happens to the app?
Nothing is committed yet. Compare before and after from the working tree
Compare before and after for #412 together with #88 in the web repo
Also make a before/after section for the PR body
```

You can also call it directly with `/asis-tobe`. The document is written in Korean unless you ask for another language.

## What you get

### The first screen is enough to decide

- **Can it be merged as it is.** The first line of the page gives one of three answers, “OK to merge as is”, “Something to do before merging”, or “Do not merge as is” (“ship” instead of “merge” when there is no PR, as in the picture above), and then what has to change or happen first. The build refuses an answer the rest of the page contradicts, such as “OK” over a breaking change. The line under it says whether the tests were run and how many places nobody read, and links to the rollout order and to the open decisions.
- **One badge.** The worst case among “Compatible”, “Broken until reloaded”, “Breaks if rollout order is wrong”, and “breaking change”. “Broken until reloaded” becomes “Old version loses data” when a reload does not bring the lost value back. A consumer outside the repo that could not be checked is judged by the contract: if the change removes, renames, or narrows something it might use, the badge is “breaking change” and a warning names who must confirm.
- **The change phase.** When data or the API contract changes, a tag next to the badge says which step of an expand-and-contract change this is and what that step does, in words for someone who does not know the term, such as “Adds only: the old way still works”. The others are “Moving to the new”, “Removes the old”, and “Old way stops at once” when one release adds and removes. Each has a usual verdict, so a badge that disagrees with it gets a second look.
- **A one-sentence verdict.** In the user's words, with no field names or status codes. When the answer on the first line would change with something that could not be checked, that premise is written right under the verdict, with every way it can come out and how to find out which one is true.
- **Warnings and rollback.** Who runs into what, how many places in the compatibility table break, and whether redeploying the previous version right after shipping is enough to go back. The last moment at which that is still enough is named, here and again in the rollout order right above the step that ends it, and so is a later rollout step that changes the answer. Rollback is not guessed when both versions can be run: the skill opens the migrated data with the previous binary and reports what happened. When it cannot run them, it reads the migration and says which of the two it did.
- **Rollout order.** The safest order the pieces of the change allow, even when they arrived together. One line per step, including the steps a breakage depends on (a server restart, a page reload) and turning on each flag the change sits behind. When the way back is a backup, the commands that make and restore it stand under the table. A change behind a flag is judged with the flag on, and turning the flag off is named as the first way back.
- **What changes for users.** One row per user action, now and after.
- **What was checked.** One line under the summary: whether the tests were run, how many statements were checked again against the code, and how many places are assumed, not verified, or without a capture or a real response.
- **Three question cards.** “To decide”, “Files to open first”, and “How to check”. They are split by what the reader asks, not by the reader's job.

### Each scenario is followed through six steps

One user action is split into Setup, Request, Response, Screen, Logs, and Outcome, each shown before and after. Requests and responses are line diffs of real payloads, and the line that causes a breakage carries a note.

![Scenario rail and the Request step: the list_id field is added and that line carries a breakage note](docs/images/en/scenario-cell.png)

### Screens are captured from running servers

The skill starts both versions, loads the same data into each, and captures the screen. Changed spots get numbered boxes, and each number gets one card describing both sides. The reader can switch between 2-up, swipe, and onion skin.

When the badge is not “Compatible”, the broken state is captured too. Below is the error a user really gets when adding a todo from a page that was open before the deploy.

![Broken-state capture: the same old page, with only the server replaced by the new version, fails to add a todo and shows an error](docs/images/en/broken.png)

### Data is compared as entity diagrams

Tables and fields are drawn before and after, with new tables and fields marked. The model code on both sides and the full field table are folded underneath.

![Entity relationship diagrams before and after: two tables become six, and added fields are marked](docs/images/en/erd.png)

### The layers are linked by cause and effect

A change in the data leads to a change in the API, which reaches a screen and then the user. Each link carries its evidence as `file:line`. On a page about one GitHub repository and its PR, a click on one opens that line on GitHub, at the commit of its side.

![Impact chain: two branches running through data, API contract, screen, and user](docs/images/en/impact.png)

### Compatibility is written per consumer

For each request an already-running old page or old app sends to the new server, one row says whether it breaks, when, and when it becomes safe. The rows that break come first, and on a phone each row becomes a card, so that who breaks and until when stay together. A request the new server accepts while clearing a field the old page has never heard of counts as a breakage. Old server code that still runs beside the new one during a rolling deploy gets a row too. What could not be checked stays “Not verified”. One line under the table says how far the search went: how many places use what changed, how many of them were read to the end, and what the others are. When something breaks, this table comes right after the question cards, before the scenarios.

![Compatibility table: for each request from a page that was already open, whether it breaks, when, when it becomes safe, and the evidence, with a line on how far the search went](docs/images/en/compat.png)

## When it fits and when it does not

### Fits

- A PR changes both server and screen, and reviewers and planners need something to read before it goes up
- A schema or API payload changes and you are worried about clients that are already deployed
- PRs in several repos must be merged and deployed in some order, and that order needs writing down
- A change carries a migration and you want to know beforehand whether it can be rolled back

### Does not fit

- An audit that hunts for every risk. The skill covers the consumers it finds and does not search beyond them.
- A walkthrough that explains the code from start to finish
- A single structure diagram. That is a diagram skill's job.
- Changing code. The skill reads and runs code; it does not edit it.

## How it works

The skill goes through ten steps. The full rules are in [SKILL.md](SKILL.md).

1. Fix the scope: the base commit and the head commit.
2. Assign the changed files to layers. An unchanged layer keeps one line with its evidence.
3. Decide whether the screen really changes. Code can change while the branch stays unreachable with current data; then the screen is the same.
4. Collect real AS-IS and TO-BE artifacts for each layer (real payloads, schema, screens, deployed versions) and fill the six steps of each scenario.
5. Link the layers by cause and effect.
6. Judge compatibility and set the merge and rollout order. Rollback is run when both versions can be started.
7. Mark the changed spots on the captures and pass the render check.
8. Edit the text per language and pass the text check.
9. Fill the document body and build it into one file. Styles, scripts, and captures go inside the HTML.
10. Before reporting, measure the facts in the document again from the source.

The last step is the point of the skill. Commit hashes, line counts, status codes, error strings, test pass counts, and claims such as “none found” are not trusted as written: the commands are run again. Where no real artifact could be obtained, nothing plausible is made up; the document says “Not available” or “Not verified”.

Four checks run before a document is finished. The report names the findings that were kept and the checks that did not run.

- `scripts/structure_lint.py`: the shape of the page. A scenario without its six steps, a changed-step count that does not match the rail, a badge that is not the worst row of the compatibility table, a box number without its description, placeholders left in.
- `scripts/evidence_check.py`: every `file:line` and commit on the page exists in the repository. It does not judge whether the line supports the claim; the re-runs of the last step do.
- `scripts/text_lint.py`: long sentences, filler modifiers, mixed terms for one concept, translationese, and identifiers in the verdict.
- `scripts/render_check.mjs`: opens the document in headless Chrome and checks whether a box leaves its image, whether a narrow screen scrolls sideways or cuts off a table cell, and whether a script throws. It also saves captures in both color themes and at 420px width.

## Requirements

- Claude Code
- Python 3 with `numpy` (used by `diff_boxes.py`, which finds the changed spots between two captures): `python3 -m pip install --user numpy`, or `brew install numpy` for a Homebrew Python
- Node.js with `puppeteer-core` (`npm install -g puppeteer-core`), and Chrome or Chromium. Set `CHROME_PATH` if it is not in a default location.
- The `gh` CLI when working with GitHub PRs

To capture screens, the target project must build and run locally. For a platform that cannot be run, the document says “Not available” and shows test assertions and rendering code instead.

## Fitting it to a project

The skill itself holds no project's commands. Whatever differs per project goes in an adapter note, which the skill reads. It looks in this order and uses the first one found.

1. `<repo>/.claude/asis-tobe.md`
2. `.claude/asis-tobe.md` in the folder that holds several repos
3. A file in `~/.claude/asis-tobe-adapters/*.md` whose first line `repos:` names this repo

A note holds seven things: the command that captures screens, where the API spec and generated code live, how to find the deployed version, how the service is deployed (one instance restarted, or several replaced in turn), where flags are kept and where their production value is, where `puppeteer-core` is installed, and where PR images and documents go. Without a note the skill finds these in the repo and lists the commands it found in its report, so you can move them into a note. Format and examples are in [references/adapters.md](references/adapters.md).

## Output

- One Korean document by default. An English edition is rewritten as English technical writing, not translated, and saved as its own file.
- It is saved where the project's documentation rules or the adapter note say; otherwise `~/Downloads/asis-tobe-<slug>.html`.
- One file, with no external CDN and no image folder. It still opens after being sent through a messenger.
- On request, a markdown edition for the PR body.
- Two color themes, Dusk and Bloom. Readable on a phone, with the keyboard alone, without scripts, and in print.
- A button at the top copies the answer, the warnings, the way back, the rollout order, what to decide, what to check, and how much was checked as Markdown for a PR, an issue, or a chat. Each command that runs as written has its own copy button. Where the browser refuses to copy, the text opens selected.
- After a jump inside the page, a button leads back to the line you were reading.
- A document made by an earlier version takes the current styles and scripts when it is built again from itself: `python3 -I scripts/build.py old.html --out new.html`. The content is not touched.

## Repository layout

```text
SKILL.md                  The skill: principles and the ten steps
references/
  doc-json.md             The shape of doc.json, the facts the model writes
  doc.skeleton.json       Starting doc.json; build.py renders it into the page
  shell.html              Styles and scripts; build.py wraps the body in it
  document.md             Rules for the summary, question cards, and layer sections
  scenario-rail.md        Rules for the six scenario steps
  screens.md              Rules for captures and boxes
  layers.md               What to collect per layer
  compatibility.md        Compatibility table and badge rules per kind of consumer
  domains.md              Scenario skeleton and per-domain mapping
  terms.md                Sentence and terminology rules
  adapters.md             Project adapter notes
scripts/
  code_diff.py            Line diff of code and payloads
  erd.py                  Entity relationship diagrams
  topology.py             Topology: running parts and the calls between them
  diff_boxes.py           Finds changed spots between two captures
  build.py                Builds the document: body + shell, included script output, captures inlined
  structure_lint.py       Structure check
  evidence_check.py       Checks that file:line and commit references exist
  text_lint.py            Text check
  render_check.mjs        Render check
docs/
  readme_ko.md            Korean README
  images/                 README captures (en, ko)
examples/
  example-todo.en.html    Full example document (English)
  example-todo.ko.html    Full example document (Korean)
evals/                    Regression cases for the verdicts (claude plugin eval)
CHANGELOG.md              What changed between versions
```

## Good to know

- One run takes 10 to a little over 20 minutes, depending on the size of the change. It builds both versions, runs them, measures, and measures again at the end.
- One run uses many tokens. Over 15 runs measured before 1.2.0 the median was about 70,000 output tokens and a context that grew to about 357,000 tokens. In 8 of the 15, Claude Code summarized the conversation on the way. On the changes that were run again, 1.2.0 wrote 16 to 24 percent more.
- The document is long. Folded, it can pass 10,000px at 1280px width. It is built so that you decide on the first screen and open only what you need.
- Consumers outside the repo cannot be seen. When the change removes or narrows something they might use, they are “Not verified” and the badge is “breaking change”. When it only adds, they are “No”.

## Privacy

The skill runs on your machine. It has no server, collects nothing, and sends nothing to its author. What Claude reads while it works goes to the model provider, as in any Claude Code session.

- It reads the repositories you point it at and, through your own `gh` login, the pull requests and issues you name.
- It writes one HTML document and its working files to your disk.
- Its scripts make no network calls. `render_check.mjs` opens the local document in your own Chrome. The document loads nothing from the web, and a policy inside it blocks anything that tries.
- Building and running your project to capture screens happens locally, with the commands your project already uses.

## License

[MIT](LICENSE)
