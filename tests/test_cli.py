
from unittest.mock import Mock

import pytest

from dataforge import cli


@pytest.fixture
def mock_logger(monkeypatch):
    logger = Mock()
    monkeypatch.setattr(
        cli,
        "configure_logging",
        lambda: logger
    )
    return logger


def test_parser_version():
    args = cli.create_parser().parse_args(["version"])
    assert args.command == "version"


def test_parser_import():
    args = cli.create_parser().parse_args([
        "import", "sample.csv"
    ])
    assert args.command == "import"
    assert args.file == "sample.csv"
    assert args.database == "dataforge.db"


def test_parser_list():
    args = cli.create_parser().parse_args(["list"])
    assert args.command == "list"


def test_parser_show():
    args = cli.create_parser().parse_args(["show", "5"])
    assert args.dataset_id == 5


def test_parser_analyze():
    args = cli.create_parser().parse_args([
        "analyze", "1",
        "--group-column", "region",
        "--numeric-column", "temperature"
    ])
    assert args.group_column == "region"
    assert args.numeric_column == "temperature"


def test_parser_report():
    args = cli.create_parser().parse_args([
        "report", "1", "--output", "result.md"
    ])
    assert args.command == "report"
    assert args.output == "result.md"


def test_parser_html_report():
    args = cli.create_parser().parse_args([
        "html-report", "1"
    ])
    assert args.command == "html-report"


def test_parser_contractor_report():
    args = cli.create_parser().parse_args([
        "contractor-report", "3", "--format", "markdown"
    ])
    assert args.command == "contractor-report"
    assert args.dataset_id == 3
    assert args.format == "markdown"


def test_contractor_report_command(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "contractor-report", "3"]
    )
    monkeypatch.setattr(
        cli, "get_dataset_records",
        lambda database, dataset_id: [{
            "project_name": "Test Project",
            "status": "Completed",
            "estimated_budget": 100,
            "actual_expenses": 90,
            "labor_hours": 5,
            "material_cost": 30,
        }]
    )
    monkeypatch.setattr(
        cli, "analyze_contractor_projects",
        lambda records: {"project_count": 1}
    )
    monkeypatch.setattr(
        cli, "generate_contractor_html_report",
        lambda analysis: "<html>Contractor report</html>"
    )

    saved = {}
    monkeypatch.setattr(
        cli, "save_html_report",
        lambda content, output: saved.update({
            "content": content,
            "output": output
        })
    )

    cli.main()

    assert saved["content"] == "<html>Contractor report</html>"
    assert saved["output"] == "reports/contractor_3.html"
    assert "Contractor report saved" in capsys.readouterr().out


def test_version_command(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "version"]
    )

    cli.main()

    assert "DataForge version 1.0.0" in capsys.readouterr().out
    mock_logger.info.assert_any_call(
        "Executing command: %s", "version"
    )


def test_import_command(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "import", "sample.csv"]
    )
    monkeypatch.setattr(
        cli, "read_csv",
        lambda path: [{"name": "Test"}]
    )
    monkeypatch.setattr(
        cli, "save_dataset",
        lambda database, source, records: 7
    )

    cli.main()

    assert "Imported dataset 7" in capsys.readouterr().out


def test_list_command(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "list"]
    )
    monkeypatch.setattr(
        cli, "list_datasets",
        lambda database: []
    )

    cli.main()

    assert "No datasets found" in capsys.readouterr().out


def test_show_command(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "show", "1"]
    )
    monkeypatch.setattr(
        cli, "get_dataset",
        lambda database, dataset_id: {
            "source_file": "sample.csv",
            "record_count": 1
        }
    )
    monkeypatch.setattr(
        cli, "get_dataset_records",
        lambda database, dataset_id: [{"name": "Test"}]
    )

    cli.main()

    output = capsys.readouterr().out
    assert "sample.csv" in output
    assert "Records: 1" in output


def test_analyze_command(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "analyze", "1"]
    )
    monkeypatch.setattr(
        cli, "get_dataset_records",
        lambda database, dataset_id: [{"value": 10}]
    )
    monkeypatch.setattr(
        cli, "analyze_dataset",
        lambda records, **kwargs: {"record_count": 1}
    )

    cli.main()

    assert "record_count" in capsys.readouterr().out


def test_markdown_report_command(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "report", "1"]
    )
    monkeypatch.setattr(
        cli, "get_dataset_records",
        lambda database, dataset_id: [{"value": 10}]
    )
    monkeypatch.setattr(
        cli, "analyze_dataset",
        lambda records, **kwargs: {"record_count": 1}
    )
    monkeypatch.setattr(
        cli, "generate_markdown_report",
        lambda analysis: "# Test report"
    )

    saved = {}
    monkeypatch.setattr(
        cli, "save_markdown_report",
        lambda content, output: saved.update({
            "content": content,
            "output": output
        })
    )

    cli.main()

    assert saved["content"] == "# Test report"
    assert saved["output"] == "reports/dataset_1.md"
    assert "Report saved" in capsys.readouterr().out


def test_html_report_command(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "html-report", "1"]
    )
    monkeypatch.setattr(
        cli, "get_dataset_records",
        lambda database, dataset_id: [{"value": 10}]
    )
    monkeypatch.setattr(
        cli, "analyze_dataset",
        lambda records, **kwargs: {"record_count": 1}
    )
    monkeypatch.setattr(
        cli, "generate_html_report_with_charts",
        lambda analysis, **kwargs: "<html>Test</html>"
    )

    saved = {}
    monkeypatch.setattr(
        cli, "save_html_report",
        lambda content, output: saved.update({
            "content": content,
            "output": output
        })
    )

    cli.main()

    assert saved["content"] == "<html>Test</html>"
    assert saved["output"] == "reports/dataset_1.html"
    assert "Report saved" in capsys.readouterr().out


def test_cli_reports_missing_input_file(
    monkeypatch,
    capsys,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "import", "missing.csv"]
    )
    monkeypatch.setattr(
        cli,
        "read_csv",
        Mock(side_effect=FileNotFoundError("File not found"))
    )

    with pytest.raises(SystemExit) as error:
        cli.main()

    assert error.value.code == 1
    assert "Error: File not found" in capsys.readouterr().out


def test_cli_logs_failed_command(
    monkeypatch,
    mock_logger
):
    monkeypatch.setattr(
        "sys.argv",
        ["dataforge", "import", "missing.csv"]
    )
    monkeypatch.setattr(
        cli,
        "read_csv",
        Mock(side_effect=FileNotFoundError("File not found"))
    )

    with pytest.raises(SystemExit):
        cli.main()

    mock_logger.exception.assert_called_once_with(
        "Command failed: %s", "import"
    )
