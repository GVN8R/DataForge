# Customer-ready report workflow

DataForge can generate a customer-facing HTML wrapper around its existing
analysis output with `dataforge.client_report`.

## Python usage

```python
from dataforge.client_report import save_client_html_report

analysis = {
    "record_count": 120,
    "grouped_statistics": [
        {"group": "Retail", "count": 70, "average": 18.5},
        {"group": "Services", "count": 50, "average": 24.0},
    ],
    "time_trend": None,
    "outliers": None,
    "correlation": None,
}

save_client_html_report(
    analysis,
    "reports/customer_snapshot.html",
    title="Customer Market Snapshot",
    organization="Example Organization",
    reporting_period="2026",
    notes="Demonstration using public data.",
)
```

## Included presentation features

- DataForge-branded report header.
- Customer/organization and reporting-period metadata.
- Record-count summary.
- Responsive layout for mobile and desktop.
- Optional notes section.
- Escaping of customer-supplied metadata and notes.
- Interpretation caveat reminding readers that correlation does not establish
  causation.

## Important limitations

This is a presentation layer, not a validation of the source data. It reports
the analysis results supplied to it. DataForge operators must verify data
provenance, permissions, definitions, reference periods, and conclusions before
sending a report to a customer. Do not submit sensitive personal or confidential
business data without an appropriate agreement and safeguards.
