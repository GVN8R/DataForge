"""Contractor-focused project cost and operations reporting."""

from collections import Counter
from html import escape
import math


REQUIRED_COLUMNS = (
    "project_name",
    "status",
    "estimated_budget",
    "actual_expenses",
    "labor_hours",
    "material_cost",
)

NUMERIC_COLUMNS = (
    "estimated_budget",
    "actual_expenses",
    "labor_hours",
    "material_cost",
)


def _number(value, column, row_number):
    """Convert a spreadsheet value to a finite number with useful errors."""
    if value is None or isinstance(value, bool) or str(value).strip() == "":
        raise ValueError(
            f"Missing numeric value for '{column}' in record {row_number}."
        )
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"Invalid numeric value for '{column}' in record {row_number}: "
            f"{value!r}."
        ) from None
    if not math.isfinite(result):
        raise ValueError(
            f"Non-finite numeric value for '{column}' in record {row_number}."
        )
    if result < 0:
        raise ValueError(
            f"Negative values are not supported for '{column}' "
            f"in record {row_number}."
        )
    return result


def analyze_contractor_projects(records):
    """Validate contractor project records and calculate operational totals.

    Budget variance is actual expenses minus estimated budget: positive values
    indicate spending above the estimate; negative values indicate spending
    below the estimate. This report does not calculate profit.
    """
    if not isinstance(records, list):
        raise TypeError("records must be a list of dictionaries.")
    if not records:
        raise ValueError("The contractor dataset contains no records.")
    if any(not isinstance(record, dict) for record in records):
        raise TypeError("Every contractor record must be a dictionary.")

    available = set().union(*(record.keys() for record in records))
    missing = sorted(set(REQUIRED_COLUMNS) - available)
    if missing:
        raise ValueError(
            "Missing required contractor columns: " + ", ".join(missing)
        )

    projects = []
    statuses = Counter()
    totals = {
        "estimated_budget": 0.0,
        "actual_expenses": 0.0,
        "budget_variance": 0.0,
        "labor_hours": 0.0,
        "material_cost": 0.0,
    }

    for index, record in enumerate(records, start=1):
        name = str(record.get("project_name") or "").strip()
        status = str(record.get("status") or "").strip()
        if not name:
            raise ValueError(f"Missing project_name in record {index}.")
        if not status:
            raise ValueError(f"Missing status in record {index}.")

        values = {
            column: _number(record.get(column), column, index)
            for column in NUMERIC_COLUMNS
        }
        variance = values["actual_expenses"] - values["estimated_budget"]
        project = {
            "project_id": record.get("project_id", ""),
            "project_name": name,
            "status": status,
            **values,
            "budget_variance": variance,
            "start_date": record.get("start_date", ""),
        }
        projects.append(project)
        statuses[status] += 1
        for column, value in values.items():
            totals[column] += value
        totals["budget_variance"] += variance

    return {
        "project_count": len(projects),
        "status_counts": dict(sorted(statuses.items())),
        "totals": totals,
        "projects": projects,
        "over_budget_count": sum(
            project["budget_variance"] > 0 for project in projects
        ),
        "under_or_on_budget_count": sum(
            project["budget_variance"] <= 0 for project in projects
        ),
    }


def _money(value):
    return f"${value:,.2f}"


def generate_contractor_markdown_report(analysis, title="Contractor Operations Report"):
    """Render contractor analysis as a Markdown report."""
    totals = analysis["totals"]
    lines = [
        f"# {title}",
        "",
        "## Operations summary",
        "",
        f"- Projects: {analysis['project_count']}",
        f"- Estimated budgets: {_money(totals['estimated_budget'])}",
        f"- Actual expenses: {_money(totals['actual_expenses'])}",
        f"- Budget variance (actual minus estimated): {_money(totals['budget_variance'])}",
        f"- Labor hours: {totals['labor_hours']:,.2f}",
        f"- Material costs: {_money(totals['material_cost'])}",
        f"- Projects over estimate: {analysis['over_budget_count']}",
        "",
        "## Project status",
        "",
        "| Status | Projects |",
        "|---|---:|",
    ]
    for status, count in analysis["status_counts"].items():
        lines.append(f"| {status} | {count} |")

    lines.extend([
        "",
        "## Project cost details",
        "",
        "| Project | Status | Estimated budget | Actual expenses | Variance | Labor hours | Material cost |",
        "|---|---|---:|---:|---:|---:|---:|",
    ])
    for project in analysis["projects"]:
        lines.append(
            f"| {project['project_name']} | {project['status']} | "
            f"{_money(project['estimated_budget'])} | "
            f"{_money(project['actual_expenses'])} | "
            f"{_money(project['budget_variance'])} | "
            f"{project['labor_hours']:,.2f} | "
            f"{_money(project['material_cost'])} |"
        )
    lines.extend([
        "",
        "> Budget variance is actual expenses minus estimated budget. "
        "Positive values indicate spending above the estimate. "
        "This report does not calculate profit.",
    ])
    return "\n".join(lines)


def generate_contractor_html_report(analysis, title="Contractor Operations Report"):
    """Render a self-contained HTML contractor report."""
    totals = analysis["totals"]
    cards = [
        ("Projects", str(analysis["project_count"])),
        ("Estimated budgets", _money(totals["estimated_budget"])),
        ("Actual expenses", _money(totals["actual_expenses"])),
        ("Budget variance", _money(totals["budget_variance"])),
        ("Labor hours", f"{totals['labor_hours']:,.2f}"),
        ("Material costs", _money(totals["material_cost"])),
    ]
    card_html = "".join(
        f'<article class="card"><span>{escape(label)}</span>'
        f'<strong>{escape(value)}</strong></article>'
        for label, value in cards
    )
    status_rows = "".join(
        f"<tr><td>{escape(status)}</td><td>{count}</td></tr>"
        for status, count in analysis["status_counts"].items()
    )
    project_rows = "".join(
        "<tr>"
        f"<td>{escape(str(project['project_name']))}</td>"
        f"<td>{escape(str(project['status']))}</td>"
        f"<td>{_money(project['estimated_budget'])}</td>"
        f"<td>{_money(project['actual_expenses'])}</td>"
        f"<td>{_money(project['budget_variance'])}</td>"
        f"<td>{project['labor_hours']:,.2f}</td>"
        f"<td>{_money(project['material_cost'])}</td>"
        "</tr>"
        for project in analysis["projects"]
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>
:root {{ color-scheme: light; }}
body {{ font-family: Arial, sans-serif; margin: 0; padding: 32px;
       color: #1f2937; background: #f3f6fa; }}
main {{ max-width: 1100px; margin: auto; }}
h1, h2 {{ color: #173b5e; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit,minmax(170px,1fr));
          gap: 14px; margin: 22px 0; }}
.card {{ background: white; padding: 18px; border-radius: 10px;
         box-shadow: 0 1px 4px #0001; }}
.card span {{ display: block; color: #5b6470; font-size: 13px; }}
.card strong {{ display: block; margin-top: 8px; font-size: 22px; }}
section {{ background: white; padding: 20px; margin: 20px 0;
           border-radius: 10px; overflow-x: auto; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ padding: 10px; border-bottom: 1px solid #e5e7eb;
          text-align: left; white-space: nowrap; }}
th {{ background: #eaf0f6; }}
.note {{ color: #596579; font-size: 13px; }}
</style>
</head>
<body><main>
<h1>{escape(title)}</h1>
<p>Summary of project budgets, expenses, labor, materials, and status.</p>
<div class="cards">{card_html}</div>
<section><h2>Project status</h2>
<table><thead><tr><th>Status</th><th>Projects</th></tr></thead>
<tbody>{status_rows}</tbody></table></section>
<section><h2>Project cost details</h2>
<table><thead><tr><th>Project</th><th>Status</th><th>Estimated budget</th>
<th>Actual expenses</th><th>Variance</th><th>Labor hours</th>
<th>Material cost</th></tr></thead><tbody>{project_rows}</tbody></table>
</section>
<p class="note">Budget variance is actual expenses minus estimated budget.
Positive values indicate spending above the estimate. This report does not
calculate profit.</p>
</main></body></html>"""
