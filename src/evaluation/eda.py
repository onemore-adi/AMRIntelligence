"""Generate a coverage and forecasting-feasibility report from WHO GHO JSON."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path
from statistics import median


PROJECT = Path(__file__).resolve().parents[2]
INDICATORS = {
    "AMR_INFECT_ECOLI": "Third-generation cephalosporin-resistant E. coli",
    "AMR_INFECT_MRSA": "MRSA",
}


@dataclass(frozen=True)
class Observation:
    region: str
    percentage: float | None
    region_code: str | None
    source_updated_at: str | None


def load_series(path, indicator):
    payload = json.loads(path.read_text(encoding="utf-8"))
    if "@odata.nextLink" in payload:
        raise ValueError(f"{path.name}: download all pages before running the audit")

    series = defaultdict(dict)
    for row in payload["value"]:
        country = row["SpatialDim"]
        year = row["TimeDim"]
        percentage = row["NumericValue"]
        if (
            row["IndicatorCode"] != indicator
            or row["SpatialDimType"] != "COUNTRY"
            or row["TimeDimType"] != "YEAR"
            or not country
            or type(year) is not int
        ):
            raise ValueError(f"{path.name}: invalid indicator or country-year key")
        if year in series[country]:
            raise ValueError(f"{path.name}: duplicate country-year {country}/{year}")
        if percentage is not None and (
            type(percentage) not in (int, float)
            or not math.isfinite(percentage)
            or not 0 <= percentage <= 100
        ):
            raise ValueError(f"{path.name}: invalid percentage for {country}/{year}")
        series[country][year] = Observation(
            row.get("ParentLocation") or "Unspecified",
            percentage,
            row.get("ParentLocationCode"),
            row.get("Date"),
        )
    if not series:
        raise ValueError(f"{path.name}: no observations")
    return series


def available(series):
    """Exclude records with missing percentages while keeping the raw rows for counts."""
    return {
        country: {year: obs for year, obs in observations.items() if obs.percentage is not None}
        for country, observations in series.items()
    }


def table(headers, rows):
    def render(row):
        return "| " + " | ".join(map(str, row)) + " |"

    return "\n".join([render(headers), render(["---"] * len(headers)), *map(render, rows)])


def report(snapshot_name, raw, first_year, last_year, holdout):
    series = {code: available(data) for code, data in raw.items()}
    years = range(first_year, last_year + 1)
    full_window = set(years)
    previous = holdout - 1
    multi_year_window = set(range(holdout - 4, holdout + 1))
    coverage = {}
    eligibility = {}
    for code, data in series.items():
        coverage[code] = {
            year: [observations[year] for observations in data.values() if year in observations]
            for year in years
        }
        eligible = {country for country, records in data.items() if {previous, holdout} <= records.keys()}
        four_year = {country for country in eligible if multi_year_window <= data[country].keys()}
        eligibility[code] = (eligible, four_year)

    label = {code: INDICATORS[code] for code in series}
    distinct = set().union(*(data.keys() for data in raw.values()))
    sections = [
        "# WHO GLASS-derived surveillance data audit",
        f"Snapshot `{snapshot_name}`. Scope covers country, territory or area reports for "
        f"{first_year}–{last_year} in WHO GHO's two SDG 3.d.2 bloodstream-infection indicators. "
        f"The input contains {len(distinct)} distinct reporting entities across both indicators. "
        "See [data provenance and input checksums](../data/README.md).",
        "## Coverage and missingness",
        table(
            ["Indicator", "Rows", "Entities", "Missing rates in reported rows", "Full annual history", "Internal gap ≥1 year"],
            (
                (
                    label[code],
                    sum(map(len, raw[code].values())),
                    len(data),
                    sum(obs.percentage is None for rows in raw[code].values() for obs in rows.values()),
                    sum(full_window <= records.keys() for records in data.values()),
                    sum(bool(records) and len(records) < max(records) - min(records) + 1 for records in data.values()),
                )
                for code, data in series.items()
            ),
        ),
        "An internal gap is a missing usable year between an entity's first and last usable reports. "
        "The annual counts below include only reported numeric percentages.",
        table(
            ["Year", *label.values()],
            ((year, *(len(coverage[code][year]) for code in series)) for year in years),
        ),
        f"## {holdout} holdout feasibility",
        f"One-year persistence needs usable observations in {previous} and {holdout}. "
        f"The longer-history diagnostic requires four consecutive training years "
        f"({holdout - 4}–{previous}) and a usable {holdout} target. Eligibility here reflects data coverage.",
        table(
            ["Indicator", f"{holdout} reporting entities", "Eligible for persistence", "Eligible with four training years"],
            (
                (label[code], len(coverage[code][holdout]), len(eligible), len(four_year))
                for code, (eligible, four_year) in eligibility.items()
            ),
        ),
    ]

    geography = defaultdict(lambda: [0] * (2 * len(series)))
    matched_rows = []
    for index, (code, data) in enumerate(series.items()):
        eligible, _ = eligibility[code]
        for country, records in data.items():
            if holdout in records:
                counts = geography[records[holdout].region]
                counts[2 * index] += country in eligible
                counts[2 * index + 1] += 1

        reported = [obs.percentage for obs in coverage[code][holdout]]
        changes = [data[c][holdout].percentage - data[c][previous].percentage for c in sorted(eligible)]
        matched_rows.append((
            label[code],
            f"{median(reported):.1f}" if reported else "—",
            f"{median(changes):+.1f}" if changes else "—",
            f"{median(map(abs, changes)):.1f}" if changes else "—",
        ))

    sections.extend([
        f"Regional coverage in {holdout} uses the WHO parent region on each target row. "
        "Each cell gives the number of eligible persistence series over the number of target reporters.",
        table(
            ["WHO region", *label.values()],
            ((region, *(f"{counts[i]}/{counts[i + 1]}" for i in range(0, len(counts), 2)))
             for region, counts in sorted(geography.items())),
        ),
        f"## Reported resistance in {holdout}",
        table(
            ["Indicator", "Target-year median (%)", "Median matched change (pp)", "Median absolute matched change (pp)"],
            matched_rows,
        ),
        f"Matched changes compare the same reporting entities in {previous} and {holdout}. "
        "Each entity has equal weight because the snapshot omits tested and resistant counts. "
        "These are surveillance summaries. They do not estimate global prevalence or establish a trend.",
        "## Interpretation for the first baseline",
        f"Use {holdout} as a provisional offline holdout and disclose which reporting entities meet each history requirement. "
        "Compare methods on identical target rows and show performance by region alongside sample counts. "
        "Use separate folds or sensitivity analyses for short and intermittent histories. "
        "Verify when inputs became available and whether values were revised before claiming a real-time forecasting evaluation.",
    ])
    return "\n\n".join(sections) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=PROJECT / "data/raw/who-gho-sdg-3d2-2026-12-12")
    parser.add_argument("--output", type=Path, default=PROJECT / "reports/eda.md")
    parser.add_argument("--holdout", type=int, help="Target year (default: latest year in either file)")
    args = parser.parse_args()

    raw = {
        code: load_series(args.snapshot / f"{code}.json", code)
        for code in INDICATORS
    }
    years = {year for data in raw.values() for rows in data.values() for year in rows}
    holdout = args.holdout if args.holdout is not None else max(years)
    if not min(years) < holdout <= max(years):
        parser.error(f"--holdout must be after {min(years)} and at or before {max(years)}")

    content = report(args.snapshot.name, raw, min(years), max(years), holdout)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
