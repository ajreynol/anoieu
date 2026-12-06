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
| [ethos](#ethos) | 2 |
| [logos](#logos) | 2 |
| [eudaimonia](#eudaimonia) | 0 |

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

## eudaimonia

No open findings.
