# v0.1.0 release candidate

Planwake compares ten campus checkout queries against controlled PostgreSQL
18.7 fixtures. The demo contains a no-change control, an index removal and a
query that duplicates rows.

## Observed release demo

Native PostgreSQL 18.7 on Linux x86_64, seed 314, with 5 warmups per side
and 20 alternating pairs. Times are per-side medians for this run.

| Case | Baseline | Candidate | Rows | Outcome |
| --- | ---: | ---: | --- | --- |
| No change | 0.174 ms | 0.178 ms | 96 / 96 | Matching results, same plan, below threshold |
| Index removal | 0.344 ms | 17.435 ms | 96 / 96 | Matching results, changed plan, regression |
| Duplicate return | 0.408 ms | 0.346 ms | 14 / 19 | Five row values gained a copy, correctness failure |

Index removal switched from a bitmap heap scan with a bitmap index scan child
to a sequential scan. Its candidate was slower in all 20 pairs. The duplicate
case returned the same distinct row values, with different counts.

## Verification

The 31-test suite ran against the disposable native PostgreSQL lab and covered
all ten queries. A clean environment installed the wheel and ran a live
comparison from outside the checkout. Chromium checked the standalone demo
at desktop width and 390 px. Docker Compose configuration and the GitHub
Actions workflow passed their validators. Runtime database verification used
the native PostgreSQL patch. Compose engine execution and hosted CI remain
unverified in this environment.

## Rehearse the demo

1. Open the demo index and select the no-change control.
2. Open index removal. Compare the median and scan operators, then show that
   both sides returned 96 matching rows.
3. Open duplicate return. Show the difference between 14 and 19 rows and the
   five extra copies in the result table.
