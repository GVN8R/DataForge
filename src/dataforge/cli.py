
import argparse
import logging

from dataforge.analytics import analyze_dataset
from dataforge.contractor import (
    analyze_contractor_projects,
    generate_contractor_html_report,
    generate_contractor_markdown_report,
)
from dataforge.database import (
    get_dataset,
    get_dataset_records,
    list_datasets,
    save_dataset,
)
from dataforge.ingestion import read_csv
from dataforge.logging_config import configure_logging
from dataforge.reporting import (
    generate_html_report_with_charts,
    generate_markdown_report,
    save_html_report,
    save_markdown_report,
)


def create_parser():
    parser = argparse.ArgumentParser(
        prog="dataforge",
        description="Public Data Intelligence Platform"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    subparsers.add_parser("version", help="Show application version")

    import_parser = subparsers.add_parser(
        "import",
        help="Import a CSV dataset"
    )
    import_parser.add_argument("file")
    import_parser.add_argument(
        "--database",
        default="dataforge.db"
    )

    list_parser = subparsers.add_parser(
        "list",
        help="List imported datasets"
    )
    list_parser.add_argument(
        "--database",
        default="dataforge.db"
    )

    show_parser = subparsers.add_parser(
        "show",
        help="Display a dataset"
    )
    show_parser.add_argument("dataset_id", type=int)
    show_parser.add_argument(
        "--database",
        default="dataforge.db"
    )

    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze a dataset"
    )
    analyze_parser.add_argument("dataset_id", type=int)
    analyze_parser.add_argument(
        "--database",
        default="dataforge.db"
    )
    analyze_parser.add_argument("--group-column")
    analyze_parser.add_argument("--numeric-column")
    analyze_parser.add_argument("--date-column")
    analyze_parser.add_argument("--correlation-column")

    for command, description in [
        ("report", "Generate a Markdown report"),
        ("html-report", "Generate an HTML report"),
    ]:
        report_parser = subparsers.add_parser(
            command,
            help=description
        )
        report_parser.add_argument("dataset_id", type=int)
        report_parser.add_argument(
            "--database",
            default="dataforge.db"
        )
        report_parser.add_argument(
            "--output",
            default=None
        )
        report_parser.add_argument("--group-column")
        report_parser.add_argument("--numeric-column")
        report_parser.add_argument("--date-column")
        report_parser.add_argument("--correlation-column")

    contractor_parser = subparsers.add_parser(
        "contractor-report",
        help="Generate a contractor project operations report"
    )
    contractor_parser.add_argument("dataset_id", type=int)
    contractor_parser.add_argument(
        "--database",
        default="dataforge.db"
    )
    contractor_parser.add_argument("--output", default=None)
    contractor_parser.add_argument(
        "--format",
        choices=("html", "markdown"),
        default="html"
    )

    return parser


def main():
    parser = create_parser()
    args = parser.parse_args()

    logger = configure_logging()
    logger.info("Executing command: %s", args.command)

    try:
        if args.command == "version":
            print("DataForge version 1.0.0")

        elif args.command == "import":
            records = read_csv(args.file)
            dataset_id = save_dataset(
                args.database,
                args.file,
                records
            )
            print(
                f"Imported dataset {dataset_id}: "
                f"{len(records)} records."
            )
            logger.info(
                "Imported dataset %s with %s records",
                dataset_id,
                len(records)
            )

        elif args.command == "list":
            datasets = list_datasets(args.database)

            if not datasets:
                print("No datasets found.")
            else:
                for dataset in datasets:
                    print(
                        f"ID: {dataset['id']} | "
                        f"Source: {dataset['source_file']} | "
                        f"Records: {dataset['record_count']}"
                    )

            logger.info("Listed %s datasets", len(datasets))

        elif args.command == "show":
            dataset = get_dataset(
                args.database,
                args.dataset_id
            )

            if dataset is None:
                raise ValueError(
                    f"Dataset {args.dataset_id} not found."
                )

            records = get_dataset_records(
                args.database,
                args.dataset_id
            )

            print(f"Dataset: {dataset['source_file']}")
            print(f"Records: {dataset['record_count']}")

            for record in records[:5]:
                print(record)

            logger.info(
                "Displayed dataset %s",
                args.dataset_id
            )

        elif args.command == "analyze":
            records = get_dataset_records(
                args.database,
                args.dataset_id
            )

            if not records:
                raise ValueError(
                    f"Dataset {args.dataset_id} is empty or not found."
                )

            analysis = analyze_dataset(
                records,
                group_column=args.group_column,
                numeric_column=args.numeric_column,
                date_column=args.date_column,
                correlation_column=args.correlation_column
            )

            print(analysis)
            logger.info(
                "Analyzed dataset %s",
                args.dataset_id
            )

        elif args.command in ("report", "html-report"):
            records = get_dataset_records(
                args.database,
                args.dataset_id
            )

            if not records:
                raise ValueError(
                    f"Dataset {args.dataset_id} is empty or not found."
                )

            analysis = analyze_dataset(
                records,
                group_column=args.group_column,
                numeric_column=args.numeric_column,
                date_column=args.date_column,
                correlation_column=args.correlation_column
            )

            if args.command == "report":
                content = generate_markdown_report(analysis)
                output = args.output or (
                    f"reports/dataset_{args.dataset_id}.md"
                )
                save_markdown_report(content, output)
            else:
                output = args.output or (
                    f"reports/dataset_{args.dataset_id}.html"
                )

                content = generate_html_report_with_charts(
                    analysis,
                    html_output_path=output
                )

                save_html_report(content, output)

            print(f"Report saved to {output}")
            logger.info(
                "Generated %s for dataset %s",
                args.command,
                args.dataset_id
            )

        elif args.command == "contractor-report":
            records = get_dataset_records(
                args.database,
                args.dataset_id
            )
            if not records:
                raise ValueError(
                    f"Dataset {args.dataset_id} is empty or not found."
                )

            analysis = analyze_contractor_projects(records)
            if args.format == "markdown":
                content = generate_contractor_markdown_report(analysis)
                output = args.output or (
                    f"reports/contractor_{args.dataset_id}.md"
                )
                save_markdown_report(content, output)
            else:
                content = generate_contractor_html_report(analysis)
                output = args.output or (
                    f"reports/contractor_{args.dataset_id}.html"
                )
                save_html_report(content, output)

            print(f"Contractor report saved to {output}")
            logger.info(
                "Generated contractor report for dataset %s",
                args.dataset_id
            )

    except Exception as error:
        logger.exception(
            "Command failed: %s",
            args.command
        )
        print(f"Error: {error}")
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
