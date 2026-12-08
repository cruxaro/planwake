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
