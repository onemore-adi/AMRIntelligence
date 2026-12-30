# AMR Observatory dashboard demo

A five-minute walkthrough for a research or class presentation. Use the exported HTML in a browser, or open `http://127.0.0.1:8050/` while `python3 -m api.dashboard` is running. The offline export works without Wi-Fi. Start on **Explorer** with the *E. coli* indicator and **India · IND** selected.

| Time | Action | What to say |
| --- | --- | --- |
| 0:00–0:45 | Open **Explorer**. Point to the green annual dots and the gold 2024 forecast and interval. | “We use earlier national surveillance reports to forecast next year's reported resistance percentage. The table shows how many tests and resistant results contributed to each percentage.” |
| 0:45–1:30 | Read the three cards. Point out **63 of 71** and the **90% target**. | “In the saved 2024 test, the E. coli interval covered 63 of 71 scored reports. That is 88.7%. The four-year history rule qualified 71 of the 104 country or area reports.” |
| 1:30–2:15 | Change **Indicator** to **MRSA** and **Country or area** to **Bangladesh · BGD**. Point to 2016, 2017, and the first later observed zero. | “2016 has a missing entry. In 2017, the archive has zero usable tests and no rate. A later observed zero has a positive test count. These are three different cases, and the chart breaks across missing rates.” |
| 2:15–3:20 | Open **Evaluation**. Read the 2024 MRSA row, then scroll to **Actual reporting gaps and recency**. | “The original MRSA benchmark covered 60 of 70 outcomes. In earlier data, where the latest MRSA report was missing, the smooth interval covered 8 of 11 cases and the forecast missed by 18.46 percentage points on average. The tested recency adjustment made some intervals wider and covered the same cases.” |
| 3:20–4:25 | Scroll to **2025 cross-release check**. Compare pooled and smooth rows. Switch back to *E. coli* if time permits. | “We applied the GLASS models to a later European EARS-Net release. Smooth intervals covered 22 of 22 E. coli and 21 of 22 MRSA outcomes while narrowing the intervals. EARS-Net also includes cerebrospinal fluid isolates, and reporting systems can overlap. This is a European cross-release check.” |
| 4:25–5:00 | Open **Methods & downloads**. Select **2024 benchmark report** or **Scientific validation**. | “The original benchmark, source definitions, and limitations are downloadable. The forecasts are retrospective because the archives lack a release history for each observation.” |

## Preflight

- Open the demo and confirm **India · IND**, **88.7%**, and **5.58 pp** on the first screen.
- Confirm the MRSA **Evaluation** table shows **60 / 70** and that the external smooth-volume row shows **21 / 22**.
- Use **Download series** to verify the browser saves a CSV. If presenting on a shared computer, rely on the visible table so the recording includes the source counts.
- Keep the HTML file ready in a browser tab and the talk track open on another screen.

## Answers to likely questions

**Does the interval have a 90% chance of being right for any country?** The model was calibrated to a 90% target. Observed coverage is measured on particular cohorts, and coverage was lower for some reporting histories.

**Why keep 2024 separately?** It was the reserved test of the original choices. Later modelling experiments used earlier GLASS folds, with EARS-Net 2025 as a distinct external check.

**Can this guide patient treatment?** The input and outcome are annual country or area summaries from routine surveillance. Patient-level and real-time applications require other data and validation.
