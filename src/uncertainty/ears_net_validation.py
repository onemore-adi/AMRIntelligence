"""Evaluate frozen GLASS models on the 2025 EARS-Net invasive-isolate release."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re
from statistics import fmean, median
from subprocess import check_output

from src.evaluation.baselines import HISTORY_YEARS, evaluate, write_csv
from src.evaluation.eda import INDICATORS, PROJECT, table
from src.ingestion.glass_audit import GLASS_SNAPSHOT
from src.ingestion.xmart import Record, forecast_series, normalize
from src.models.statistical import MODELS
from src.uncertainty.reporting_gaps import (
    METHODS, Assessment, fit_fold, natural_forecasts,
)
from src.uncertainty.sensitivity import Bounds, prepare, summaries

PDF = PROJECT / "data/raw/ecdc-ears-net-2025/countries.pdf"
RELEASE = "https://www.ecdc.europa.eu/en/publications-data/antimicrobial-resistance-eueea-ears-net-annual-epidemiological-report-2025"
YEAR = 2025
ISO = dict(zip(
    ("Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland",
     "France", "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Italy", "Latvia", "Liechtenstein",
     "Lithuania", "Luxembourg", "Malta", "Netherlands", "Norway", "Poland", "Portugal", "Romania",
     "Slovakia", "Slovenia", "Spain", "Sweden"),
    "AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN ISL IRL ITA LVA LIE LTU LUX MLT NLD NOR POL PRT ROU SVK SVN ESP SWE".split(),
))
PERCENT_ROWS = {
    "AMR_INFECT_ECOLI": re.compile(r"^\s*Third-generation cephalosporin \(cefotaxime/ceftriaxone/ceftazidime\) resistance\s{2,}"),
    "AMR_INFECT_MRSA": re.compile(r"^\s*Staphylococcus aureus\s+MRSAd?\s{2,}"),
}


@dataclass(frozen=True)
class ExternalRate:
    category: str
    country: str
    year: int
    tested: int | None
    percent: float | None
    pdf_page: int


def extract(text):
    seen = set()
    result = []
    for page_number, page in enumerate(text.split("\f"), 1):
        if not page.startswith("Total number of invasive isolates tested (n)"):
            continue
        country_match = re.search(r"weighted mean and trend, (.+?), 2021–2025", page)
        country = ISO[country_match[1]]
        if country in seen:
            raise ValueError(f"Duplicate EARS-Net country page for {country}")
        seen.add(country)
        lines = page.splitlines()
        for category, pattern in PERCENT_ROWS.items():
            # The E. coli row is the first cephalosporin row, before K. pneumoniae.
            line = next(candidate for candidate in lines if pattern.match(candidate))
            cells = re.split(r"\s{2,}", pattern.sub("", line).strip())[:10]
            if len(cells) != 10:
                raise ValueError(f"Expected five count-rate pairs on EARS-Net page {page_number}")
            for year, count, percent in zip(range(2021, 2026), cells[::2], cells[1::2]):
                n = None if count in ("NA", "ND") else int(count.replace(" ", ""))
                rate = None if percent in ("NA", "ND") else float(percent)
                if rate is not None and (not 0 <= rate <= 100 or n is None or n < 20):
                    raise ValueError(f"Invalid EARS-Net rate or count on page {page_number}")
                result.append(ExternalRate(category, country, year, n, rate, page_number))
    if seen != set(ISO.values()):
        raise ValueError("Could not extract all EARS-Net country tables")
    return result


def validate(glass, ears):
    observed, _, _, matched = prepare(glass)
    targets = [r for r in ears if r.year == YEAR and r.percent is not None]
    # Use the European percentages only as the final target. All predictors come from GLASS.
    records = [row for row in glass if row.year < YEAR] + [
        Record(row.country, YEAR, row.category, row.percent, None, None, "external_target", None, None, None)
        for row in targets
    ]
    combined = defaultdict(dict)
    for row in records:
        if row.percentage is not None:
            combined[row.category, row.country][row.year] = row
    full = defaultdict(list)
    for row in evaluate(forecast_series(records), (YEAR,)):
        if row.history_years >= HISTORY_YEARS:
            full[row.category, YEAR].append(row)

    predictions, diagnostics = [], []
    for category, label in INDICATORS.items():
        model, _, calibration, scale, base, smooth_radius = fit_fold(
            observed, matched, category, range(2020, 2023), 2023
        )
        assessed = natural_forecasts(combined, full, category, YEAR, model)
        for row in assessed:
            point = row.point
            factor = scale.factor(point.input_tested)
            radius = base.low if point.input_tested <= base.cutoff else base.high
            predictions.append(Assessment(
                category, YEAR, row.history, row.latest_rate, point, base.cutoff, factor,
                Bounds.around(point.prediction, base.pooled),
                Bounds.around(point.prediction, radius),
                Bounds.around(point.prediction, smooth_radius * factor),
            ))

        overlap_2024 = [
            abs(row.percent - combined[category, row.country][2024].percentage)
            for row in ears if row.category == category and row.year == 2024 and row.percent is not None
            and 2024 in combined[category, row.country]
        ]
        diagnostics.append((
            label, MODELS[model], sum(row.category == category for row in targets), len(assessed),
            sum(row.history == "Four consecutive years" for row in assessed), len(calibration),
            len(overlap_2024), f"{median(overlap_2024):.2f}",
        ))
    return predictions, diagnostics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, default=PDF)
    parser.add_argument("--glass", type=Path, default=GLASS_SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, default=PROJECT / "data/processed/ecdc-ears-net-2025")
    parser.add_argument("--report", type=Path, default=PROJECT / "reports/ears_net_2025_validation.md")
    args = parser.parse_args()

    ears = extract(check_output(["pdftotext", "-layout", str(args.pdf), "-"], text=True))
    predictions, diagnostics = validate(normalize(args.glass.read_bytes()), ears)
    write_csv(
        args.output_dir / "country_table_extract.csv",
        ("category", "country", "year", "tested", "reported_pct", "pdf_page"),
        ((r.category, r.country, r.year, r.tested, r.percent, r.pdf_page) for r in ears),
    )
    write_csv(
        args.output_dir / "external_predictions.csv",
        ("category", "country", "history", "latest_glass_year", "latest_glass_tested", "observed_ears_pct",
         "predicted_pct", *(f"{key}_{bound}_pct" for key in METHODS for bound in ("lower", "upper"))),
        ((r.category, r.point.country, r.history, r.point.input_year, r.point.input_tested,
          r.point.actual, r.point.prediction, *(value for method in METHODS
                                               for value in (getattr(r, method).lower, getattr(r, method).upper)))
         for r in predictions),
    )
    results = []
    for category, label in INDICATORS.items():
        rows = [row for row in predictions if row.category == category]
        for key, method in METHODS.items():
            results.append((label, method, f"{fmean(row.point.error for row in rows):.2f}", *summaries(rows, key)))

    report = "\n\n".join([
        "# 2025 EARS-Net external evaluation",
        "ECDC published the 2025 EARS-Net country annex on 18 November 2026. "
        f"The PDF SHA-256 is `{sha256(args.pdf.read_bytes()).hexdigest()}`. [ECDC report and annex]({RELEASE}).",
        "The point models, smooth volume exponents and interval radii were developed using GLASS 2020–2022 "
        "and calibrated using GLASS 2023. The latest GLASS values through 2024 supply forecast inputs. "
        "EARS-Net 2025 country percentages supply external outcomes. Matching is by ISO country code and "
        "organism–antibiotic category. The EARS-Net tested counts are retained as source metadata.",
        "The ECDC annex reports invasive-isolate percentages and includes cerebrospinal fluid specimens alongside blood. "
        "The GLASS extract is restricted to blood. The networks can cover some of the same national surveillance "
        "systems, and the 2024 overlap is included as a definition and coverage diagnostic. "
        "This is a retrospective cross-release European transfer check.",
        table(["Indicator", "Full-history point model", "2025 reported", "Scored", "Full GLASS history",
               "2023 calibration N", "2024 overlap", "Median 2024 absolute gap (pp)"], diagnostics),
        table(["Indicator", "Method", "MAE (pp)", "Coverage", "Mean width (pp)", "Mean interval score"], results),
        "The test sample consists of EU/EEA entities with both a published 2025 rate and GLASS history. "
        "Country percentages in the annex are rounded and percentages are suppressed below 20 tested isolates. "
        "These results assess external aggregate coverage and do not establish transportability to other regions.",
    ]) + "\n"
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report, encoding="utf-8")
    print(f"Wrote {len(predictions)} external targets and {args.report}")


if __name__ == "__main__":
    main()
