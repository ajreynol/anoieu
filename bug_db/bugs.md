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
| [Fuzzer](#fuzzer) | 5 |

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
| 95c7c0c96d6eb031 | [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) | ethos+logos | kairos, logos, pathos accepted what ethos, pathos-eo refused: Error: &lt;path&gt;:N.N: A step of rule dt-collapse-tester failed to check. | open | [tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-f6a94c/case.cpc#L2) | 2026-12-09 | 2026-12-09 |
| f24b7c370df93769 | [FUZ0001](../anoieu_fuzz/fuzzing.md#the-codes) | logos | kairos, logos accepted what ethos, pathos-eo, pathos refused: Error: &lt;path&gt;:N.N: Datatype A is declared more than once in the same declare-datatypes | open | [tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-c9fb7b/case.cpc:2](../tests/fuzz/disagreement-ethos-reject-kairos-accept-logos-accept-pat-c9fb7b/case.cpc#L2) | 2026-12-09 | 2026-12-09 |
