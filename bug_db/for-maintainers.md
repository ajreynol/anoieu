# For a project anoieu watches

**This page is for whoever works in cvc5, ethos, logos or eudaimonia and has
been told to look at anoieu for bugs**, whether a person or an agent. It is
written to be followed from your own checkout without reading the rest of this
repository. anoieu is [github.com/ajreynol/anoieu](https://github.com/ajreynol/anoieu).
Use a checkout of it beside yours if one exists, and otherwise clone it. The
commands below run from its root and need Python 3 and nothing installed. anoieu checks your project's `main` and records what it finds. This
page says what we need from you and where to put it. You owe us nothing, and
*no* is a useful answer.

## 1. Find what is about you

**[`inbox.md`](inbox.md) lists every open finding under the project it is
about.** Read your section. It is generated from the database and CI holds the
two in step, so what is on `main` is the current list. Each entry gives:

- **Claim**: what we say is wrong, in one line.
- **Where**: the file and line in your tree, or for a fuzzer finding, the
  committed reproducer in ours, at the line it was recorded against. An ask can
  point somewhere else in the same file, and the ask wins.
- **Recorded**: what each checker printed when the finding was made.
- **Ask**: if present, the current question. A person writes it after
  replaying the finding, and it overrides the claim where the two differ:
  findings drift, and the ask says what is still true. If there is no ask, rule
  on the claim as stated.

**A finding owned by two projects, `ethos+logos`, is a disagreement between the
two checkers**, listed under both. Ethos is the fuzzer's *reference* only in the
sense that it defines, operationally, which files are Eunoia. It is not presumed
right. Either side's change or ruling can settle the disagreement, and saying
the other side should move is a legitimate answer.

What each code claims is on its page: [`anoieu_analyzer/checks.md`](../anoieu_analyzer/checks.md)
for `EO`, `DOC` and `TRI` codes, and [the fuzzer's codes](../anoieu_fuzz/fuzzing.md#the-codes)
for `FUZ` codes.

## 2. Reproduce it against your `main`

**Build from your `main`, not from a binary already on `PATH`.** Nothing records
what such a binary was built from, and one built before a fix reproduces the
original outcome, which reads as a fix that did not work. A checkout with other
work in progress can be exported instead of switched:

```bash
mkdir -p /tmp/ethos-main && git -C <ethos> archive main | tar -x -C /tmp/ethos-main
cmake -S /tmp/ethos-main -B /tmp/ethos-main/build -DCMAKE_BUILD_TYPE=Release
make -C /tmp/ethos-main/build -j ethos        # -> build/src/ethos

mkdir -p /tmp/logos-main && git -C <logos> archive main | tar -x -C /tmp/logos-main
(cd /tmp/logos-main && lake build logos)      # -> .lake/build/bin/logos
```

`<ethos>` and `<logos>` are your checkouts. The fuzzer also needs the other
checker, built the same way at its `main`. **Export each revision into a fresh
directory.** An export stamps its files with the commit's time, so unpacking a
newer commit over an existing build leaves its sources looking older than the
objects, and `make` silently rebuilds nothing. The CPC signature is logos's
committed `install/defs/Cpc.cached.eo`, taken from the same export. There is
nothing to regenerate.

- **Static findings** (`EO`, `DOC`, `TRI`) are claims about a file. Read the
  line as your `main` ships it. Line numbers were measured at the commit the
  entry names and may have moved.
- **Fuzzer findings** (`FUZ`) are claims about a program's behaviour. Each
  entry gives the command, run from a checkout of anoieu (Python 3, no
  installation). A `--mode proof` case runs both ethos and logos against CPC.
  Use logos's `install/defs/Cpc.cached.eo` as the signature, as the command
  shows. The fuzzer runs ethos with `--require-proof-of-false` on its own,
  because without it the two checkers' `correct` mean different things. To run
  one checker by hand, pass that flag yourself.

`replay` prints what each checker said and whether they still disagree. *Every
checker agreed, and none fell over* means the finding no longer reproduces.

## 3. Rule on it

**A ruling is one of seven verdicts**, defined under
[Closure](README.md#closure): `fixed and landed`, `accepted and fixed` (a fix
on a branch), `declined`, `intentional`, `withdrawn` (our error), `not audited`
(a file whose ground truth is elsewhere), and `re-coded`. Use the words as
defined there. A verdict outside the list cannot be recorded. Changing your
documentation to match your behaviour counts as a fix.

**On a disagreement between two checkers, you can rule that the other side
should move.** Propose no verdict, and say why your behaviour is right, citing
your manual if it covers the case. The row stays open, addressed to the other
project with your reasoning attached.

- **Our error is a good answer.** If the check misread your code, say how. That
  is how the check gets fixed, and several findings have been closed that way.
- **A fix gets a regression test in your tree**, and the commit or pull request
  body names the finding: `Found by anoieu: <id>`, where `<id>` is the
  16-character id from the inbox. That line is how we find your commit and
  close the finding against it without asking you again.
- **Behaviour you will keep needs a reason that could be quoted.** "cvc5 never
  emits this" or "the manual says otherwise, and the manual is right" are both
  complete answers.

## 4. Write your answer down

**Put your answer in `anoieu-response.local.md` at the root of your checkout.**
ethos, logos and eudaimonia ignore `*.local.md`, so the file stays out of your
history. cvc5 does not ignore it: there, write the file outside the tree, or
leave it uncommitted. Tell the person who sent you where it is. **Do not edit anything
in anoieu.** Its database is changed only by its maintainer, who records your
verdicts with their reasoning. Nothing is sent anywhere automatically, in either
direction.

The shape that has worked:

```markdown
# <project> response to anoieu findings

- Reviewed: <date>
- Revision reviewed: <sha> (main)
- In scope: <ids>; out of scope: <ids, and whose they are>

| ID | Code | Proposed verdict | Commit or PR |
| --- | --- | --- | --- |
| 48d0d19946863a67 | FUZ0005 | declined | — |

## 48d0d19946863a67

What you re-read or replayed, at which commit, what it printed, and why the
verdict follows. If you changed something, name the commit and the test.
```

Include a finding only if you have something to say about it. A finding whose
ask says nothing is asked of you can be left out, and so can one you did not get
to. An empty response is worth nothing, but a partial one is worth as much as
its rows.

**A response file from an earlier round, whatever it is called, has already been
recorded.** Do not carry its rows forward: start a new file. Anything still
open from that round is in the inbox, with whatever has changed since then.

## What happens next

The maintainer records each verdict onto the entry in [`bugs.json`](bugs.json),
replaying fuzzer findings against the commit you name. A fix on a branch stays
on record as owed a landing until it reaches your `main`. The episode goes into
[`docs/experience.md`](../docs/experience.md), which is the record of every
interaction with the projects anoieu watches, credit included. What we may say
about your code at all is the [reporting policy](reporting-policy.md).
