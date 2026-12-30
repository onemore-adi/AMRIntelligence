"""Normalize the archived xMart SDG 3.d.2 extract without merging GHO values."""
from dataclasses import dataclass

from src.evaluation.baselines import write_csv
from src.evaluation.eda import Observation
from src.ingestion.glass_audit import CATEGORIES, RATE, RESISTANT, TESTED, parse, valid_counts


FIELDS = (
    "region", "year", "category", "tested", "resistant", "prevalence", "source",
    "quality_flag", "m49", "rate_relay_committed_at", "rate_relay_version",
)


@dataclass(frozen=True)
class Record:
    country: str
    year: int
    category: str
    percentage: float | None
    tested: int | None
    resistant: int | None
    flag: str
    m49: str | None
    rate_committed_at: str | None
    rate_version: int | None

    def csv_row(self, source):
        return (
            self.country, self.year, self.category, self.tested, self.resistant,
            None if self.percentage is None else self.percentage / 100,
            source, self.flag, self.m49, self.rate_committed_at, self.rate_version,
        )


def normalize(payload):
    source_rows, groups = parse(payload)
    metadata = {}
    rate_metadata = {}
    for row in source_rows:
        code = CATEGORIES[row["DIM_MEMBER_2_CODE"], row["DIM_MEMBER_3_CODE"]]
        key = code, row["DIM_GEO_CODE_ISO3"], int(row["DIM_TIME"])
        metadata[key] = row["DIM_GEO_CODE_M49"]
        if row["IND_CODE"] == RATE:
            rate_metadata[key] = row["Sys_CommitDateUtc"], row["Sys_Version"]

    records = []
    for code, group in groups.items():
        for (country, year), values in sorted(group.items()):
            key = code, country, year
            percentage = values.get(RATE)
            tested, resistant = values.get(TESTED), values.get(RESISTANT)
            if percentage is not None:
                if not valid_counts(values):
                    raise ValueError(f"Resistance percentage fails the source count check for {key}")
                flag = "verified_counts"
            elif tested == resistant == 0:
                flag = "zero_tested_no_rate"
            else:
                flag = "rate_unavailable"
            for count in (tested, resistant):
                if count is not None and (type(count) not in (int, float) or count < 0 or count % 1 != 0):
                    raise ValueError(f"Invalid count for {key}")
            if resistant is not None and tested is not None and resistant > tested:
                raise ValueError(f"Resistant count exceeds tested count for {key}")
            committed_at, version = rate_metadata.get(key, (None, None))
            records.append(Record(
                country, year, code, percentage,
                None if tested is None else int(tested), None if resistant is None else int(resistant),
                flag, metadata[key], committed_at, version,
            ))
    return records


def forecast_series(records):
    series = {}
    for row in records:
        by_country = series.setdefault(row.category, {})
        by_country.setdefault(row.country, {})[row.year] = Observation(
            "Unspecified", row.percentage, None, row.rate_committed_at
        )
    return series


def write_observations(path, records, snapshot):
    source = f"WHO GLASS xMart/{snapshot}"
    write_csv(path, FIELDS, (row.csv_row(source) for row in records))
