# DataForge — Public Data Intelligence Platform

DataForge is a Python-based data processing and analysis platform designed to transform raw CSV datasets into structured, validated, and useful information.

It supports data ingestion, quality validation, transformation, SQLite storage, statistical analysis, visualization, and report generation through a command-line interface.

## Features

- **CSV ingestion:** Import CSV datasets with structural validation.
- **Data quality:** Detect missing values, duplicates, invalid numbers, and rule violations.
- **Data transformation:** Normalize columns, clean text, handle missing values, convert numeric fields, and standardize dates.
- **Database storage:** Store datasets and records in SQLite.
- **Analytics:** Calculate grouped statistics, time trends, outliers, and correlations.
- **Visualization:** Generate trend and grouped-data charts.
- **Reporting:** Generate Markdown and HTML analysis reports.
- **Contractor reporting:** Summarize project budgets, actual expenses, budget variances, labor hours, material costs, and project statuses in standalone HTML or Markdown reports.
- **Command-line interface:** Manage datasets and execute analysis through terminal commands.
- **Logging:** Record application activity and command failures.
- **Configuration:** Load and save customizable JSON settings.

## Technology Stack

- Python
- SQLite
- CSV and JSON
- Matplotlib
- Argparse
- Logging
- Pytest

## Installation

Clone the repository:

```bash
git clone https://github.com/GVN8R/DataForge.git
cd DataForge
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the project:

```bash
pip install -e .
```

Install development dependencies:

```bash
pip install pytest
```

## Quick Start

Check the installed version:

```bash
dataforge version
```

Import a dataset:

```bash
dataforge import data/sample_weather.csv
```

List imported datasets:

```bash
dataforge list
```

View a dataset:

```bash
dataforge show 1
```

Analyze a dataset:

```bash
dataforge analyze 1 --group-column region --numeric-column temperature --date-column date --correlation-column precipitation
```

Generate a Markdown report:

```bash
dataforge report 1 --group-column region --numeric-column temperature --date-column date
```

Generate an HTML report:

```bash
dataforge html-report 1 --group-column region --numeric-column temperature --date-column date
```

Use `dataforge --help` to explore available commands.

## Contractor Operations Reports

The repository includes a synthetic contractor dataset for demonstrating project cost reporting. Import it:

```bash
dataforge import data/sample_contractor_projects.csv
```

Generate a standalone HTML report (the default):

```bash
dataforge contractor-report 2
```

Generate a Markdown report instead:

```bash
dataforge contractor-report 2 --format markdown
```

Replace `2` with the dataset ID printed by the import command. You can also choose an output path with `--output`.

The contractor report requires these columns: `project_name`, `status`, `estimated_budget`, `actual_expenses`, `labor_hours`, and `material_cost`. It validates numeric values and reports estimated budgets, actual expenses, budget variance, labor hours, material costs, and project status counts.

Budget variance is calculated as actual expenses minus estimated budget. A positive value means spending is above the estimate. This report does not calculate profit; profit requires revenue and complete cost information.

## Configuration

DataForge supports JSON configuration files.

Default configuration:

```json
{
    "database_path": "dataforge.db",
    "report_directory": "reports",
    "log_file": "logs/dataforge.log"
}
```

Configuration files can be loaded and saved through the configuration module.

## Project Structure

```text
DataForge/
├── data/
├── reports/
├── src/
│   └── dataforge/
│       ├── ingestion.py
│       ├── rules.py
│       ├── validation.py
│       ├── transformation.py
│       ├── export.py
│       ├── pipeline.py
│       ├── database.py
│       ├── analytics.py
│       ├── reporting.py
│       ├── visualization.py
│       ├── cli.py
│       ├── logging_config.py
│       └── config.py
├── tests/
├── main.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Testing

Run the complete test suite:

```bash
pytest
```

The project includes tests for ingestion, validation, transformation, database operations, analytics, reporting, visualization, CLI behavior, logging, and configuration.

## Design Goals

DataForge emphasizes:

- Modular architecture
- Reusable functions
- Input validation
- Reliable database operations
- Error handling
- Automated testing
- Clear command-line workflows

## Current Limitations

- SQLite is used for local storage.
- The command-line interface is the primary user interface.
- Configuration loading and saving are implemented, but configuration is not yet integrated into every CLI operation.
- The platform is designed for local data processing rather than distributed workloads.

## Future Improvements

Potential future development includes:

- Integrating configuration settings throughout the CLI.
- Supporting additional data formats.
- Improving analytical capabilities.
- Adding automated data-quality comparisons.
- Expanding documentation and test coverage.

## License

Choose and add an appropriate open-source license before distributing the project.
