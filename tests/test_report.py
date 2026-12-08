import json
from pathlib import Path

import pytest

from planwake.benchmark import BenchmarkOptions
from planwake.cli import main
from planwake.experiment import Comparison
from planwake.lab import LabConfig, setup_case
from planwake.report import write_report
from planwake.workload import Workload


def test_static_render_is_stable_and_escapes_labels(campus: Workload, tmp_path: Path) -> None:
    run = Comparison(
        campus, campus.case("target-loans"), BenchmarkOptions(), "<script>ignored</script>"
    )
    run.error = "<img src=x onerror=ignored>"
    run.error_status = "operational-failure"
    write_report(run, tmp_path, enforce_performance=False)
    before = (tmp_path / "report.html").read_bytes()
    assert b"&lt;script&gt;ignored&lt;/script&gt;" in before
    assert b"&lt;img" in before and b"<script>" not in before
    assert not (tmp_path / ".planwake-").exists()
    write_report(run, tmp_path, enforce_performance=False)
    assert (tmp_path / "report.html").read_bytes() == before
    assert json.loads((tmp_path / "comparison.json").read_text())["exit_code"] == 2


@pytest.mark.postgres
def test_demo_writes_reports_with_expected_result_decisions(
    campus: Workload, lab_config: LabConfig, tmp_path: Path
) -> None:
    assert main(["demo", "--pairs", "3", "--warmups", "1", "--output", str(tmp_path)]) == 0
    assert (tmp_path / "index.html").is_file()
    for name, status, changed, exit_code in [
        ("target-loans", "equal", False, 0),
        ("index-removal", "equal", True, 0),
        ("duplicate-return", "row-mismatch", True, 1),
    ]:
        folder = tmp_path / name
        result = json.loads((folder / "comparison.json").read_text())
        assert result["version"] == 1
        assert result["correctness"]["status"] == status
        assert result["plans"]["changed"] is changed
        assert result["exit_code"] == exit_code
        assert len(result["samples"]) == 6
        assert lab_config.reader_password not in (folder / "report.html").read_text()
        assert lab_config.setup_password not in (folder / "comparison.json").read_text()
    assert len(campus.cases) >= 3


@pytest.mark.postgres
def test_compare_gate_and_invalid_fixture_have_distinct_codes(
    campus: Workload, lab_config: LabConfig, tmp_path: Path
) -> None:
    setup_case(lab_config, campus.seed, campus.case("target-loans"))
    arguments = ["compare", "--pairs", "2", "--warmups", "0", "--output", str(tmp_path)]
    assert main([*arguments, "--enforce-performance"]) == 2
    first = json.loads((tmp_path / "comparison.json").read_text())
    assert first["timing"]["status"] == "inconclusive" and first["error"] is None
    assert main([*arguments, "--case", "index-removal"]) == 2
    second = json.loads((tmp_path / "comparison.json").read_text())
    assert second["error_status"] == "invalid-fixture" and second["samples"] == []
