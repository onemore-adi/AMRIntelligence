"""Serve or export the AMR research dashboard using the saved study outputs."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from statistics import fmean

from src.evaluation.eda import INDICATORS, PROJECT
from src.evaluation.pooled import ALL_MODELS
from src.uncertainty.reporting_gaps import HISTORY_TYPES

FRONTEND = PROJECT / "frontend"
DATA = PROJECT / "data/processed"
GLASS = DATA / "who-glass-xmart-sdg-3d2-2026-12-12"
GHO = DATA / "who-gho-sdg-3d2-2026-12-12"
EARS = DATA / "ecdc-ears-net-2025"
BENCHMARK = {
    PROJECT / "reports/forecast_intervals.md":
        "db639e61def917ab354f3ffbed23e586c790307fcbc4aec4cae03d9d144fd5c7",
    GLASS / "forecast_intervals_2024.csv":
        "8a9c8122aa44f0b50c48680241813b5c6ad8482d5aab3ed229242dba16e4b8de",
}
DOCUMENTS = {
    "Scientific validation": "docs/scientific_validation.md",
    "Literature review": "docs/literature/forecasting_review.md",
    "Research manuscript draft": "docs/research_manuscript.md",
    "Dashboard demo script": "docs/dashboard_demo.md",
    "2024 benchmark report": "reports/forecast_intervals.md",
    "Legacy model benchmarks": "reports/pooled_forecasts.md",
    "Actual reporting gaps": "reports/actual_reporting_gaps.md",
    "Recency adjustment": "reports/recency_intervals.md",
    "2025 external evaluation": "reports/ears_net_2025_validation.md",
    "Source and count audit": "reports/glass_release_audit.md",
}


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def optional_number(value, convert=float):
    return None if value == "" else convert(value)


def interval_metrics(rows, truth, point, bounds):
    lower, upper = bounds
    errors, width, covered = [], [], 0
    for row in rows:
        actual, predicted = float(row[truth]), float(row[point])
        lo, hi = float(row[lower]), float(row[upper])
        errors.append(abs(actual - predicted))
        covered += lo <= actual <= hi
        width.append(hi - lo)
    return dict(n=len(rows), covered=covered, mae=fmean(errors), width=fmean(width))


def heldout_scores(rows):
    return {
        key: fmean(abs(float(row[key]) - float(row["observed_pct"])) for row in rows)
        for key in ALL_MODELS
    }


def payload():
    for path, digest in BENCHMARK.items():
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"The archived 2024 benchmark changed: {path.name}")

    data = {
        code: dict(label=label, observations=defaultdict(list), benchmark={}, regional=[],
                   comparisons=[], external=[], gaps=[])
        for code, label in INDICATORS.items()
    }
    for row in read_csv(GLASS / "observations.csv"):
        rate = optional_number(row["prevalence"])
        data[row["category"]]["observations"][row["region"]].append(dict(
            year=int(row["year"]), rate=None if rate is None else 100 * rate,
            tested=optional_number(row["tested"], int),
            resistant=optional_number(row["resistant"], int), quality=row["quality_flag"],
        ))

    benchmark = defaultdict(list)
    for row in read_csv(GLASS / "forecast_intervals_2024.csv"):
        benchmark[row["category"], row["model"]].append(row)

    for (code, model), rows in benchmark.items():
        data[code]["benchmark"][model] = {
            **interval_metrics(rows, "observed_pct", "predicted_pct", ("lower_pct", "upper_pct")),
            "countries": {
                row["entity"]: {
                    key: float(row[key]) for key in ("predicted_pct", "lower_pct", "upper_pct")
                } | {"covered": row["covered"] == "True"}
                for row in rows
            },
        }

    for filename, design in (("pooled_time_predictions.csv", "Chronological"),
                             ("pooled_who_region_predictions.csv", "Held-out region")):
        groups, regional = defaultdict(list), defaultdict(list)
        for row in read_csv(GHO / filename):
            if row["target_year"] == "2023":
                code = row["indicator"]
                groups[code].append(row)
                regional[code, row["who_region"]].append(row)
        for code, rows in groups.items():
            data[code]["comparisons"].append(dict(design=design, n=len(rows), scores=heldout_scores(rows)))
        if design == "Held-out region":
            for (code, region), rows in sorted(regional.items()):
                data[code]["regional"].append(dict(region=region, n=len(rows), scores=heldout_scores(rows)))

    gaps = defaultdict(list)
    for row in read_csv(GLASS / "recency_interval_predictions.csv"):
        gaps[row["category"], row["history"]].append(row)
    for code in data:
        for history in HISTORY_TYPES:
            rows = gaps[code, history]
            if rows:
                data[code]["gaps"].append(dict(
                    history=history, volume=interval_metrics(
                        rows, "observed_pct", "predicted_pct", ("volume_lower_pct", "volume_upper_pct")
                    ), recency=interval_metrics(
                        rows, "observed_pct", "predicted_pct", ("recency_lower_pct", "recency_upper_pct")
                    ),
                ))

    tests = defaultdict(list)
    for row in read_csv(EARS / "external_predictions.csv"):
        tests[row["category"]].append(row)
    for code, rows in tests.items():
        for method in ("pooled", "smooth"):
            data[code]["external"].append(dict(
                method=method, **interval_metrics(
                    rows, "observed_ears_pct", "predicted_pct",
                    (f"{method}_lower_pct", f"{method}_upper_pct"),
                ),
            ))

    return dict(
        categories=data, models=ALL_MODELS, benchmarkYear=2024,
        documents=[
            dict(title=title, name=Path(path).name, text=(PROJECT / path).read_text(encoding="utf-8"))
            for title, path in DOCUMENTS.items()
        ],
    )


def json_text(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")


def export_html(path, data):
    html = (FRONTEND / "index.html").read_text(encoding="utf-8")
    html = html.replace(
        '<link rel="stylesheet" href="styles.css">',
        "<style>" + (FRONTEND / "styles.css").read_text(encoding="utf-8") + "</style>",
    ).replace(
        '<script defer src="app.js"></script>',
        '<script type="application/json" id="dashboard-data">' + json_text(data) + "</script>"
        "<script>" + (FRONTEND / "app.js").read_text(encoding="utf-8") + "</script>",
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def serve(port, data):
    routes = {
        "/": ("text/html", (FRONTEND / "index.html").read_bytes()),
        "/styles.css": ("text/css", (FRONTEND / "styles.css").read_bytes()),
        "/app.js": ("text/javascript", (FRONTEND / "app.js").read_bytes()),
        "/api/dashboard": ("application/json", json_text(data).encode()),
    }

    class DashboardHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            route = routes.get(self.path.split("?", 1)[0])
            if route is None:
                self.send_error(404)
                return
            content_type, body = route
            self.send_response(200)
            self.send_header("Content-Type", f"{content_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", port), DashboardHandler) as server:
        print(f"Dashboard at http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8050)
    parser.add_argument("--export", type=Path, help="Write a self-contained, offline HTML dashboard")
    args = parser.parse_args()
    data = payload()
    if args.export is not None:
        export_html(args.export, data)
        print(f"Wrote {args.export}")
    else:
        serve(args.port, data)


if __name__ == "__main__":
    main()
