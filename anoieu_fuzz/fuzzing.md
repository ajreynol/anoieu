# Fuzzing the checkers

**The anoieu fuzzer** writes Eunoia nobody would write, hands it to a proof
checker, and watches for the answer a checker should never give. It is the
other half of this repository's question: anoieu reads a signature and asks
whether it says something coherent; the fuzzer asks whether the programs that
*read* signatures behave when one is not.

```bash
scripts/anoieu_fuzzer                          # ethos against logos, 200 cases
scripts/anoieu_fuzzer ethos logos 2000         # two checkers, and how hard to try
scripts/anoieu_fuzzer --dry-run                # which binaries, which signature, run nothing
```

Two names and a number is the whole of the everyday interface: the checkers to
compare, and how many cases to write. `anoieu_fuzzer --help` explains what N
buys, with the measured cost per case. The first name is the reference, which is
what gives a disagreement its direction. Underneath it is one command, and
everything it does not carry is still reachable:

```bash
python3 -m anoieu_fuzz run --mode proof        # ethos against a second checker, on a fixed signature
python3 -m anoieu_fuzz run --mode signature    # arbitrary signatures, at ethos alone
```

> **This is a baseline, deliberately.** Grammar-directed generation, mutation of
> a seed corpus, five verdict-level oracles, and no instrumentation anywhere. It
> is not coverage-guided, it does not build derivations that ought to be
> accepted, and it has no soundness oracle. Those belong to a research-quality
> successor, which is one of the
> future projects nobody has started, and does not exist.
>
> The floor is worth having on its own terms. In its first few thousand cases it
> found a crash in ethos, three proofs ethos and logos answer differently, and an
> ethos error path that carries no location — three of which ethos accepted and
> fixed on a branch, read 2026-09-17 — and a floor is what makes
> "research-quality" a measurable claim about a successor rather than an
> adjective.

## What it is, and what it is not

It is **semantics-free by construction.** It does not know what a proof means,
whether a rule is sound, or what CPC is for. Everything it reports is a fact
about two *runs*:

| kind | what happened | what it means |
| --- | --- | --- |
| **disagreement, the serious direction** | a checker **accepted** what the reference **refused** | the one to look at first. The checker took something outside the reference's definition of the language — and for a *verified* checker that means its theorem is about a term its parser invented rather than about the proof somebody wrote. Reported as an **error** |
| **disagreement, the other direction** | a checker **refused** what the reference **accepted** | a completeness gap. It costs its users a proof they cannot check and guarantees nothing false, so it is reported as a **warning** — often a documentation defect, where a checker has a deliberately narrower input format and has not said so |
| **crash** | a checker went down with nothing to say — a signal and an empty stream, an assertion, an uncaught exception | a bug in the checker |
| **unexplained** | a checker printed something and then failed anyway, outside the diagnostic convention it uses everywhere else | a bug in what the checker *says*: every tool downstream that reads its output misses this one |
| **timeout** | a checker never answered | suspect rather than certain — the generator can write a genuinely expensive file, and the finding says so |

None of the four needs a semantics, which is the point: the oracle is
comparison, and comparison is free.

It is **not** a soundness checker. It will not tell you a rule is invalid, and a
proof it generates proves nothing. It is not coverage-guided; there is no
instrumentation, no corpus feedback loop and no attempt at one. And a run that
finds nothing means the cases it wrote did not provoke anything —

> **A quiet run is not a clean bill of health.** The same caution
> the [README](../README.md#findings-and-reports) states for the analyzer holds here and holds
> harder: a fuzzer's silence is a fact about the inputs it happened to write.
> We publish reproducers and never assurances.

## The two modes

### `--mode proof` — a fixed signature, two checkers

Cases are proofs written against a signature the checkers already agree on
(CPC, by default). The file declares its own constants and then `assume`s and
`step`s. Both checkers read the same file; a disagreement is a finding.

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz run --mode proof -n 2000 \
    --signature <cvc5>/proofs/eo/cpc/Cpc.eo \
    --seed-corpus <logos>/test/regress/sexp
```

Half of the generated cases are written around one construct the two checkers
may read differently, inside a refutation they both check — `--features` is how
often, and [**Where cases come from**](#where-cases-come-from) is what that
means and why a run without it reports almost nothing but crashes. A third of
*those* also carry one term of the Eunoia surface — a list, a pair, an `eo::`
computation — through a step that asks only whether it is a term; `--probes` is
how often, and the same section has the table of what each answer means.

The vocabulary — which operators exist, what sorts they take, which rules take
how many premises — is read out of the signature by anoieu's own loader
(`anoieu_fuzz/vocab.py`). That is the only place the fuzzer touches the analyzer,
and it touches the front end rather than the checks. Types are used as
*shapes*, to pick an argument that is at least plausible; anything a shape does
not settle becomes a wildcard that matches everything. `--wild` says how often
to ignore even that.

> **Ethos is the reference, and which checker that is decides a disagreement's
> severity.** `"reference": "ethos"` in the configuration, `--reference` on the
> command line. Ethos holds the role because it is the implementation that
> defines, operationally, which files are Eunoia — not because it is more likely
> to be right, and `FUZ0001`'s page says what to do when it is the one at fault.
> A disagreement the reference did not take part in is reported as the serious
> direction, because assuming the mild reading of something nobody attributed is
> the wrong way to be wrong.

> **Ethos is run with `--require-proof-of-false`, and this is not optional.**
> Ethos by default does not care *what* a proof proves: it prints `correct` for
> any file whose steps check. Logos's `correct` means the assumptions are
> unsatisfiable — a refutation, or nothing. Compared as they stand the two
> disagree about almost every file and the fuzzer reports one fact forever. The
> flag is what makes the two words mean the same thing, so it is in the default
> configuration rather than behind an option.

### `--mode signature` — arbitrary Eunoia, one checker

Cases are signatures: `declare-const` with attributes that cannot hold,
`declare-rule`, `program`, `declare-datatype`, literal categories declared
twice. There is no second checker, so the oracle is the other three kinds —
crash, unexplained, timeout.

```bash
ETHOS=<ethos>/build/src/ethos \
  python3 -m anoieu_fuzz run --mode signature -n 5000 \
    --seed-corpus <ethos>/tests --jobs 6
```

`--extend` opens each generated case with `(include <signature>)` and writes
against that signature's vocabulary — CPC's 190 declarations and 241 programs —
instead of the eight-line builtin prelude. What follows is nonsense written in a
language the checker knows well, which is what gives the type checker something
to do; without it, a generated signature mostly exercises the front end.

`--metamorphic` adds the one differential question a *single* checker can be
asked: the same file, laid out differently — whitespace and comments, nothing
else — must get the same answer. The rewrite is deliberately timid, and
[`anoieu_fuzz/gen.py`](gen.py) says exactly what it will not touch.

### `--mode smt2` — an SMT-LIB script, two solvers

The checkers are SMT-LIB solvers and the case is a script a person wrote.
[`smt2-solvers.json`](smt2-solvers.json) names cvc5, the reference, and telos;
each is pointed at a build with `$CVC5` or `$TELOS`. A solver that answers
`sat`, `unsat` or `unknown` has read the script, and one that prints
`(error "...")` has refused it. So a solver that answers a script the reference
refuses is `FUZ0001`, as for proofs, and the reverse is `FUZ0005`. Two solvers
that both read it and answer `sat` and `unsat` is `FUZ0006`, the one
disagreement the coarse verdict cannot see. `unknown` contradicts neither.

```bash
CVC5=<cvc5>/build/bin/cvc5 TELOS=<telos>/.lake/build/bin/telos \
  python3 -m anoieu_fuzz replay --mode smt2 --config anoieu_fuzz/smt2-solvers.json case.smt2
```

`replay`, `shrink`, `verify` and `promote` work in this mode. `run` does not:
the generator and the mutator write Eunoia, and an SMT-LIB generator is not
written. A promoted smt2 case is skipped by a `verify` whose configuration names
no solver, which is what CI's does.

## Where cases come from

Two sources, and the run mixes them.

**Generated**, from the grammar in the manual's [full syntax
section](https://github.com/cvc5/ethos/blob/main/user_manual.md#full-syntax),
using the vocabulary above. This reaches the parser and the first layer past it.

**Assembled**, around one construct at a time. A file written from the grammar
is refused by ethos and by logos about ninety-nine times in a hundred, and two
checkers that both refuse a file agree about it: a run of nothing but grammar
cases reports crashes and nothing else. A disagreement lives at the *boundary* —
a file one checker takes and the other does not — and nothing arrives at the
boundary by accident, so `--features` writes the boundary on purpose. The frame
is a refutation both checkers check without complaint,

```text
(assume @a F) (assume @b (not F))
(step @c false :rule contra :premises (@a @b))
```

and `F`, with the declarations under it, is drawn from `FEATURES` in
[`gen.py`](gen.py): every construct a proof file may contain, *including the
ones only one of the two parses*. What the checkers then say about the file is
what they say about the construct, because the frame around it is one they have
already agreed about. `--features 0` turns it off; the default is half the
generated cases.

> **The two command tables are not the same table**, which is most of why this
> pays. Ethos takes `declare-parameterized-const`, `declare-consts`,
> `declare-rule`, `program`, `declare-datatype`, `set-option`, `echo`, `reset`
> and `exit` in a proof file and logos takes none of them; logos takes
> `declare-fun`, which ethos admits only in a reference file; neither takes
> `define-fun`, `define-const` or `define-sort` there. Below the commands the
> same holds of terms — parametric datatypes, binders, `eo::` builtins, the `_`
> application marker. `FEATURES` writes them all down and takes no position on
> which divergences are defects; the oracle reports what the two checkers did,
> and a person rules.

The entries that *agree* are the ones that make the rest reachable. A case both
checkers accept is the only case a single edit can push across the boundary, so
`Session.learn` keeps accepted cases as material for the mutator and their
commands for the splicer — alongside the ones it keeps for reaching a new
diagnostic.

**Probed**, with one term of the Eunoia surface carried in on its own. The
frame above is made of *formulas*, and most of Eunoia is not a formula: a list,
a pair, a type, an `eo::` computation. `refl` is what reaches them anyway — it
takes a term of any type and concludes that it equals itself, so ethos accepts
a step of it for anything that is a term at all. One such step, unused, inside
a frame the two checkers already agree on, is therefore the smallest question
there is:

```text
(step @r :rule refl :args (<term>))
```

`PROBES` in [`gen.py`](gen.py) is the table of terms, and `--probes` is how
often a feature case carries one (default 0.35; `--probes 0` turns it off).
Three answers come back rather than two, and which one a term draws is the
fact worth having:

| the term | ethos | logos |
| --- | --- | --- |
| `(@list t)`, `@list.nil`, `(@pair t u)`, `(@tlist.nil T)`, `@List`, `Bool` | `correct` | `incomplete` |
| `(eo::List::cons t eo::List::nil)`, `(eo::add 1 1)`, `(eo::list_len …)`, `($compare_geq 1 2)` | `correct` | `rejected` |
| `(and t)`, `(or)`, `(and t true)` | `correct` | `correct` |
| `seq.empty`, `set.empty` bare | `correct` | `rejected` |
| `(as seq.empty (Seq Int))` | `correct` | `correct` |

The first row is the one to understand, because it is **not** a finding and is
the reason the table is here. Logos is a *verified* checker whose correctness
theorem is stated about SMT-LIB terms; ethos is an interpreter for Eunoia,
which is the larger language. A list has no SMT-LIB reading, so logos answers
`incomplete` — it refused nobody and guaranteed nothing false — and the oracle
counts that as an acceptance. `refl` with `@list` is allowed in ethos and not
in logos, and the two checkers agree about the file all the same.

The second row is the same terms under their other spelling: `@list` is CPC's
abbreviation for `eo::List::cons`, introduced, in CPC's own words, "as it
avoids the usage of `eo::` in proofs". Logos's parser has no `eo::` namespace,
so the abbreviation parses and the thing it abbreviates does not.
`checkers._portable` collapses an `eo::` name to `eo::_`, which is what keeps
one absent namespace in one bucket instead of one per member.

The third row is the n-ary shapes those list operators are *about* — the
singleton, the empty application, the nil argument — written in SMT-LIB, where
both checkers have to decide the same thing and do.

The last two rows are one term under two spellings. `seq.empty` is declared
`(declare-parameterized-const seq.empty ((T Type :implicit)) (Seq T))`: its one
parameter is implicit and it takes no arguments, so nothing in a bare use fixes
`T`. Ethos leaves it open and checks the file; logos's surface syntax for such
a constant is the SMT-LIB ascription, which supplies the parameter as an index,
and it has no reading of the bare name. Both spellings are in the table,
because "these two spellings are not answered the same way" is the finding and
neither one alone says it.

**Mutated**, from a seed corpus of real files: drop a command, duplicate one,
swap two, splice a command out of another file, rename a symbol to another
symbol from the pool, truncate a term, insert a parenthesis, replace an atom
with a literal. This is what reaches everything *past* the parser, because it
starts from a file that already checks.

**Learned.** A case that made a checker say something it had never said before
is kept and mutated further. A checker's diagnostic is the cheapest available
proxy for which path it took — `checkers._portable` has already stripped the
paths and numbers that vary between two visits to the same one — so a new
message means somewhere new, and the run explores outward from there rather
than starting over each time. It is a proxy and not a measurement: two paths can
share a message, and a checker that says little teaches little. It costs a set
of strings, and it is the difference between a random walk and a hill climb —
the same 1500 cases, same seed, found nothing with `--no-learn` and a bucket
without it.

`--seed-corpus` takes a file or a directory, repeatably. **Every seed is checked
as it stands first**, before anything is generated or damaged — it is the
cheapest finding there is, and the first real disagreement this fuzzer reported
came from exactly there: a regression test of the checker it was about.

A seed's relative `include` and `reference` paths are rewritten to absolute
ones as it is read, because a case is run from a temporary file and would
otherwise be asking about a file that is not where it was. A proof that arrives
wrapped in one outer form — which is how `cvc5 --dump-proofs` writes one — is
unwrapped for the mutator, so it has commands to work with rather than a single
blob, and kept wrapped for the pass that checks it as it stands. Whether a
checker reads that form is itself a question, and not one the two answer the
same way.

### Where real proofs come from

The best findings have all come from damaging something real, and the only real
proofs to hand were the thirteen in logos's regression suite.
[`scripts/harvest_cpc_proofs`](../scripts/harvest_cpc_proofs) writes as many as
you have benchmarks:

```bash
scripts/harvest_cpc_proofs ~/cvc5/test/regress/cli/regress0 --limit 300 --out seeds/
python3 -m anoieu_fuzz run --mode proof --seed-corpus seeds/ -n 2500
```

Three hundred benchmarks yield about a hundred proofs — most of a regression
suite is not unsat, and a proof only exists for the ones that are. They are kept
exactly as cvc5 writes them, minus the leading `unsat`.

## What comes out

Every finding is **shrunk** and then **bucketed**.

Shrinking is delta debugging over the command list, then three moves inside
each surviving command: drop a parenthesised span, replace one with the first
thing inside it, drop an atom. "Still the same finding" means the same bucket
rather than the same message, because dropping a command moves every line
number after it. In practice this is the difference between a reproducer
somebody reads and one somebody has to reduce by hand first:

```text
; 6 command(s) -> 1, 32 run(s): ethos crash: terminate called after throwing an
; instance of 'std::length_error'
(declare-const > (->))
```

Bucketing is what stops a thousand cases hitting one defect from becoming a
thousand directories. Two findings are the same finding when their kind, the
checkers involved and their *portable* detail agree — the diagnostic with paths,
line numbers and quoted symbols stripped out, since those vary between two
instances of one bug and the sentence around them does not.

```text
fuzz-findings/
  findings.jsonl                       one line per finding, appended
  crash-ethos-terminate-called-.../
    case.eo                            the shrunk reproducer, with its seed in a comment
    as-generated.eo                    the case before shrinking, when the two differ
    finding.json                       what each checker said, and how long it took
```

**An assembled case is not cut into.** Its commands are already the smallest
way to write the constructs it was built from, so the pass inside a command has
nothing to win and one thing to lose: it took
`(declare-datatypes ((Dpar 1)) (…))` down to `(declare-datatypes ((Dpar 1)) ())`,
which holds the bucket — logos refuses the *arity* before it reads the
constructors — while no longer showing a parametric datatype at all. That is how
a finding was withdrawn from this corpus once already, so where the shrinker did
change a case, `as-generated.cpc` is kept beside `case.cpc` and nobody has to
take the shrinker's word for it.

The directory is **append-only**, and across processes rather than only within
one: a bucket that already has a case on disk keeps the one it has, so
re-running over a wider seed range never overwrites a small reproducer somebody
already read, and a second run in a different mode never drops a `.cpc` beside
an `.eo` that the record no longer describes. `run` exits 1 when a bucket is
new, so a nightly job is one line.

## The other commands

```bash
python3 -m anoieu_fuzz checkers                  # what is configured, and what is on this machine
python3 -m anoieu_fuzz one --seed 7              # print one case; run nothing
python3 -m anoieu_fuzz replay case.cpc           # what each checker says about a file
python3 -m anoieu_fuzz shrink case.cpc           # cut a case down to what still provokes it
python3 -m anoieu_fuzz promote fuzz-findings/X   # keep one: move it into tests/fuzz/
python3 -m anoieu_fuzz report                    # record through koine, then display diagnostics
python3 -m anoieu_fuzz verify                    # do they still do what the record says
python3 -m anoieu_fuzz explain FUZ0002           # what a code means
python3 -m anoieu_fuzz list-codes                # every one of them
```

`replay` is how a reproducer is confirmed on another machine, and `shrink` is
the same reduction applied to a file somebody else wrote. The last five are the
reporting half, and are what the next section is about.

`run` also takes `--format json|github|sarif`, which prints what it found as
diagnostics in the shapes `anoieu check` prints — the renderers are the same
ones, so a fuzzer finding lands in a GitHub annotation or a SARIF report looking
like what it is: a finding from this project, told apart by its code and by
nothing else it has to remember to do.

## Adding a checker

A checker in this ecosystem has a very small interface: hand it one file, read
one word. So a third one is a few lines of JSON rather than a plugin.

```json
{
  "checkers": {
    "ethos": {
      "env": "ETHOS",
      "modes": {
        "proof": ["ethos", "--include={signature}", "--require-proof-of-false", "{file}"],
        "signature": ["ethos", "{file}"]
      }
    },
    "logos": {"env": "LOGOS", "modes": {"proof": ["logos", "{file}"]}},
    "mine":  {"env": "MINE",  "modes": {"proof": ["/path/to/mine", "--check", "{file}"]}}
  },
  "signature": "/path/to/Cpc.eo",
  "reference": "ethos"
}
```

`{file}` is the case and `{signature}` the fixed signature; an argument naming
`{signature}` is dropped when no signature was given, because a case generated
without one carries its own declarations. `env` names an environment variable
that overrides the binary, which is the convention the rest of this repository
already uses (`ETHOS=`). A mode a checker has no entry for is a mode it sits
out, so a checker that only reads proofs simply says so.

**A file that names `checkers` replaces the default set rather than adding to
it.** Merging reads well until the day a run quietly also asks the two default
binaries about every case and reports a disagreement between one of them and
the checker somebody was testing on its own. `anoieu-fuzz checkers` prints the
defaults, so re-stating one is a copy.

What a checker has to do to be usable: print its verdict as the last line of
stdout (`correct`, `incomplete`, `incorrect`), and explain any refusal on a line
beginning `Error`. Anything else is read as a crash — which is the intended
reading, since a checker that fails without saying so is exactly what this is
looking for.

## From a candidate to a finding

A run writes what it found to `fuzz-findings/`, which is **not checked in**.
Nothing there is a finding in this project's sense yet: it has not been read, it
may be an artefact of this harness, and the binary it was found against may be
somebody's working tree. The first thing a run here ever reported was an
artefact — a mutated `include` pointing at a file that had never existed.

**Promotion is the step that makes it one**, and it is a command a person types:

```bash
python3 -m anoieu_fuzz replay  fuzz-findings/<bucket>/case.eo    # read it, confirm it
python3 -m anoieu_fuzz promote fuzz-findings/<bucket> --owner ethos --note "..."
python3 -m anoieu_analyzer.reporting.record                                          # record it
```

`promote` copies the reproducer into `tests/fuzz/` and records it through koine
in `bug_db/bugs.json`. Commit that evidence beside `tests/witnesses/`,
which is the same idea for the checks. From
there it is a finding like any other: a code, an owner, a fingerprint, an entry
in [`bug_db/bugs.json`](../bug_db/bugs.json), and it gains a verdict only when
somebody rules on it.

### Recording through koine

**Koine is required.** `promote` records the findings it keeps through koine's
`bug_db_manager/koine_append_db`. `report` records the promoted corpus through the same
tool before displaying it. There is no backend choice or database format flag:

```bash
python3 -m anoieu_fuzz report --preview   # koine's own --dry-run
python3 -m anoieu_fuzz report             # append through koine and display
python3 -m anoieu_fuzz report --format json  # same append, JSON diagnostics
```

The input defaults to `tests/fuzz/`, after review and promotion. Anoieu writes
`scratch/new-fuzz-bugs.json` with the ledger's finding ids, reproducer paths,
recorded checker outcomes, and both checker names on disagreements. Koine alone
appends that dump to [`bug_db/bugs.json`](../bug_db/bugs.json). Re-appending adds no
duplicates. `--format` controls diagnostic display only; koine's messages go to
stderr so JSON and SARIF remain readable on stdout.

Both commands exit 0 only after koine succeeds, including for an empty corpus.
If an append fails, promotion fails and retains the copied evidence and dump;
fix the dependency or database problem and retry with `report` using the same
`--corpus`. There is no local database fallback. `anoieu_analyzer/reporting/koine.py` locates the
required tool through `$KOINE`, `../koine`, or a clone at `anoieu_analyzer/reporting/config/koine.lock`;
those are installation locations, not alternative backends. Run these reporting
commands from an anoieu checkout, where the corpus, pin and database live.

**Recording does not replay a reproducer.** `first_seen` and `last_seen` in this
database record ingestion dates, not fresh confirmation against a checker build.
Use `replay` or `verify` for that. Reporting includes promoted findings already
ruled on: their decisions remain in the open/closed ledger. Raw candidates in
`fuzz-findings/` still need review and promotion, and a database append neither
files a report upstream nor closes a finding. The generated
[`static-analysis.md`](../bug_db/static-analysis.md) table shows only the static
subset of this shared database. The ledger generator also calls koine before
writing its tables; its `--check` mode uses koine's dry run.

### The codes

`EO`, `DOC` and `TRI` are what anoieu *read*. **`FUZ` is what the fuzzer
provoked**, which is the marker that says where a row came from.

| code | severity | what it says |
| --- | --- | --- |
| `FUZ0001` | error | a checker accepted what the reference refused |
| `FUZ0002` | error | a checker died with nothing to say |
| `FUZ0003` | warning | a checker failed outside its own diagnostic convention |
| `FUZ0004` | warning | a checker did not answer |
| `FUZ0005` | warning | a checker refused what the reference accepted |
| `FUZ0006` | error | two solvers gave opposite answers (`--mode smt2`) |

`python3 -m anoieu_fuzz explain FUZ0002` is the page behind one, written beside
the code in [`../anoieu_fuzz/codes.py`](codes.py) so the two
cannot drift. `list-codes` is the inventory.

**One thing to know before judging any of these fixed: how a checker exits is
not the finding.** Ethos reports every ordinary error by aborting, so a
`SIGABRT`, an exit of -6, or a `Fatal failure within …` banner is what a correct
refusal looks like too. What makes a row is the *absence of an explanation* --
for `FUZ0002` nothing but a runtime's own words, for `FUZ0003` something said
outside the `Error: <file>:<line>.<col>:` shape everything else uses. A fix
lands when the message arrives in that shape, whether or not the process still
aborts. `anoieu_fuzz/checkers.py:classify` is where the line is drawn, and it is
drawn on what the checker said rather than on how it exited. ethos judged three
rows against this sentence and said it was the one that decided what *fixed*
meant; it was only in `codes.py`, two hops from the report.

### Where a finding is evidenced, and why it is different

A check's finding is re-derived by running the check: the evidence is the code
in this repository, and CI re-derives every one on every push. A fuzzer's
cannot be, because re-deriving it means running somebody else's binary, which
the job that generates the report does not have.

So the evidence is the committed reproducer plus the verdicts recorded beside
it — the same arrangement, for the same reason, as
[`../tests/oracle.json`](../tests/oracle.json): written by a real run, never by
hand, and checkable by anyone who has the binary.

```bash
python3 -m anoieu_fuzz report                    # every promoted finding, as diagnostics
python3 -m anoieu_fuzz report --format sarif     # ... and in the shapes anoieu prints
python3 -m anoieu_fuzz verify                    # re-run every one against the checkers here
```

`verify` is the re-measuring step. It replays each committed reproducer and
compares what each checker says now against what was recorded when it was
promoted; a checker that is not on the machine is skipped and said to be
skipped, and a run that compared nothing says so rather than passing quietly.
An unexpected verdict change fails CI — for the same reason the desugaring
battery does. A finding that
stops reproducing is either fixed upstream or a checker having changed under
us, and both are things somebody should look at rather than let a row go stale.

After a fix has been reviewed, CI uses a separate expectation file:

```bash
python3 -m anoieu_fuzz verify --baseline tests/fuzz-baseline.json
```

The JSON `outcomes` object maps reproducer buckets to checker names and expected
verdicts (`accept`, `reject` or `abnormal`). Only listed verdicts are overridden;
the rest still use the promoted record. The original `finding.json` files and
bug database retain the evidence of the bugs. A crash returning after a reviewed
fix still fails this check. Without `--baseline`, `verify` continues to compare
against the original findings.

The baseline's `commits` object records which dependency revisions were used to
measure its overrides; the suite compares these with `deps.lock`. When moving a
pin, replay and review the affected cases before updating that provenance and
their expected verdicts. The baseline does not select or build a checker.

The obligations that follow — confirm against a pinned build before filing, and
never let the tool assign an owner to a disagreement — are in
[Closure](../bug_db/README.md#closure).

## What the first runs turned up

Five findings are promoted, and they are in the database rather than here:
[`bug_db/bugs.json`](../bug_db/bugs.json) has the entries, and
[`experience.md`](../docs/experience.md) has what came of them. In short, from the first
few thousand cases:

| kind | reproducer | what happens |
| --- | --- | --- |
| `FUZ0002` | `(declare-const f (->))` | ethos dies with an uncaught `std::length_error` — "cannot create `std::vector` larger than `max_size()`". A nullary arrow type |
| `FUZ0003` | `(declare-consts <numeral> Int)` then `… Bool` | aborts with an internal message carrying no `Error:`, no file and no line. Two more paths do the same: `assume-push` at the top level of a signature, and an `include` of a file that is not there |
| `FUZ0001` | `logos/test/regress/sexp/test-define.cpc`, **unmutated** | it uses `declare-fun`, an SMT-LIB command ethos accepts only in a reference file. Ethos refuses the file; logos checks it and says `correct` |
| `FUZ0005` | an `(assume …)` after the first `step` | ethos allows it; logos refuses to parse the file. The mild direction: logos refuses, so nothing unsound follows from it |

A sixth was promoted and **withdrawn**: `(( extract 1 0) a)`, the indexed
operator without its `_`, filed as logos reading it as the indexed operator where
ethos type checks and refuses. Neither half of that was what happened. The case
came from a seed run as it stands, the reference had refused on a line the
shrinker then went on to edit, and the `_` was gone because `shrink` cut it — the
bucket held throughout, since it says nothing about *where* a refusal happened.
The shrinker no longer touches a seed run as it stands, and the write-up is in
[`experience.md`](../docs/experience.md). The
`declare-fun` row above came the same way and survived only because the shrinker
happened to find nothing to cut — which is the point: running a seed as it stands
is the cheapest thing this fuzzer does, and it is the one place where shrinking
destroys what was found.

Not promoted, and worth saying so: a `(step #b1 …)` taking a binary literal
where a symbol belongs, a `(step … (=) :rule evaluate …)` whose stated
conclusion ethos refuses, and an `(include)` with no argument — each ethos
refuses and logos accepts, and all three are the same fact about logos ignoring
`include` or reading a term more loosely. One reproducer per *cause* is what the
ledger is for; one per bucket would be filing the same thing three times.

> **None of it is confirmed against the commits `anoieu_analyzer/reporting/config/deps.lock` records.** It
> was produced against the binaries on the machine the fuzzer was written on —
> ethos 0.2.3 from a local build, logos from a local `lake build`. Re-run each
> reproducer against a pinned build before it is carried anywhere; that is what
> [Closure](../bug_db/README.md#closure)
> requires, and a fuzzer's output has no special standing.

## Against the CPC checkers: pathos, pathos-eo and kairos

On 2026-12-04 the fuzzer ran with five checkers at once. It found nothing
against the three newer ones. This section is where that result is recorded,
because a run that found nothing is not an episode for
[`experience.md`](../docs/experience.md). It also says how to run it again.

```bash
CPC=<logos>/install/defs/Cpc.cached.eo \
python3 -m anoieu_fuzz run --config anoieu_fuzz/cpc-checkers.json --mode proof \
    --seed-corpus <logos>/test/regress/sexp --seed-corpus <harvested cvc5 proofs>
```

[`cpc-checkers.json`](cpc-checkers.json) names the five, with ethos as the
reference. pathos-eo takes ethos's arguments, because it is a drop-in for
ethos. pathos and kairos read only proofs, so they sit out `--mode signature`.
`anoieu-fuzz checkers --config anoieu_fuzz/cpc-checkers.json` shows which
binaries it would run. Each one can be pointed at a build with `$PATHOS`,
`$PATHOS_EO` or `$KAIROS`. Use logos's flattened signature, not cvc5's.
pathos and kairos are generated from logos's CPC, so all five then read the
same calculus.

| checker | revision |
| --- | --- |
| ethos | `6a4c7d13`, built from `main` |
| logos | `0243b00e`, on logos's published CI build |
| pathos, pathos-eo | `0303972`, built from `main` |
| kairos | `62d658d`, an installed build that lake reported current |

About 31,000 cases ran in total. 18,000 were in proof mode against all five
checkers, over three runs, and one of those runs also checked reformatted
copies. 11,000 were in signature mode, ethos against pathos-eo, both on their
own and extending CPC. The seeds were logos's regression proofs and proofs
harvested from cvc5, with the outer parentheses cvc5 prints removed.

The oracle compares every checker with the reference, and only at the coarse
verdict. The three newer checkers also make claims about each other, so a
second pass logged every case where any of these relations failed, at the
finer verdict:

| relation | why it should hold | held? |
| --- | --- | --- |
| kairos says `correct` only where logos does | kairos is proved to refine logos | yes. The only exceptions were cases where logos timed out |
| pathos never says `correct` where logos says `incorrect`, or where ethos refuses | pathos aims at logos's verdicts, and ethos defines which files are Eunoia | yes |
| pathos-eo gives ethos's verdict | it is meant as a drop-in for ethos | yes, wherever ethos answered within 10 seconds |
| none of the three crashes | | yes |

That pass was a wrapper around `Session.ask` and is not in this repository.
To repeat it, read the `every checker took` lines at the end of a run. They
list each finer split among cases every checker took, as in
`ethos=correct kairos=incomplete logos=incomplete pathos=incomplete pathos-eo=correct`.
That split was the commonest one and is expected: logos and its descendants
answer `incomplete` outside the fragment their theorem covers.

Two things are not findings. pathos accepts some files that logos refuses
while parsing: `program`, a `declare-rule` the proof never uses, `echo`, and
indexed operators. pathos documents most of these as differences from logos.
The runs also turned up a second ethos segfault, which is promoted under
[`../tests/fuzz/`](../tests/fuzz) and recorded in
[`bugs.json`](../bug_db/bugs.json). pathos-eo handles every variant of it
without crashing.

### A second round, aimed at the parsers

On 2026-12-07 the five ran again. The revisions were ethos `7f54a565`, which is
#315 and keeps `eo::` symbols, `program`, `declare-rule` and
`declare-parameterized-const` out of proofs; logos `c2db72a1`; pathos and
pathos-eo `b0c4527`; and kairos `ddcebdb`. The run had 8,000 proof cases,
one run of them also checking reformatted copies, and 5,000 signature
cases, ethos against pathos-eo. About 140 probes were written by hand, for
literals, string escapes, symbols, `as`, `_` and step attributes. The signature
cases found no differences, no reformatted copy changed a verdict, and no checker
crashed. All five read seventeen awkward escapes, checked through `str.len`, the
same way.

Four reproducers are promoted. The cases were written by hand and judged by the
fuzzer's oracle:

| owner | reproducer | what happens |
| --- | --- | --- |
| pathos | a raw tab in a string literal | pathos checks it. ethos and logos refuse it, logos since #555, the revision pathos pins. The same holds for a line feed and for `é` |
| logos | `(assume 7 true)` | logos takes a literal as an assume or step id. Every other name position in logos now refuses one |
| logos | `(declare-const c and)` | logos takes a term that is not a sort as a type. It gets stuck once the constant is used |
| logos | `:premises` before `:rule` | logos reads a step's attributes in any order, and accepts repeated ones |

Not promoted, because each side documents its own reading:

- logos reads `(_ extract 1 0)` in a proof as an indexed operator. Ethos's manual
  reads `_` in a proof as higher-order application. So ethos refuses logos's own
  `test-indexed-op.cpc` and `test-ho-apply.cpc`. cvc5 prints `(extract 1 0 x)`.
- `as` on a symbol that is not ambiguous, such as `(as x Int)`. Ethos #278
  accepts it and logos refuses it. pathos follows ethos without listing this
  among its differences from logos.

pathos-eo, and pathos for `eo::` symbols and for `a:b`, accept what ethos #315
now refuses. pathos pins an ethos from before #315, so that is lag rather than a
finding.

### A third round, with cvc5 and telos

On 2026-12-09 the parsers ran again, with the two SMT-LIB readers added. The
revisions were cvc5 `de4340a`, telos `fbb2fea` (a local build whose uncommitted
edits touch two solver files and no reader), ethos `4ee814e0` (0.3.0), logos
`fcfd6d86`, pathos and pathos-eo `a45755d`, and kairos `0d1e701`, which pins
logos `1400f582`. About 130 SMT-LIB probes and 100 CPC probes were written by
hand, and 794 of cvc5's own regressions were run: the 94 that expect an error,
and 700 sat or unsat ones from `regress0`. Every proof cvc5 or telos wrote was
checked by ethos, pathos-eo, kairos and pathos, alone and, where the checker
reads one, against its script as a reference. cvc5 and telos never answered
`sat` and `unsat` on one of the 700, and nothing crashed.

Four reproducers are promoted, judged by the fuzzer's oracle:

| owner | reproducer | what happens |
| --- | --- | --- |
| telos | `(let ((a 1) (a x)) …)` | telos reads a let that binds one name twice, when a binding is a numeral, as the first binding, and answers `sat` where cvc5 answers `unsat`. Its elaborator refuses a repeated binding; a pass before it substitutes numerals and hides the repeat. The first `FUZ0006`, and the reason `--mode smt2` exists |
| ethos+logos | `dt-collapse-tester` on `(is nil (as nil (L Int)))` | cvc5 writes the tester's constructor without `as`. ethos and pathos-eo refuse the step, because ethos reads `(as nil T)` as an opaque `(_ nil T)`; logos, kairos and pathos accept it |
| logos | two datatypes named `A` in one `declare-datatypes` | logos and kairos accept it; ethos (#301), pathos-eo and pathos refuse it |
| logos+telos | `(_ (_ tuple a) (tuple b))` | the documented split over `_` in a proof, now reached by telos's output: logos and kairos get stuck on 2 of the 700, the flat `(tuple a b)` is checked by all five |

Not promoted:

- logos #559 (`ffc54b47`) fixed the three logos rows of the second round, after
  the revision kairos pins, so kairos still shows all three. Closing them needs
  the replay [Closure](../bug_db/README.md#closure) asks for.
- pathos still checks a raw tab, line feed or non-ASCII byte in a string
  literal, and now also a carriage return, NUL and DEL. That row is open.
- In reference files every checker refuses some things cvc5 reads: a name given
  by `:named` used as a term, some `:pattern`s, and Int and Real mixed, such as
  `(+ x 0.5)` with `x` an Int. A one-argument `(and t)` in a reference no longer
  matches the `t` cvc5 prints since ethos 0.3.0 made it a partial application,
  and kairos does not match it either. kairos reads numerals as rationals in a
  real-only logic, which ethos and pathos-eo do only under `--normalize-num`.
- telos reads scripts cvc5 refuses, without changing an answer: `007`, `@x` and
  `.x` declared, `(_ bv8 3)`, a zero-width bit-vector, a second `set-logic`,
  redeclared constants, and a sort outside the declared logic.

The same day, after the rows went out, the closure replay ran against logos
`06bfc7b1` (#554) and telos `bb614cc`. Six rows moved
([`E14`](../docs/experience.md), [`E15`](../docs/experience.md)):

- The three second-round logos rows closed on #559: logos now refuses each
  reproducer. kairos still accepts them until it bumps its logos pin.
- Both telos rows closed on `bb614cc`. Telos refuses the repeated `let` and
  prints tuples flat, and its proofs of the two regress0 files now check
  under all five.
- `f6a94c` passes under all five with #554's `Cpc.cached.eo`, but cvc5's
  `Datatypes.eo`, which that file is compiled from, does not have the change
  yet. It stays open with an `ask`.
- `c9fb7b` (duplicate datatype names) still reproduces at logos `06bfc7b1`.

## Running it in CI

Not on push. A fuzzer that fails a build finds a new bug and turns somebody's
unrelated pull request red, which is the one thing
the [README](../README.md#findings-and-reports) is most careful about. The `oracle` job already
builds ethos and caches it by commit, so the fuzzing steps hang off that job on
a schedule, upload what they find as an artifact, and warn rather than fail.

## The design, and what it does not do

Everything here is a decision to stay at the floor, so this section doubles as
the honest list of what a research-quality successor would have to add — the one
sketched among the
future projects nobody has started, which does not exist.

**No coverage guidance.** It would help, and it costs an instrumented build of
each checker, a corpus feedback loop and a scheduler. Generation plus mutation
against a real seed corpus found a crash and three divergences in the first few
thousand cases; that is the cheap end of the curve, and the expensive end can
wait until the cheap end stops paying.

**No generator that builds a derivation from the calculus.** Random Eunoia
bounces off the front end: in a differential run, roughly nineteen cases in
twenty are refused by both checkers before a rule is ever reached. Assembling a
proof step by step out of premises it has already produced is what would make
*refused* the finding rather than the default, and it is the single change that
would most raise what this reaches. It is also most of a proof-search engine.

**No soundness oracle.** "No checker may accept a refutation of a satisfiable
assumption set" needs a solver in the loop and is a claim about one checker
rather than about two. It is the class of finding the ecosystem most wants and
this tool cannot make.

**No type-correct generation.** A generator that produced only well-typed terms
would only ever ask a checker the questions it was built to answer. Types are
used to make an argument *plausible*, and `--wild` says how often to ignore even
that.

**Shrinking is syntactic**, over commands and then over parenthesised spans and
atoms. It will not, say, replace a rule with a simpler rule.

**A disagreement is not attributed.** The fuzzer says the two answers differ; it
never says which checker is wrong, because deciding that needs exactly the
semantics it does without.

**Cases are files, not streams.** Ethos also accepts a proof on stdin, and that
path is untested here.

## The code

| file | its job |
| --- | --- |
| [`anoieu_fuzz/vocab.py`](vocab.py) | what a fixed signature offers the generator: operators, their argument shapes, rules and their arities, literal categories. The only place the fuzzer touches anoieu |
| [`anoieu_fuzz/gen.py`](gen.py) | writing a case, damaging a case, splitting a file back into commands, and the one metamorphic rewrite |
| [`anoieu_fuzz/checkers.py`](checkers.py) | running a checker and reducing what it said to `accept` / `reject` / `abnormal` |
| [`anoieu_fuzz/triage.py`](triage.py) | the oracle, the buckets, the shrinker and the corpus |
| [`anoieu_fuzz/cli.py`](cli.py) | `run`, `one`, `replay`, `shrink`, `checkers` |
| [`anoieu_fuzz/smt2-solvers.json`](smt2-solvers.json) | cvc5 and telos, for `--mode smt2` |
| [`anoieu_fuzz/cpc-checkers.json`](cpc-checkers.json) | ethos, logos, pathos, pathos-eo and kairos together, for the run in [Against the CPC checkers](#against-the-cpc-checkers-pathos-pathos-eo-and-kairos) |
| [`tests/fuzz_cases.py`](../tests/fuzz_cases.py) | the harness, against checkers written in the suite so that neither ethos nor logos has to be on the machine |
