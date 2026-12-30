"use strict";

const $ = id => document.getElementById(id);
const years = Array.from({ length: 9 }, (_, index) => 2016 + index);
const number = new Intl.NumberFormat("en");
const regionNames = new Intl.DisplayNames(["en"], { type: "region" });
const countryCodes = new Map(
  ("AFG:AF ARE:AE ARG:AR AUS:AU AUT:AT BEL:BE BEN:BJ BFA:BF BGD:BD BHR:BH BIH:BA BRA:BR BRN:BN BTN:BT " +
   "CAN:CA CHE:CH CIV:CI CMR:CM COD:CD COL:CO CYP:CY CZE:CZ DEU:DE DJI:DJ DNK:DK DZA:DZ EGY:EG EST:EE " +
   "ETH:ET FIN:FI FRA:FR GAB:GA GBR:GB GEO:GE GHA:GH GIN:GN GRC:GR HKG:HK HRV:HR IDN:ID IND:IN IRL:IE " +
   "IRN:IR IRQ:IQ ISL:IS ITA:IT JOR:JO JPN:JP KEN:KE KHM:KH KOR:KR KWT:KW LAO:LA LBN:LB LBR:LR LBY:LY " +
   "LKA:LK LTU:LT LUX:LU LVA:LV MAR:MA MDA:MD MDG:MG MDV:MV MKD:MK MLI:ML MLT:MT MMR:MM MOZ:MZ MUS:MU " +
   "MWI:MW MYS:MY NAM:NA NGA:NG NLD:NL NOR:NO NPL:NP OMN:OM PAK:PK PER:PE PHL:PH PNG:PG POL:PL PSE:PS " +
   "QAT:QA RUS:RU RWA:RW SAU:SA SDN:SD SEN:SN SGP:SG SLE:SL SOM:SO SWE:SE SWZ:SZ SYR:SY THA:TH TLS:TL " +
   "TTO:TT TUN:TN TUR:TR TZA:TZ UGA:UG UKR:UA VNM:VN XKX:XK YEM:YE ZAF:ZA ZMB:ZM ZWE:ZW")
    .split(" ").map(pair => pair.split(":"))
);

let data;
let chartState;
const percent = value => value.toFixed(1) + "%";
const points = value => value.toFixed(2) + " pp";
const coverage = stats => percent(100 * stats.covered / stats.n);
const countryName = code => countryCodes.has(code) ? regionNames.of(countryCodes.get(code)) : code;
const category = () => data.categories[$("indicator").value];
const activePage = () => ["explorer", "evaluation", "methods"].includes(location.hash.slice(1))
  ? location.hash.slice(1) : "explorer";

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function renderTable(id, headings, rows) {
  const wrap = element("div", undefined, "table-wrap");
  const table = element("table");
  const header = table.createTHead().insertRow();
  for (const label of headings) {
    const cell = element("th", label);
    cell.scope = "col";
    header.append(cell);
  }
  const body = table.createTBody();
  for (const row of rows) {
    const line = body.insertRow();
    for (const cell of row) line.append(element("td", cell));
  }
  wrap.append(table);
  $(id).replaceChildren(wrap);
  return body;
}

function fillCountries() {
  const select = $("country");
  const previous = select.value || "IND";
  const codes = Object.keys(category().observations)
    .sort((a, b) => countryName(a).localeCompare(countryName(b)));
  select.replaceChildren(...codes.map(code => new Option(countryName(code) + " · " + code, code)));
  select.value = codes.includes(previous) ? previous : codes[0];
}

function primaryModel(section) {
  return Object.keys(section.benchmark).find(model => model !== "persistence") || "persistence";
}

function series(section, country) {
  const observations = new Map(section.observations[country].map(row => [row.year, row]));
  return years.map(year => observations.get(year) || { year, rate: null, tested: null, resistant: null });
}

function reporters(section) {
  return Object.values(section.observations).filter(
    rows => rows.some(row => row.year === data.benchmarkYear && row.rate !== null)
  ).length;
}

function metric(label, value, detail, below = false) {
  const item = element("div", undefined, "metric");
  item.append(element("div", label, "metric-label"), element("strong", value, "metric-value" + (below ? " below" : "")),
    element("small", detail));
  return item;
}

function renderExplorer() {
  const section = category();
  const model = primaryModel(section);
  const benchmark = section.benchmark[model];
  const code = $("country").value;
  const observations = series(section, code);
  const holdout = observations.at(-1);
  const forecast = benchmark.countries[code];

  $("headline-metrics").replaceChildren(
    metric("2024 measured coverage", coverage(benchmark), benchmark.covered + " of " + benchmark.n + " outcomes · 90% target",
      benchmark.covered / benchmark.n < 0.9),
    metric("2024 mean absolute error", points(benchmark.mae), data.models[model]),
    metric("2024 matched cohort", benchmark.n + " / " + reporters(section), "Scored targets / reported rates")
  );
  $("chart-title").textContent = countryName(code) + " · " + code;
  $("chart-indicator").textContent = section.label;
  $("chart-status").textContent = forecast ? "2024 benchmark available" : "No saved 2024 forecast";
  $("chart-status").classList.toggle("unavailable", !forecast);
  $("chart-description").textContent = forecast
    ? "2024 observed " + percent(holdout.rate) + " · forecast " + percent(forecast.predicted_pct)
      + " (" + percent(forecast.lower_pct) + "–" + percent(forecast.upper_pct) + "). "
      + (forecast.covered ? "The interval covered the observation." : "The observation fell outside the interval.")
    : holdout.rate === null
      ? "The selected series has no usable 2024 rate. Missing years appear as gaps."
      : "A 2024 rate is available. The saved benchmark requires four consecutive prior reports.";
  const body = renderTable("reporting-table", ["Year", "Tested", "Resistant", "Rate"], observations.map(row => [
    row.year, row.tested === null ? "—" : number.format(row.tested),
    row.resistant === null ? "—" : number.format(row.resistant),
    row.rate === null ? (row.tested === 0 ? "No rate" : "Missing") : percent(row.rate)
  ]));
  observations.forEach((row, index) => {
    if (row.rate === null) body.rows[index].lastChild.classList.add("missing");
    if (row.year === data.benchmarkYear) body.rows[index].classList.add("holdout-row");
  });
  const stale = section.gaps.find(row => row.history === "Latest year missing").volume;
  $("gap-note").textContent = "In the 2022–2023 checks, when the latest report was missing, mean absolute error was "
    + points(stale.mae) + " and smooth intervals covered " + stale.covered + " of " + stale.n + " outcomes.";
  chartState = { observations, forecast };
  drawChart();
}

function drawChart() {
  const canvas = $("trend");
  if (!chartState || canvas.offsetWidth === 0) return;
  const { observations, forecast } = chartState;
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  const inset = { left: 42, right: 25, top: 16, bottom: 35 };
  const plotWidth = width - inset.left - inset.right;
  const plotHeight = height - inset.top - inset.bottom;
  const maximum = Math.max(0, ...observations.map(row => row.rate ?? 0), forecast?.upper_pct ?? 0);
  const yMax = Math.min(100, Math.max(20, Math.ceil(maximum / 20) * 20));
  const x = index => inset.left + index * plotWidth / (observations.length - 1);
  const y = value => inset.top + plotHeight * (1 - value / yMax);
  ctx.font = '11px -apple-system, "Segoe UI", sans-serif';
  ctx.textBaseline = "middle";

  for (let index = 0; index <= 4; index++) {
    const value = index * yMax / 4;
    ctx.beginPath();
    ctx.moveTo(inset.left, y(value));
    ctx.lineTo(width - inset.right, y(value));
    ctx.strokeStyle = "#dce8e3";
    ctx.stroke();
    ctx.fillStyle = "#506764";
    ctx.textAlign = "right";
    ctx.fillText(value + "%", inset.left - 7, y(value));
  }

  const lastIndex = observations.length - 1;
  if (forecast) {
    const center = x(lastIndex);
    const upper = y(forecast.upper_pct), lower = y(forecast.lower_pct);
    ctx.fillStyle = "#f8e3bf";
    ctx.fillRect(center - 9, upper, 18, Math.max(1, lower - upper));
    ctx.strokeStyle = "#ae6921";
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.moveTo(center, upper);
    ctx.lineTo(center, lower);
    ctx.moveTo(center - 6, upper);
    ctx.lineTo(center + 6, upper);
    ctx.moveTo(center - 6, lower);
    ctx.lineTo(center + 6, lower);
    ctx.stroke();
  }

  observations.forEach((row, index) => {
    if (row.rate !== null && index > 0 && observations[index - 1].rate !== null) {
      ctx.strokeStyle = "#08776d";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(x(index - 1), y(observations[index - 1].rate));
      ctx.lineTo(x(index), y(row.rate));
      ctx.stroke();
    }
  });
  observations.forEach((row, index) => {
    if (row.rate !== null) {
      ctx.beginPath();
      ctx.arc(x(index), y(row.rate), 3.5, 0, 2 * Math.PI);
      ctx.fillStyle = "#08776d";
      ctx.fill();
      ctx.lineWidth = 1.3;
      ctx.strokeStyle = "#fff";
      ctx.stroke();
    }
    if (width > 520 || index % 2 === 0) {
      ctx.fillStyle = index === lastIndex ? "#263e38" : "#506764";
      ctx.textAlign = "center";
      ctx.fillText(row.year, x(index), height - 16);
    }
  });
  if (forecast) {
    const dx = x(lastIndex) + 10, dy = y(forecast.predicted_pct);
    ctx.beginPath();
    ctx.moveTo(dx, dy - 4.5);
    ctx.lineTo(dx + 4.5, dy);
    ctx.lineTo(dx, dy + 4.5);
    ctx.lineTo(dx - 4.5, dy);
    ctx.closePath();
    ctx.fillStyle = "#a96014";
    ctx.fill();
  }
}

function renderRegions() {
  const rows = category().regional;
  const model = $("regional-model").value;
  renderTable("region-table", ["WHO region", "Targets", data.models[model] + " MAE", "Persistence MAE"],
    rows.map(row => [row.region, row.n, points(row.scores[model]), points(row.scores.persistence)]));
}

function renderEvaluation() {
  const section = category(), primary = primaryModel(section);
  $("evaluation-cohort").textContent = section.label + " · " + reporters(section)
    + " numeric 2024 rates. Scoring requires four consecutive prior reports.";
  renderTable("benchmark-table", ["Model", "Targets", "MAE", "Covered", "Coverage", "Mean width"],
    Object.entries(section.benchmark).map(([model, stats]) => [
      data.models[model] + (model === primary ? " (selected)" : ""), stats.n, points(stats.mae),
      stats.covered + " / " + stats.n, coverage(stats), points(stats.width)
    ]));
  renderTable("gap-table", ["Reporting history", "Targets", "MAE", "Smooth volume coverage",
    "Volume + recency coverage", "Mean width, volume → recency"],
    section.gaps.map(row => [row.history, row.volume.n, points(row.volume.mae),
      coverage(row.volume), coverage(row.recency), row.volume.width.toFixed(2) + " → " + points(row.recency.width)]));
  renderTable("external-table", ["Interval method", "Targets", "MAE", "Covered", "Coverage", "Mean width"],
    section.external.map(row => [row.method === "pooled" ? "Pooled" : "Smooth volume", row.n,
      points(row.mae), row.covered + " / " + row.n, coverage(row), points(row.width)]));
  renderTable("comparison-table", ["Model", ...section.comparisons.map(row => row.design + " MAE (n=" + row.n + ")")],
    Object.entries(data.models).map(([key, label]) =>
      [label, ...section.comparisons.map(row => points(row.scores[key]))]));
  renderRegions();
}

function download(name, contents, mime) {
  const url = URL.createObjectURL(new Blob([contents], { type: mime }));
  const link = element("a");
  link.href = url;
  link.download = name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 3000);
}

function downloadSeries() {
  const section = category(), country = $("country").value;
  const forecast = section.benchmark[primaryModel(section)].countries[country];
  const csv = ["indicator,country,year,tested,resistant,reported_pct,benchmark_forecast_pct,lower_pct,upper_pct"];
  for (const row of series(section, country)) {
    const interval = row.year === data.benchmarkYear && forecast
      ? [forecast.predicted_pct, forecast.lower_pct, forecast.upper_pct] : ["", "", ""];
    csv.push([$("indicator").value, country, row.year, row.tested, row.resistant, row.rate, ...interval].join(","));
  }
  download(country + "-surveillance.csv", csv.join("\n") + "\n", "text/csv;charset=utf-8");
}

function render() {
  const page = activePage();
  for (const section of document.querySelectorAll(".page")) section.hidden = section.id !== page;
  for (const link of document.querySelectorAll("[data-page]")) {
    if (link.dataset.page === page) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  $("country-field").hidden = page !== "explorer";
  $("download-series").hidden = page !== "explorer";
  $("indicator").closest("label").hidden = page === "methods";
  $("indicator").closest(".toolbar").hidden = page === "methods";
  if (page === "explorer") renderExplorer();
  if (page === "evaluation") renderEvaluation();
}

async function start() {
  try {
    const embedded = $("dashboard-data");
    if (embedded) data = JSON.parse(embedded.textContent);
    else {
      const response = await fetch("/api/dashboard");
      if (!response.ok) throw new Error("Dashboard data unavailable");
      data = await response.json();
    }
    $("indicator").replaceChildren(...Object.entries(data.categories).map(([code, value]) => new Option(value.label, code)));
    $("regional-model").replaceChildren(...Object.entries(data.models).map(([key, label]) => new Option(label, key)));
    $("regional-model").value = "ridge_change";
    for (const item of data.documents) {
      const button = element("button", item.title, "button");
      button.type = "button";
      const icon = element("span", "↓");
      icon.setAttribute("aria-hidden", "true");
      button.append(icon);
      button.addEventListener("click", () => download(item.name, item.text, "text/markdown;charset=utf-8"));
      $("report-downloads").append(button);
    }
    $("indicator").addEventListener("change", () => { fillCountries(); render(); });
    $("country").addEventListener("change", renderExplorer);
    $("regional-model").addEventListener("change", renderRegions);
    $("download-series").addEventListener("click", downloadSeries);
    window.addEventListener("hashchange", render);
    new ResizeObserver(drawChart).observe($("trend"));
    fillCountries();
    $("dashboard").hidden = false;
    render();
    $("load-state").hidden = true;
  } catch (error) {
    $("load-state").textContent = "The dashboard could not load the archived results.";
    console.error(error);
  }
}

start();
