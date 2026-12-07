# Issue tracker: GitHub

Issues and specs live in GitHub Issues for `jasonlau427/dotfiles`. Use the
`gh` CLI and the installed `gh-accounts` skill for all operations.

## Conventions

- Create: `gh issue create --title "..." --body "..."`. Use a heredoc for
  multi-line bodies.
- Read: `gh issue view <number> --json number,title,body,labels,comments`.
- List: `gh issue list --state open --json number,title,body,labels,comments`,
  with appropriate `--label` and `--state` filters.
- Sub-issues: use `gh issue create --parent <parent> ...` or
  `gh issue edit <parent> --add-sub-issue <child>` with gh 2.94+. If
  unavailable, put `Part of #<parent>` at the top of the child body.
- Blocking: use GitHub's native issue dependencies:
  `gh issue create --blocked-by <n>,<n> ...` or
  `gh issue edit <child> --add-blocked-by <blocker>` with gh 2.94+. If
  unavailable, put `Blocked by: #<n>, #<n>` at the top of the child body.
  A ticket is unblocked when every blocker is closed.
- Count open blockers: `gh api repos/{owner}/{repo}/issues/<n> --jq
  .issue_dependencies_summary.blocked_by`.
- Comment: `gh issue comment <number> --body "..."`.
- Apply or remove labels: `gh issue edit <number> --add-label "..."` or
  `--remove-label "..."`.
- Close: post an explanation with `gh issue comment`, then run
  `gh issue close <number>`.

Before the first issue creation in a session, verify the target with
`gh repo view --json nameWithOwner`. File issues only in the user's repo.

## Pull requests as a triage surface

**PRs as a request surface: no.**

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Read the GitHub issue as described above.

## Wayfinding operations

The map is an issue labelled `wayfinder:map`. Link child tickets as
sub-issues where available, or use a task list and `Part of #<map>`.
Label children `wayfinder:<type>` (`research`, `prototype`, `grilling`,
or `task`). Use the blocking convention above.

For the frontier, list open children, exclude assigned or blocked tickets,
and take the first in map order. Claim with
`gh issue edit <n> --add-assignee @me`. To resolve, comment with the answer,
close the ticket, and append a context pointer to the map.
