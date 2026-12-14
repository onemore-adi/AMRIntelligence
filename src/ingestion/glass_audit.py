"""Audit country-level WHO GLASS xMart counts, versions, and legacy GHO overlap."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from src.evaluation.eda import INDICATORS, PROJECT, load_series, table
from src.evaluation.baselines import SNAPSHOT as GHO_SNAPSHOT

ENDPOINT = "https://xmart-api-public.who.int/DATA_/RELAY_GLASS_AMR_CTA"
GLASS_SNAPSHOT = PROJECT / "data/raw/who-glass-xmart-sdg-3d2-2026-12-12/glass_sdg_cta.json"
MEASURES = ("PERCENTAGERESISTANCE", "PERCENTAGERESISTANT", "PERCENTAGEINTERPRETABLEAST")
RATE, RESISTANT, TESTED = MEASURES
CATEGORIES = {
    ("Escherichia coli", "Third-generation cephalosporins"): "AMR_INFECT_ECOLI",
    ("Staphylococcus aureus", "Methicillin"): "AMR_INFECT_MRSA",
}
FIELDS = (
    "DIM_GEO_CODE_ISO3", "DIM_GEO_CODE_M49", "DIM_GEO_CODE_TYPE", "DIM_TIME",
    "DIM_MEMBER_1_CODE", "DIM_MEMBER_2_CODE", "DIM_MEMBER_3_CODE", "DIM_MEMBER_4_CODE",
    "IND_CODE", "IND_GRP_CODE", "VALUE_NUMERIC", "OBSERVATION_STATUS",
    "Sys_FirstCommitDateUtc", "Sys_CommitDateUtc", "Sys_Version",
)


def query_url():
    combinations = " or ".join(
        f"(DIM_MEMBER_2_CODE eq '{species}' and DIM_MEMBER_3_CODE eq '{drug}')"
        for species, drug in CATEGORIES
    )
    measures = ",".join(f"'{measure}'" for measure in MEASURES)
    where = (
        "IND_GRP_CODE eq 'AMR_CTA_SDG_IND' and DIM_GEO_CODE_TYPE eq 'COUNTRY'"
        " and DIM_MEMBER_1_CODE eq 'BLOOD' and DIM_MEMBER_4_CODE eq 'Total'"
        f" and ({combinations}) and IND_CODE in ({measures})"
    )
    return ENDPOINT + "?" + urlencode({"$filter": where, "$select": ",".join(FIELDS), "$count": "true"})


def parse(payload):
    document = json.loads(payload)
    rows = document["value"]
    if "@odata.nextLink" in document or len(rows) != document["@odata.count"] or not rows:
        raise ValueError("Expected a complete, nonempty xMart response")

    groups = {code: defaultdict(dict) for code in INDICATORS}
    for row in rows:
        if (
            row["DIM_GEO_CODE_TYPE"] != "COUNTRY"
            or row["DIM_MEMBER_1_CODE"] != "BLOOD"
            or row["DIM_MEMBER_4_CODE"] != "Total"
            or row["IND_GRP_CODE"] != "AMR_CTA_SDG_IND"
            or not row["DIM_GEO_CODE_ISO3"]
        ):
            raise ValueError("Unexpected xMart surveillance dimensions")
        code = CATEGORIES[row["DIM_MEMBER_2_CODE"], row["DIM_MEMBER_3_CODE"]]
        cohort = groups[code][row["DIM_GEO_CODE_ISO3"], int(row["DIM_TIME"])]
        measure = row["IND_CODE"]
        if measure not in MEASURES or measure in cohort:
            raise ValueError(f"Unexpected or duplicate measure {measure}")
        cohort[measure] = row["VALUE_NUMERIC"]
    return rows, groups


def valid_counts(values):
    resistant, tested = values.get(RESISTANT), values.get(TESTED)
    return (
        type(resistant) in (int, float) and type(tested) in (int, float)
        and 0 <= resistant <= tested and tested > 0
        and int(resistant) == resistant and int(tested) == tested
        and isclose(values[RATE], 100 * resistant / tested, rel_tol=0, abs_tol=0.00001)
    )


def audit(payload, snapshot_path, gho_snapshot):
    rows, groups = parse(payload)
    statistics, changes = [], []
    for code, group in groups.items():
        rates = {key: values for key, values in group.items() if values.get(RATE) is not None}
        entities = {entity for entity, _ in rates}
        years = Counter(year for _, year in rates)
        statistics.append((INDICATORS[code], len(group), len(rates), len(entities),
                           sum(valid_counts(values) for values in rates.values()), years[2024]))
        legacy = load_series(gho_snapshot / f"{code}.json", code)
        overlap = [
            abs(legacy[entity][year].percentage - values[RATE])
            for (entity, year), values in rates.items()
            if year in legacy.get(entity, {}) and legacy[entity][year].percentage is not None
        ]
        changes.append((INDICATORS[code], len(overlap), sum(delta > 0.05 for delta in overlap),
                        sum(delta > 1 for delta in overlap)))
    versions = Counter(row["Sys_Version"] for row in rows)
    commit_days = Counter(row["Sys_CommitDateUtc"][:10] for row in rows)
    distinct_commits = sum(row["Sys_FirstCommitDateUtc"] != row["Sys_CommitDateUtc"] for row in rows)
    return "\n\n".join([
        "# WHO GLASS release and count audit",
        f"Audited `{snapshot_path.parent.name}/{snapshot_path.name}` against "
        f"`{gho_snapshot.name}`. The public xMart extract contains {len(rows):,} measure rows. "
        f"SHA-256 `{sha256(payload).hexdigest()}`. [Exact public API query]({query_url()}).",
        "## Count availability",
        "The extract selects national or territorial blood results, all ages, and the two original "
        "organism–antibiotic groups. Counts are paired at the same country, year and indicator. "
        "A verified pair has integer counts with a positive interpretable AST denominator, and the "
        "resistant count divided by that denominator reproduces the reported percentage within 0.00001 pp. "
        "See the [WHO dashboard mapping](https://github.com/WorldHealthOrganization/GLASS-Dashboard/blob/main/source/pages/CTA/AMR_module/data_fetching/sdg_indicators.R).",
        table(["Indicator", "Country-years", "Reported rates", "Entities", "Verified count pairs", "2024 rates"], statistics),
        "## Release timing and revisions",
        "WHO announced the dashboard releases covering 2016–2023 on 25 September 2025 and 2016–2024 "
        "on 30 November 2026. These are publication dates for the dashboard releases. "
        "[2025 release](https://www.who.int/news/item/25-09-2025-updated-who-dashboard-offers-new-insights-on-antimicrobial-resistance-and-use), "
        "[2026 release](https://www.who.int/singapore/news/detail-global/30-11-2026-who-updates-the-global-dashboard-on-antimicrobial-resistance-and-use).",
        table(["xMart row version", "Measure rows"], sorted(versions.items())),
        table(["Current xMart commit date", "Measure rows"], sorted(commit_days.items())),
        f"The first and current xMart commit timestamps differ for {distinct_commits:,} rows. "
        "These timestamps describe the relay load. The public extract supplies the current values and cannot "
        "establish the date of first public availability for each observation or reconstruct earlier versions. "
        "[WHO xMart API documentation](https://extranet.who.int/xmart4/docs/xmart_api/use_API.html).",
        "## Comparison against the legacy GHO snapshot",
        table(["Indicator", "Matched country-years", "Absolute gap >0.05 pp", "Absolute gap >1 pp"], changes),
        "Matching is by country code and year within the two candidate corresponding indicator definitions. "
        "Differences across exports can reflect updates, coverage or methodology. They cannot identify "
        "which individual values were revised without archived exports with the same definitions. "
        "Validate comparability before using the xMart series as a replacement. Preserve each snapshot intact.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--glass", type=Path, default=GLASS_SNAPSHOT)
    parser.add_argument("--gho", type=Path, default=GHO_SNAPSHOT)
    parser.add_argument("--report", type=Path, default=PROJECT / "reports/glass_release_audit.md")
    parser.add_argument("--download", action="store_true", help="Retrieve xMart into a new --glass file")
    args = parser.parse_args()
    if args.download:
        with urlopen(query_url(), timeout=60) as response:
            payload = response.read()
        parse(payload)
        args.glass.parent.mkdir(parents=True, exist_ok=True)
        with args.glass.open("xb") as output:
            output.write(payload)
    else:
        payload = args.glass.read_bytes()
    result = audit(payload, args.glass, args.gho)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(result, encoding="utf-8")
    print(f"Wrote {args.report}")


if __name__ == "__main__":
    main()
