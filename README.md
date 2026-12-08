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
