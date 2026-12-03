from dataforge.ingestion import read_csv
from dataforge.rules import WEATHER_RULES
from dataforge.validation import (
    generate_full_quality_report,
    format_quality_report
)


def main():
    records = read_csv("data/sample_weather.csv")

    report = generate_full_quality_report(records, WEATHER_RULES)

    print(format_quality_report(report))


if __name__ == "__main__":
    main()