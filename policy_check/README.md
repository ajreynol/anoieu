# Repository policy checking

This directory owns anoieu's policy-checking responsibilities: the checker,
contract, documentation-currency report and regression fixtures. It is separate
from static analysis, fuzzing and their bug database.

| file | responsibility |
| --- | --- |
| [`checker.py`](checker.py) | versioned mechanical checks and CLI |
| [`currency.py`](currency.py) | advisory documentation-currency report |
| [`outbound.py`](outbound.py) | links into other ecosystem trees, resolved against local checkouts. A command, never a gate |
| [`tests/`](tests) | contract snapshot and reader/adoption fixtures |
| [`maintenance.md`](maintenance.md) | guidance for maintaining and extending checks |

Run `python3 -m policy_check.tests` for the focused suite. The repository suite
also runs it. `python3 -m policy_check` and the stable human launcher
`python3 scripts/policy_check.py` use the same implementation. The shared CI
workflow remains in [`.github/workflows/policy.yml`](../.github/workflows/policy.yml),
where GitHub requires it. How the decisions below were reached, with dates and
the reports that prompted them, is in
[the history](../docs/history.md#the-policy-checkers-contract-1-record).

## The policy checker contract

Use the latest anoieu implementation and select the mechanical policy contract:

```bash
python3 scripts/policy_check.py --policy-version 1 --root path/to/repository
```

The implementation receives fixes without requiring each consumer to maintain
an anoieu commit pin. The contract selects the requirements the consumer is
checked against. `--version` prints the full implementation commit; every check
run logs that commit, the selected contract, and the repository being checked.

**What a joining repository is actually asked for is two files**: a README whose
maintenance note declares membership, and the workflow below. Everything else
this checker carries reports `skip` naming the path that would switch it on —
*nothing at docs/discussion.md — this check turns on if you add one*. Kanon's
joining section is the authority on what is asked; this page says what the
checker does with it.

**The checker is never the authority on what the policy says.** Where a pinned
checker and the current policy disagree, write what the policy publishes and move
the pin to a green commit.

## What version 1 promises

Version 1 is the mechanical contract introduced on 2026-09-17. It is the
default, and the default stays 1 even when additional versions are introduced.
CI consumers should spell it explicitly. It is not a version of kanon's
governance documents and does not declare that all of the shared policy is
mechanically checked.

Within version 1:

- Requirements and their applicability remain stable. Adding an obligation or
  applying an existing one to more repositories requires a new contract.
  Removing or narrowing one can only turn a failure into a pass, so it stays
  inside contract 1.
- Blocking checks remain blocking; advisory checks remain advisory. Changing
  severity requires a new contract.
- Implementation bugs can be fixed. Correcting a false positive can make a
  failing tree pass; correcting a missed violation can make a passing tree
  fail. Stability preserves the requirements, not bugs in their implementation.
- The entry point `scripts/policy_check.py`, `--root`, `--policy-version`,
  `--coverage`, and `--version` remain supported. A file move must retain a
  forwarding entry point.
- Exit codes are 0 for no blocking findings, 1 for blocking findings, and 2 for
  invalid command arguments, including an unsupported contract. Unknown
  contracts are never silently treated as the latest supported version. A
  `--root` outside a Git work tree is invalid too: the checks enumerate
  committed files, so an export such as `git archive` would pass them vacuously.

Diagnostic wording and coverage explanations can improve. Terminal text is
for people; it is not a stable machine-readable schema. The chosen contract's
coverage is available with `--policy-version 1 --coverage`.

[`tests/policy-v1.json`](tests/policy-v1.json) records the blocking checks, the
advisory ones, **and where each one applies**: a check quietly widened from this
tree to every member is the new obligation the contract forbids. A check whose
applicability is *home-only* is one this repository holds itself to; it reports
`skip` everywhere else, so adding one is not an obligation on anybody. The
adoption fixtures in [`tests/cases.py`](tests/cases.py) exercise compliant and
noncompliant members, associates, discussion gates, and child projects with
both the default and explicit version 1. A new version must have its own
registry entry and fixtures while these continue to pass. Bug fixes need a
regression case demonstrating the implementation error; a new requirement must
not be introduced as a bug fix.

## Which requirement governs the `anoieu / policy` job

**Both forms are allowed and a repository picks one; what differs is what may
move under it.**

- **A pin.** The member names a checker commit. Nothing changes until the member
  moves it: move a pin only onto a commit where anoieu's CI was green, ask about
  that commit rather than about the tip, and fail closed when the answer cannot
  be established. A pin holds an implementation, so it also holds that
  implementation's idea of where the policy lives and every check it carried.
- **A contract.** The member names `policy-version: '1'` and follows current
  `main`. The **obligations** are fixed; the implementation is not, so a build
  can go red with nothing committed — a corrected false negative reports a
  violation already in the tree. A member who wants no change at all without a
  commit of their own should pin, and that is a legitimate choice.

## What a new contract would carry

**None of these is in contract 1**, because each adds an obligation to a tree
rather than correcting an implementation.

- **A link into another repository in this ecosystem resolves.** `check_links`
  skips every `http` target. A `<ref>` other than the branch being checked is a
  link to a version and must be skipped; and since the shared workflow runs
  current `main`, an unpinned cross-repository check would turn every member red
  on one rename here. Likelier advisory than blocking. Meanwhile
  `python3 -m policy_check.outbound` resolves this repository's own outbound
  links against local checkouts — a command, never a gate.
- **Ownership is identified by a link, not a name, in every tree.**
  `check_owner_unadvertised` is home-only; kanon has said it is not asking for
  the widening.
- **Every written document is named in the index, wherever it lives.** The index
  check enumerates `docs/` only. Anoieu holds itself to the wider rule in the
  home-only `check_every_document_indexed`.
- **A workflow calling the shared one names its contract.** This page asks CI
  consumers to spell `policy-version` explicitly, and nothing reads whether they
  do. Likelier advisory than blocking.

## The shared CI workflow

Consumers can use this entire `.github/workflows/anoieu.yml`:

```yaml
name: anoieu

on: [push, pull_request]

permissions:
  contents: read

jobs:
  policy:
    uses: ajreynol/anoieu/.github/workflows/policy.yml@main
    with:
      policy-version: '1'
```

Anoieu maintains [the called workflow](../.github/workflows/policy.yml). It
checks out the caller's tree and current anoieu `main` into separate directories,
then runs the selected contract. Consumers do not need `ANOIEU_REV`, an
`anoieu.lock`, or a custom clone-and-check script for this policy check.
The caller keeps its own workflow triggers and branch protection settings.
GitHub documents this mechanism in
[reusable workflows](https://docs.github.com/en/actions/concepts/workflows-and-actions/reusing-workflow-configurations).

**Two things about this workflow are not established.** No run of ours calls it,
so the evidence that it works is the runs in members' trees. And this repository
runs the same decision under the name `ci / policy` rather than keeping a check
named `anoieu / policy`: the contract is met and the convention is not. Both are
a person's to decide.

Following `main` deliberately accepts implementation updates; the logged commit
is the evidence for what actually ran. This arrangement concerns the policy
checker: analyzer corpora and reproduction dependencies retain their own pins.

## Migration across the ecosystem

Consumers migrate on their own schedule; kanon's
[adoption instructions](https://github.com/ajreynol/kanon/blob/main/docs/policy.md#2-run-the-check)
carry both forms. Read on 2026-12-06, eleven members call the shared workflow
with contract 1 and four pin a checker commit. The exception is eudaimonia at
`dc2c613`, older than contract 1, so it runs a checker no contract describes;
moving it to a contract-1 pin or the `@main` form is the remedy. The per-member
record is in [the history](../docs/history.md#the-policy-checkers-contract-1-record).
