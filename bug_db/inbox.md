# Open findings, by the project they are about

Generated from [bugs.json](bugs.json) by `anoieu_analyzer.reporting.database`.
It is current as of the database it was generated from, and CI fails if the two differ.
Do not edit this view by hand. **If you work in one of these projects and
were sent here, read [for-maintainers.md](for-maintainers.md) first**: it says
how to reproduce a finding against your `main`, which verdicts exist, and
where your answer goes.

A finding owned by two projects is a disagreement between them and is listed
under both. *Ask*, where present, is the current question, written by a
person after the latest replay; where it is absent, rule on the claim as
stated.

| Project | Open findings |
| --- | ---: |
| [cvc5](#cvc5) | 1 |
| [ethos](#ethos) | 3 |
| [logos](#logos) | 4 |
| [eudaimonia](#eudaimonia) | 0 |
| [pathos](#pathos) | 1 |

## cvc5

### `7ca5c014646b8984` · [EO0083](../anoieu_analyzer/checks.md#eo0083)

- **Claim:** rule \`arith-eq-elim-int\` matches exactly what \`arith-eq-elim-real\` matches
- **Where:** [proofs/eo/cpc/rules/Rewrites.eo:94](https://github.com/cvc5/cvc5/blob/aee8742/proofs/eo/cpc/rules/Rewrites.eo#L94)
- **Measured at:** cvc5 `aee8742`
- **First and last ingested:** 2026-09-16, 2026-09-19

Reproduce: read the line as your `main` ships it, against what [EO0083](../anoieu_analyzer/checks.md#eo0083) claims.

## ethos

### `48d0d19946863a67` · [FUZ0005](../anoieu_fuzz/fuzzing.md#the-codes) · a disagreement with logos

- **Claim:** ethos accepted what logos refused: Error parsing proof: Error: parametric datatype List (...) is not supported
- **Where:** [tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-147d8c/case.cpc:2](../tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-147d8c/case.cpc#L2)
- **Recorded:** ethos correct; logos rejected, exit 1 — Error parsing proof: Error: parametric datatype List (...) is not supported
- **Note:** a parametric datatype, on a proof cvc5 wrote; 5 of 448 harvested cvc5 proofs carry a par block, so this is reachable from ordinary output rather than only from generated input
- **First and last ingested:** 2026-09-22, 2026-09-22

**Ask.** Replayed 2026-12-06 against ethos `main` `4387d4c6` and logos `main` `c88e4c2d`, both built from exports: **the recorded cause is gone, and a narrower disagreement is left.** logos now reads parametric datatypes: with `(as nil (List Int))` on line 4, both checkers print `correct`. What still disagrees is the line as committed, `( nil (List Int))`, an ambiguous constructor applied to its return type without `as`. ethos prints `correct`. logos becomes stuck loading assumption 1 and prints `incorrect`, so a fresh run would bucket it as `disagreement-ethos-accept-logos-reject-error-the-checker-f34088`. The ethos user manual, *Ambiguous Functions*, says every use of an ambiguous function must use `as`, so ethos accepts a form its own manual rules out, probably because `as` is sugar for an opaque application that the bare form reaches directly. **ethos:** should the bare application be refused, or is it Eunoia that the manual should document? **logos:** if it is not Eunoia, refusing it at parse with a message is better than becoming stuck. If ethos rules that it is, read it as `as`. The row closes on whichever side's change or ruling settles it, recorded as `closed_by`.

Reproduce, from a checkout of anoieu:

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz replay --mode proof \
    --signature <logos>/install/defs/Cpc.cached.eo tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-147d8c/case.cpc
```

### `893a71805a2c431d` · [FUZ0005](../anoieu_fuzz/fuzzing.md#the-codes) · a disagreement with logos

- **Claim:** ethos accepted what logos refused: Error parsing proof: Error: no declaration of &lt;= takes N indices and N arguments
- **Where:** [tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-acb5d4/case.cpc:2](../tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-acb5d4/case.cpc#L2)
- **Recorded:** ethos correct; logos rejected, exit 1 — Error parsing proof: Error: no declaration of &lt;= takes N indices and N arguments
- **Note:** a chainable operator applied to one argument, which ethos evaluates; not seen in 448 harvested cvc5 proofs, so this is a question about the language rather than about cvc5 output
- **First and last ingested:** 2026-09-22, 2026-09-22

**Ask.** Replayed 2026-12-06 against ethos `main` `4387d4c6` and logos `main` `c88e4c2d`, both built from exports: **unchanged.** `(<= 7)` is a `:chainable` operator applied to one argument. The ethos user manual, *Chainable*, defines that case: it reduces to the nil terminator of the combining operator, which is `and`'s `true` in CPC. So ethos is following its documentation, and the file is a valid refutation of `true` and `(not true)`. logos refuses to parse it: `no declaration of <= takes 0 indices and 1 arguments`. **logos:** support the single-argument form, or say it is out of scope. cvc5 emitted it in none of 448 harvested proofs, so `declined` with that reason is a legitimate answer. **ethos:** nothing is asked unless you read the manual differently.

Reproduce, from a checkout of anoieu:

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz replay --mode proof \
    --signature <logos>/install/defs/Cpc.cached.eo tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-acb5d4/case.cpc
```

### `95c7c0c96d6eb031` · [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) · a disagreement with logos

- **Claim:** kairos, logos, pathos accepted what ethos, pathos-eo refused: Error: &lt;path&gt;:N.N: A step of rule dt-collapse-tester failed to check.
- **Where:** [tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc#L2)
- **Recorded:** ethos rejected, exit -6 — Error: &lt;path&gt;:N.N: A step of rule dt-collapse-tester failed to check.; pathos-eo rejected, exit 1 — Error: &lt;path&gt;:N.N: A step of rule dt-collapse-tester failed to check.; logos correct; pathos correct; kairos correct
- **Note:** the two readings of an ambiguous constructor under as. cvc5 de4340a writes (is nil (as nil (L Int))), the tester's constructor bare, in dt-collapse-tester steps of ordinary proofs (e.g. (assert (not ((\_ is nil) (as nil (L Int)))))). ethos reads (as nil T) as the opaque (\_ nil T), so CPC's $dt\_eq\_cons finds nil and (\_ nil T) unequal and the step fails; pathos-eo follows ethos. logos, kairos and pathos read both as one nil and accept, so pathos and pathos-eo also disagree. With (is (as nil (L Int)) ...) all five accept. Under logos's semantics the step is valid, so this is ethos refusing cvc5 output rather than an unsound acceptance. ethos+logos: which reading is CPC's; cvc5 (printer) or the $dt\_eq\_cons signature may be where it is fixed. Found at ethos 4ee814e0, logos fcfd6d86, pathos a45755d, kairos 0d1e701 (pins logos 1400f582), with logos fcfd6d86's Cpc.cached.eo (identical to kairos's and pathos's)
- **First and last ingested:** 2026-12-09, 2026-12-09

**Ask.** logos #554 (06bfc7b1) changed dt-collapse-tester's requirement in logos's compiled copy of the signature, `install/defs/Cpc.cached.eo`, to `($dt_eq_cons ($dt_inst_cons_of (eo::typeof t) c) t)`, and with that copy all five checkers accept the reproducer (replayed 2026-12-09). That file is compiled from cvc5's `Cpc.eo`, and cvc5 `main` de4340a's `proofs/eo/cpc/rules/Datatypes.eo` still has `($dt_eq_cons c t)`; no fetched cvc5 branch has the new text. Does the change go to cvc5's signature? The row closes when it lands there.

Reproduce, from a checkout of anoieu:

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz replay --mode proof \
    --signature <logos>/install/defs/Cpc.cached.eo tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc
```

## logos

### `48d0d19946863a67` · [FUZ0005](../anoieu_fuzz/fuzzing.md#the-codes) · a disagreement with ethos

- **Claim:** ethos accepted what logos refused: Error parsing proof: Error: parametric datatype List (...) is not supported
- **Where:** [tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-147d8c/case.cpc:2](../tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-147d8c/case.cpc#L2)
- **Recorded:** ethos correct; logos rejected, exit 1 — Error parsing proof: Error: parametric datatype List (...) is not supported
- **Note:** a parametric datatype, on a proof cvc5 wrote; 5 of 448 harvested cvc5 proofs carry a par block, so this is reachable from ordinary output rather than only from generated input
- **First and last ingested:** 2026-09-22, 2026-09-22

**Ask.** Replayed 2026-12-06 against ethos `main` `4387d4c6` and logos `main` `c88e4c2d`, both built from exports: **the recorded cause is gone, and a narrower disagreement is left.** logos now reads parametric datatypes: with `(as nil (List Int))` on line 4, both checkers print `correct`. What still disagrees is the line as committed, `( nil (List Int))`, an ambiguous constructor applied to its return type without `as`. ethos prints `correct`. logos becomes stuck loading assumption 1 and prints `incorrect`, so a fresh run would bucket it as `disagreement-ethos-accept-logos-reject-error-the-checker-f34088`. The ethos user manual, *Ambiguous Functions*, says every use of an ambiguous function must use `as`, so ethos accepts a form its own manual rules out, probably because `as` is sugar for an opaque application that the bare form reaches directly. **ethos:** should the bare application be refused, or is it Eunoia that the manual should document? **logos:** if it is not Eunoia, refusing it at parse with a message is better than becoming stuck. If ethos rules that it is, read it as `as`. The row closes on whichever side's change or ruling settles it, recorded as `closed_by`.

Reproduce, from a checkout of anoieu:

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz replay --mode proof \
    --signature <logos>/install/defs/Cpc.cached.eo tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-147d8c/case.cpc
```

### `893a71805a2c431d` · [FUZ0005](../anoieu_fuzz/fuzzing.md#the-codes) · a disagreement with ethos

- **Claim:** ethos accepted what logos refused: Error parsing proof: Error: no declaration of &lt;= takes N indices and N arguments
- **Where:** [tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-acb5d4/case.cpc:2](../tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-acb5d4/case.cpc#L2)
- **Recorded:** ethos correct; logos rejected, exit 1 — Error parsing proof: Error: no declaration of &lt;= takes N indices and N arguments
- **Note:** a chainable operator applied to one argument, which ethos evaluates; not seen in 448 harvested cvc5 proofs, so this is a question about the language rather than about cvc5 output
- **First and last ingested:** 2026-09-22, 2026-09-22

**Ask.** Replayed 2026-12-06 against ethos `main` `4387d4c6` and logos `main` `c88e4c2d`, both built from exports: **unchanged.** `(<= 7)` is a `:chainable` operator applied to one argument. The ethos user manual, *Chainable*, defines that case: it reduces to the nil terminator of the combining operator, which is `and`'s `true` in CPC. So ethos is following its documentation, and the file is a valid refutation of `true` and `(not true)`. logos refuses to parse it: `no declaration of <= takes 0 indices and 1 arguments`. **logos:** support the single-argument form, or say it is out of scope. cvc5 emitted it in none of 448 harvested proofs, so `declined` with that reason is a legitimate answer. **ethos:** nothing is asked unless you read the manual differently.

Reproduce, from a checkout of anoieu:

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz replay --mode proof \
    --signature <logos>/install/defs/Cpc.cached.eo tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-acb5d4/case.cpc
```

### `95c7c0c96d6eb031` · [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) · a disagreement with ethos

- **Claim:** kairos, logos, pathos accepted what ethos, pathos-eo refused: Error: &lt;path&gt;:N.N: A step of rule dt-collapse-tester failed to check.
- **Where:** [tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc#L2)
- **Recorded:** ethos rejected, exit -6 — Error: &lt;path&gt;:N.N: A step of rule dt-collapse-tester failed to check.; pathos-eo rejected, exit 1 — Error: &lt;path&gt;:N.N: A step of rule dt-collapse-tester failed to check.; logos correct; pathos correct; kairos correct
- **Note:** the two readings of an ambiguous constructor under as. cvc5 de4340a writes (is nil (as nil (L Int))), the tester's constructor bare, in dt-collapse-tester steps of ordinary proofs (e.g. (assert (not ((\_ is nil) (as nil (L Int)))))). ethos reads (as nil T) as the opaque (\_ nil T), so CPC's $dt\_eq\_cons finds nil and (\_ nil T) unequal and the step fails; pathos-eo follows ethos. logos, kairos and pathos read both as one nil and accept, so pathos and pathos-eo also disagree. With (is (as nil (L Int)) ...) all five accept. Under logos's semantics the step is valid, so this is ethos refusing cvc5 output rather than an unsound acceptance. ethos+logos: which reading is CPC's; cvc5 (printer) or the $dt\_eq\_cons signature may be where it is fixed. Found at ethos 4ee814e0, logos fcfd6d86, pathos a45755d, kairos 0d1e701 (pins logos 1400f582), with logos fcfd6d86's Cpc.cached.eo (identical to kairos's and pathos's)
- **First and last ingested:** 2026-12-09, 2026-12-09

**Ask.** logos #554 (06bfc7b1) changed dt-collapse-tester's requirement in logos's compiled copy of the signature, `install/defs/Cpc.cached.eo`, to `($dt_eq_cons ($dt_inst_cons_of (eo::typeof t) c) t)`, and with that copy all five checkers accept the reproducer (replayed 2026-12-09). That file is compiled from cvc5's `Cpc.eo`, and cvc5 `main` de4340a's `proofs/eo/cpc/rules/Datatypes.eo` still has `($dt_eq_cons c t)`; no fetched cvc5 branch has the new text. Does the change go to cvc5's signature? The row closes when it lands there.

Reproduce, from a checkout of anoieu:

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz replay --mode proof \
    --signature <logos>/install/defs/Cpc.cached.eo tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc
```

### `f24b7c370df93769` · [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes)

- **Claim:** kairos, logos accepted what ethos, pathos-eo, pathos refused: Error: &lt;path&gt;:N.N: Datatype A is declared more than once in the same declare-datatypes
- **Where:** [tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-c9fb7b/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-c9fb7b/case.cpc#L2)
- **Recorded:** ethos rejected, exit -6 — Error: &lt;path&gt;:N.N: Datatype A is declared more than once in the same declare-datatypes; pathos-eo rejected, exit 1 — Error: &lt;path&gt;:N.N: Datatype A is declared more than once in the same declare-datatypes; logos correct; pathos rejected, exit 1 — Error: &lt;path&gt;:N.N: Datatype A is declared more than once in the same declare-datatypes; kairos correct
- **Note:** logos accepts two datatypes of the same name in one declare-datatypes; ethos (since #301), pathos-eo and pathos refuse it, as SMT-LIB and cvc5 do. logos main has no such check (parseDatatypes, Logos/Parser/Core.lean), and kairos inherits it through its pin. telos also accepts the SMT-LIB input cvc5 refuses and writes such a declaration into its proofs, which kairos then checks as correct. Found at ethos 4ee814e0, logos fcfd6d86, pathos a45755d, kairos 0d1e701 (pins logos 1400f582), with logos fcfd6d86's Cpc.cached.eo (identical to kairos's and pathos's)
- **First and last ingested:** 2026-12-09, 2026-12-09

Reproduce, from a checkout of anoieu:

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz replay --mode proof \
    --signature <logos>/install/defs/Cpc.cached.eo tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-c9fb7b/case.cpc
```

## eudaimonia

No open findings.

## pathos

### `598b1643912a9681` · [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes)

- **Claim:** pathos accepted what ethos, logos refused: Error: &lt;path&gt;:N.N: Illegal string character, whitespace other than space must be encoded as an escape sequence, e.g. \\u{N} for tab
- **Where:** [tests/fuzz/disagreement-ethos-reject-logos-reject-pathos-accept-err-854728/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-logos-reject-pathos-accept-err-854728/case.cpc#L2)
- **Recorded:** ethos rejected, exit -6 — Error: &lt;path&gt;:N.N: Illegal string character, whitespace other than space must be encoded as an escape sequence, e.g. \\u{N} for tab; logos rejected, exit 1 — Error parsing proof: Error: the string literal "a	b" contains the character with code N, which has to be written as an escape sequence such as \\u{N}; pathos correct
- **Note:** pathos reads a raw tab, line feed or byte from 128 up (e.g. é) in a string literal; ethos (since #309) and logos (since #555, c88e4c2d, the revision pathos pins) refuse it. pathos's CPC documentation (keep\_all\_chars) says it keeps these characters because logos does, which logos no longer does. Found at ethos 7f54a565, logos c2db72a1, pathos b0c4527
- **First and last ingested:** 2026-12-07, 2026-12-07

**Ask.** Replayed 2026-12-09 against pathos `main` 397007a (built from the checkout), ethos 4ee814e0, logos 06bfc7b1 and kairos 0d1e701: **unchanged.** `pathos` still prints `correct` for a raw tab in a string literal, and also for a raw line feed, carriage return, NUL, DEL and `é`. ethos, pathos-eo, logos and kairos refuse each one. pathos now pins logos 7059277d (`difftest.env`), which includes #555, and the comment on `keep_all_chars` (`crates/pathos-check/src/checker.rs`) still says these are read "as logos does", which logos no longer does. **pathos:** drop `keep_all_chars` from `Options::cpc_checker`, or keep only the UTF-8 code-point reading logos still has, and refuse the control characters and raw non-ASCII bytes ethos refuses.

Reproduce, from a checkout of anoieu:

```bash
ETHOS=<ethos>/build/src/ethos LOGOS=<logos>/.lake/build/bin/logos \
  python3 -m anoieu_fuzz replay --mode proof \
    --signature <logos>/install/defs/Cpc.cached.eo tests/fuzz/disagreement-ethos-reject-logos-reject-pathos-accept-err-854728/case.cpc
```
