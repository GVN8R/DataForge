"""Customer-facing HTML report helpers.

These helpers add presentation and context to DataForge's existing analysis
reports. They do not change the underlying statistical calculations.
"""
from html import escape
from pathlib import Path

from dataforge.reporting import generate_html_report, save_html_report


def generate_client_html_report(
    analysis_report,
    title="DataForge Insights Report",
    organization="",
    reporting_period="",
    notes="",
):
    """Generate a polished, standalone HTML report for a customer.

    All caller-supplied text is HTML-escaped. Statistical results are produced
    by the existing reporting pipeline and are not reinterpreted here.
    """
    if not isinstance(analysis_report, dict):
        raise TypeError("Analysis report must be a dictionary.")

    record_count = analysis_report.get("record_count", 0)
    if isinstance(record_count, bool) or not isinstance(record_count, int):
        raise ValueError("record_count must be a non-negative integer.")
    if record_count < 0:
        raise ValueError("record_count must be a non-negative integer.")

    base_html = generate_html_report(analysis_report, title=title)
    safe_organization = escape(str(organization))
    safe_period = escape(str(reporting_period))
    safe_notes = escape(str(notes))

    metadata_items = []
    if safe_organization:
        metadata_items.append(f"<span>{safe_organization}</span>")
    if safe_period:
        metadata_items.append(f"<span>{safe_period}</span>")
    metadata = " <span class=\"meta-separator\">|</span> ".join(metadata_items)

    notes_section = (
        f'<section class="report-notes"><h2>Notes</h2><p>{safe_notes}</p></section>'
        if safe_notes else ""
    )

    client_styles = """
        :root { color-scheme: light; }
        body { max-width: 1040px; margin: 0 auto; padding: 36px 24px;
               background: #f3f6fa; color: #172433; font-family: Arial, sans-serif; }
        h1 { margin-bottom: 8px; color: #173b57; font-size: 30px; }
        h2 { margin-top: 30px; color: #173b57; font-size: 19px; }
        .report-header { padding: 28px; border-radius: 14px; background: #fff;
                         border: 1px solid #dce4ec; }
        .report-brand { color: #526779; font-size: 12px; font-weight: 700;
                        letter-spacing: .12em; text-transform: uppercase; }
        .report-meta { margin-top: 10px; color: #526171; font-size: 13px; }
        .meta-separator { padding: 0 7px; color: #9aa8b5; }
        .report-summary { display: flex; gap: 14px; flex-wrap: wrap; margin: 18px 0; }
        .summary-card { min-width: 150px; padding: 17px 20px; border: 1px solid #dce4ec;
                        border-radius: 12px; background: #fff; }
        .summary-label { display: block; color: #526171; font-size: 12px; }
        .summary-value { display: block; margin-top: 5px; color: #173b57;
                         font-size: 25px; font-weight: 700; }
        table { width: 100%; border-collapse: collapse; margin: 14px 0 24px;
                background: #fff; border: 1px solid #dce4ec; }
        th, td { padding: 11px 12px; border-bottom: 1px solid #e5ebf0;
                 text-align: left; font-size: 13px; }
        th { background: #eaf0f5; color: #173b57; }
        tr:last-child td { border-bottom: 0; }
        p { line-height: 1.65; }
        .report-notes, .report-footer { margin-top: 26px; padding: 18px 20px;
             border-radius: 10px; background: #fff; border: 1px solid #dce4ec; }
        .report-footer { color: #526171; font-size: 12px; }
        @media (max-width: 640px) {
            body { padding: 16px 12px; }
            .report-header { padding: 20px; }
            h1 { font-size: 24px; }
            table { display: block; overflow-x: auto; }
        }
    """

    summary = (
        '<div class="report-summary"><div class="summary-card">'
        '<span class="summary-label">Records analyzed</span>'
        f'<span class="summary-value">{record_count:,}</span>'
        '</div></div>'
    )
    header = (
        '<header class="report-header">'
        '<div class="report-brand">DataForge Insights</div>'
        f'<div class="report-meta">{metadata}</div>'
        '</header>'
    )
    footer = (
        '<footer class="report-footer">'
        'Prepared with DataForge. Findings describe the supplied dataset and '
        'should be interpreted in its context. Correlation does not establish '
        'causation; verify important decisions against original records.'
        '</footer>'
    )

    base_html = base_html.replace("</style>", client_styles + "\n</style>", 1)
    base_html = base_html.replace("<body>", "<body>\n" + header + summary, 1)
    base_html = base_html.replace("</body>", notes_section + footer + "\n</body>", 1)
    return base_html


def save_client_html_report(
    analysis_report,
    output_path,
    title="DataForge Insights Report",
    organization="",
    reporting_period="",
    notes="",
):
    """Generate and save a customer-facing HTML report."""
    content = generate_client_html_report(
        analysis_report,
        title=title,
        organization=organization,
        reporting_period=reporting_period,
        notes=notes,
    )
    return save_html_report(content, Path(output_path))
