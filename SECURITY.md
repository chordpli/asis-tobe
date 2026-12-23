# Security Policy

## Supported versions

Only the latest release on `main` gets fixes. Update with `npx skills update asis-tobe -g`, with `claude plugin update asis-tobe@chordpli` for a plugin install, or with `git pull` in a cloned folder.

## Reporting a vulnerability

Report it privately through GitHub: open the [Security tab](https://github.com/chordpli/asis-tobe/security) and choose **Report a vulnerability**. Please do not open a public issue for it.

Include the version or commit, the steps to reproduce, and what an attacker could do with it. You will get a reply within 7 days.

## Scope

asis-tobe is a set of instructions and local scripts that Claude Code runs on your machine. The scripts make no network calls; `render_check.mjs` opens the generated page in your local Chrome. Reports about these scripts, such as a crafted repository or page that makes them read or write outside the work folder or run unintended commands, are in scope.

Claude Code itself, and how it sends code to the model, are out of scope. Report those to Anthropic.
