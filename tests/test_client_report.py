import pytest

from dataforge.client_report import (
    generate_client_html_report,
    save_client_html_report,
)


def sample_analysis():
    return {
        "record_count": 12,
        "grouped_statistics": [
            {"group": "Retail", "count": 7, "average": 18.5},
            {"group": "Services", "count": 5, "average": 24.0},
        ],
        "time_trend": None,
        "outliers": None,
        "correlation": None,
    }


def test_client_report_includes_customer_metadata_and_record_count():
    report = generate_client_html_report(
        sample_analysis(),
        title="Market Snapshot",
        organization="Example Organization",
        reporting_period="2026",
    )
    assert "<h1>Market Snapshot</h1>" in report
    assert "Example Organization" in report
    assert "2026" in report
    assert ">12</span>" in report
    assert "DataForge Insights" in report


def test_client_report_escapes_customer_supplied_html():
    report = generate_client_html_report(
        sample_analysis(),
        organization="<script>alert('x')</script>",
        notes="<img src=x onerror=alert(1)>",
    )
    assert "<script>alert" not in report
    assert "&lt;script&gt;" in report
    assert "&lt;img" in report


def test_client_report_rejects_invalid_record_count():
    analysis = sample_analysis()
    analysis["record_count"] = -1
    with pytest.raises(ValueError):
        generate_client_html_report(analysis)


def test_client_report_rejects_non_integer_record_count():
    analysis = sample_analysis()
    analysis["record_count"] = "twelve"
    with pytest.raises(ValueError):
        generate_client_html_report(analysis)


def test_save_client_report_creates_file(tmp_path):
    output = tmp_path / "reports" / "customer.html"
    result = save_client_html_report(
        sample_analysis(),
        output,
        organization="Example Organization",
        notes="Demonstration report.",
    )
    assert result == output
    saved = output.read_text(encoding="utf-8")
    assert "Records analyzed" in saved
    assert "Demonstration report." in saved
