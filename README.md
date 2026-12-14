# Planwake

PostgreSQL query regression workbench. This repository preserves the development history. [Planwake Public](https://github.com/cruxaro/planwake-public) is the version featured in the portfolio.

Planwake runs baseline and candidate queries against a disposable PostgreSQL
fixture. It compares projected columns and exact row counts, including
duplicates, then records paired timings and execution plans in a static HTML
report with JSON evidence.

## Run the demo

Clone the development source with `git clone https://github.com/cruxaro/planwake.git` and run the demo from the checkout.

For a container-free setup, follow the [native PostgreSQL walkthrough](docs/native-demo.md).
For the Compose setup, run these commands from the repository root.

```sh
uv sync --locked
test -f .env || uv run --locked planwake init-env
docker compose up -d --wait
uv run --locked planwake demo
```

Open `.planwake/demo/index.html`. The three reports use synthetic campus
equipment checkout data.

| Case | What you'll see |
| --- | --- |
| Target loans | Matching rows and the same plan shape for an unchanged query. |
| Index removal | Matching rows with a different scan after removing the account index. |
| Duplicate return | Five loan rows appear twice in the candidate. The report shows the row value and both counts. |

The demo exits successfully when it observes the expected outcomes, including
the duplicate-row mismatch. Docker Compose starts the pinned PostgreSQL 18.7
image and exposes it on loopback. Keep the generated `.env` with the local
fixture. Use `docker compose down` to stop the lab and retain the volume.

## Compare a case

```sh
uv run --locked planwake setup --case index-removal
uv run --locked planwake compare --case index-removal
```

Open `.planwake/runs/index-removal/report.html` or read `comparison.json` in
the same directory. Use `--output` to choose another directory. Use `setup
--reset` to rebuild the selected fixtures.

Read the result verdict first. If the results match, use the plan differences
and timing samples to investigate performance. Plan changes alone do not fail
a comparison. The default timing policy needs 20 complete pairs. A shorter
run with `--pairs 3` still compares results and plans. Add
`--enforce-performance` to gate on timing for a controlled machine.

| `compare` exit | Meaning |
| --- | --- |
| 0 | Results match and any enabled timing gate passed. |
| 1 | Projected columns or row counts differ, or the enabled timing gate found a regression. |
| 2 | The comparison could not complete, or the enabled timing gate was inconclusive. |

## Verify locally

```sh
uv run --locked planwake check
uv run --locked ruff format --check .
uv run --locked ruff check .
PLANWAKE_TEST_DB=1 uv run --locked pytest
```

`planwake check` validates the workload without connecting to PostgreSQL.
Use reviewed SQL and disposable fixtures. The HTML and JSON include the SQL,
parameters, and any reported row values. See the [experiment method](docs/method.md)
and [macOS release measurements](docs/release.md).
