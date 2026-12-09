# Open bugs

Generated from [bugs.json](bugs.json) by `anoieu_analyzer.reporting.database`.
Do not edit this view by hand. [Update instructions](README.md).

Only open findings appear here. Entries carrying a `closed_verdict`,
including declined and intentional (won't fix) findings, are omitted.
The complete history and closure reasoning remain in [bugs.json](bugs.json).
See [Closure](README.md#closure) for the verdicts and the separate audit
of fixes awaiting landing. Open means nobody has ruled, not that a check
was re-run. Dates record ingestion, not fresh reproduction. Static evidence
links use the originally recorded source commit; fuzzer links open the
committed reproducers.

| Producer | Open findings |
| --- | ---: |
| [Static analyzer](#static-analyzer) | 1 |
| [Fuzzer](#fuzzer) | 10 |

## Static analyzer

| ID | Check | Owner | Finding | Status | Evidence | First ingested | Last ingested |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 7ca5c014646b8984 | [EO0083](../anoieu_analyzer/checks.md#eo0083) | cvc5 | rule \`arith-eq-elim-int\` matches exactly what \`arith-eq-elim-real\` matches | open | [proofs/eo/cpc/rules/Rewrites.eo:94](https://github.com/cvc5/cvc5/blob/aee8742/proofs/eo/cpc/rules/Rewrites.eo#L94) | 2026-09-16 | 2026-09-19 |

## Fuzzer

| ID | Check | Owner | Finding | Status | Evidence | First ingested | Last ingested |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 48d0d19946863a67 | [FUZ0005](../anoieu_fuzz/fuzzing.md#the-codes) | ethos+logos | ethos accepted what logos refused: Error parsing proof: Error: parametric datatype List (...) is not supported | open | [tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-147d8c/case.cpc:2](../tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-147d8c/case.cpc#L2) | 2026-09-22 | 2026-09-22 |
| 893a71805a2c431d | [FUZ0005](../anoieu_fuzz/fuzzing.md#the-codes) | ethos+logos | ethos accepted what logos refused: Error parsing proof: Error: no declaration of &lt;= takes N indices and N arguments | open | [tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-acb5d4/case.cpc:2](../tests/fuzz/disagreement-ethos-accept-logos-reject-error-parsing-pro-acb5d4/case.cpc#L2) | 2026-09-22 | 2026-09-22 |
| 598b1643912a9681 | [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) | pathos | pathos accepted what ethos, logos refused: Error: &lt;path&gt;:N.N: Illegal string character, whitespace other than space must be encoded as an escape sequence, e.g. \\u{N} for tab | open | [tests/fuzz/disagreement-ethos-reject-logos-reject-pathos-accept-err-854728/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-logos-reject-pathos-accept-err-854728/case.cpc#L2) | 2026-12-07 | 2026-12-07 |
| 0219650be8a673a7 | [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) | logos | logos accepted what ethos refused: Error: &lt;path&gt;:N.N: Expected SMT-LIBv2 symbol, got \`\_\` (INTEGER\_LITERAL). | open | [tests/fuzz/disagreement-ethos-reject-logos-accept-error-path-n-n-ex-7fc265/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-logos-accept-error-path-n-n-ex-7fc265/case.cpc#L2) | 2026-12-07 | 2026-12-07 |
| ba6632880909e665 | [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) | logos | logos accepted what ethos refused: Error: &lt;path&gt;:N.N: Expression of unexpected type: | open | [tests/fuzz/disagreement-ethos-reject-logos-accept-error-path-n-n-ex-212f66/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-logos-accept-error-path-n-n-ex-212f66/case.cpc#L2) | 2026-12-07 | 2026-12-07 |
| c03c02eb87755eac | [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) | logos | logos accepted what ethos refused: Error: &lt;path&gt;:N.N: Expected rule in step | open | [tests/fuzz/disagreement-ethos-reject-logos-accept-error-path-n-n-ex-0bb5fa/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-logos-accept-error-path-n-n-ex-0bb5fa/case.cpc#L2) | 2026-12-07 | 2026-12-07 |
| 95c7c0c96d6eb031 | [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) | ethos+logos | kairos, logos, pathos accepted what ethos, pathos-eo refused: Error: &lt;path&gt;:N.N: A step of rule dt-collapse-tester failed to check. | open | [tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc#L2) | 2026-12-09 | 2026-12-09 |
| f24b7c370df93769 | [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) | logos | kairos, logos accepted what ethos, pathos-eo, pathos refused: Error: &lt;path&gt;:N.N: Datatype A is declared more than once in the same declare-datatypes | open | [tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-c9fb7b/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-c9fb7b/case.cpc#L2) | 2026-12-09 | 2026-12-09 |
| 0c0a69772d0bcbc3 | [FUZ0005](../anoieu_fuzz/fuzzing.md#the-codes) | logos+telos | ethos, pathos, pathos-eo accepted what logos, kairos refused: Error: the checker became stuck while loading assumption N: | open | [tests/fuzz/disagreement-ethos-accept-kairos-reject-logos-reject-pat-0a9f70/case.cpc:2](../tests/fuzz/disagreement-ethos-accept-kairos-reject-logos-reject-pat-0a9f70/case.cpc#L2) | 2026-12-09 | 2026-12-09 |
| 4097ed6be31ed8c4 | [FUZ0006](../anoieu_fuzz/fuzzing.md#the-codes) | telos | telos answered sat where cvc5 answered unsat | open | [tests/fuzz/contradiction-cvc5-unsat-telos-sat-8e03b6/case.smt2:2](../tests/fuzz/contradiction-cvc5-unsat-telos-sat-8e03b6/case.smt2#L2) | 2026-12-09 | 2026-12-09 |
