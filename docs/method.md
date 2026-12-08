# Experiment method

The seeded campus fixture has 480,000 loans. Each comparison opens two named
databases on one PostgreSQL instance. The setup role owns the fixture. The
query role takes a shared fixture lock before opening a read-only,
repeatable-read transaction. Setup takes the exclusive lock before replacing
a fixture. The comparison verifies the seed, variant, server patch and
experimental settings before running reviewed SQL.

The result oracle compares projected names and type codes first. It then
compares exact counts of typed rows. Text, booleans, integers, finite numeric
values, dates, timestamps and NULL have explicit representations. The
oracle reads at most 10,000 rows and caps total value bytes. Results are
unordered. A match covers the fixture and arguments in that run.

Timing starts at ordinary query execution and stops after consuming its
rows. The two sides run serially with alternating order and equal warmups.
JSON contains every timing sample, including the order within each pair.
The default decision requires 20 complete pairs, a paired median ratio of
at least 1.20, a paired median increase of at least 2 ms, and at least
75 percent slower pairs. Timings describe a warmed shared host. The policy
is a configurable CI heuristic.

A separate PostgreSQL EXPLAIN pass captures operators, row estimates,
actual rows per loop and inclusive buffers. The fingerprint includes
operator choices and ordered children. It excludes estimates, costs and
runtime counters. The matcher uses unique relation aliases and scope
under matched parents. It leaves ambiguous nodes unmatched. The report
provides evidence for investigating a slowdown.

## Implementation map

- `workload.py` validates the TOML and PostgreSQL syntax.
- `lab.py` owns connection roles, fixture identity and reset.
- `results.py` checks the result multiset.
- `benchmark.py` and `plans.py` measure and interpret separate passes.
- `experiment.py` keeps the paired session open through both stages.
- `report.py` writes complete JSON and HTML artifacts atomically.

The initial idea came from [Duck Duck Goose](https://devpost.com/software/duck-duck-goose-jelxr9).
[pgplan](https://github.com/JacobArthurs/pgplan) is related work on plan comparison.
Planwake uses its own workload, result oracle, timing harness and report.
