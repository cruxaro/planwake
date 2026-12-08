# Planwake

Compare PostgreSQL query results, plans and timings on a controlled fixture.

## Check a workload

```sh
uv sync --locked
uv run --locked planwake check
uv run --locked ruff check .
uv run --locked pytest
```

The check reads the manifest and parses the fixture SQL without a database connection.
The database image is PostgreSQL 18.7. The project uses reviewed synthetic queries.

## Start the fixture databases

```sh
uv run --locked planwake init-env
docker compose up -d --wait
uv run --locked planwake setup --case target-loans
PLANWAKE_TEST_DB=1 uv run --locked pytest
```

The service binds to loopback. The generated `.env` is private and ignored by Git.
Setup owns the fixtures and grants a separate query role read access. Use
`planwake setup --case target-loans --reset` to rebuild the seeded data.

## Run the demo

```sh
uv run --locked planwake demo
```

Open `.planwake/demo/index.html`. The three reports show an unchanged comparison,
an index removal, and a join that introduces duplicate rows. The demo checks that
the duplicate case fails result comparison and writes the report for inspection.

To run one experiment:

```sh
uv run --locked planwake setup --case index-removal
uv run --locked planwake compare --case index-removal --output .planwake/index-removal
```

Each run writes a standalone report and a JSON record. A shorter run such as
`--pairs 3` still checks results and plans. The timing decision stays inconclusive
below 20 complete pairs. Add `--enforce-performance` to make timing part of the gate.

| Exit | Meaning |
|---|---|
| 0 | Matching results and no enforced failure |
| 1 | Changed results or an enforced performance regression |
| 2 | Invalid or failed execution, or an inconclusive enforced timing decision |

See the [experiment method](docs/method.md) for the result contract and timing
policy, and the [release notes](docs/release.md) for the observed demo run.
