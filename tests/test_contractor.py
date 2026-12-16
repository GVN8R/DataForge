import pytest

from dataforge.contractor import (
    analyze_contractor_projects,
    generate_contractor_html_report,
    generate_contractor_markdown_report,
)


@pytest.fixture
def contractor_records():
    return [
        {
            "project_id": "1",
            "project_name": "Kitchen Remodel",
            "status": "Completed",
            "estimated_budget": "10000",
            "actual_expenses": "9500",
            "labor_hours": "120",
            "material_cost": "3200",
            "start_date": "2026-10-01",
        },
        {
            "project_id": "2",
            "project_name": "Office Build",
            "status": "In Progress",
            "estimated_budget": "20000",
            "actual_expenses": "21500",
            "labor_hours": "240",
            "material_cost": "7100",
            "start_date": "2026-11-01",
        },
    ]


def test_analyze_contractor_projects_calculates_totals(contractor_records):
    report = analyze_contractor_projects(contractor_records)

    assert report["project_count"] == 2
    assert report["totals"]["estimated_budget"] == 30000
    assert report["totals"]["actual_expenses"] == 31000
    assert report["totals"]["budget_variance"] == 1000
    assert report["totals"]["labor_hours"] == 360
    assert report["totals"]["material_cost"] == 10300
    assert report["over_budget_count"] == 1
    assert report["under_or_on_budget_count"] == 1


def test_analyze_contractor_projects_counts_statuses(contractor_records):
    report = analyze_contractor_projects(contractor_records)

    assert report["status_counts"] == {
        "Completed": 1,
        "In Progress": 1,
    }


def test_analyze_contractor_projects_rejects_empty_records():
    with pytest.raises(ValueError, match="contains no records"):
        analyze_contractor_projects([])


def test_analyze_contractor_projects_reports_missing_columns():
    with pytest.raises(ValueError, match="Missing required contractor columns"):
        analyze_contractor_projects([{"project_name": "Incomplete"}])


@pytest.mark.parametrize("value", ["not-a-number", "nan", "inf", -1])
def test_analyze_contractor_projects_rejects_invalid_costs(
    contractor_records, value
):
    contractor_records[0]["actual_expenses"] = value

    with pytest.raises(ValueError):
        analyze_contractor_projects(contractor_records)


def test_markdown_report_contains_project_variance(contractor_records):
    report = generate_contractor_markdown_report(
        analyze_contractor_projects(contractor_records)
    )

    assert "# Contractor Operations Report" in report
    assert "Budget variance (actual minus estimated)" in report
    assert "| Kitchen Remodel | Completed |" in report
    assert "$1,500.00" in report


def test_html_report_contains_summary_and_escapes_untrusted_text(
    contractor_records
):
    contractor_records[0]["project_name"] = "<script>alert(1)</script>"
    report = generate_contractor_html_report(
        analyze_contractor_projects(contractor_records),
        title="Contractor <Report>",
    )

    assert "<!doctype html>" in report
    assert "Operations summary" in report
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in report
    assert "<script>alert(1)</script>" not in report
    assert "Contractor &lt;Report&gt;" in report
