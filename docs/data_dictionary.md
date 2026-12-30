# Draft data dictionary

The proposed table has one row per reporting geography, year and surveillance category. This mapping applies to the initial WHO GHO snapshot.

| Field | Type | Source and handling |
| --- | --- | --- |
| `region` | string | `SpatialDim`, the reporting country, territory or area code for `SpatialDimType = COUNTRY`. |
| `year` | integer | `TimeDim`, the reporting year when `TimeDimType = YEAR`. |
| `category` | string | `IndicatorCode`. Keep the two indicators distinct. |
| `tested` | nullable integer | The snapshot omits the count. Store null. |
| `resistant` | nullable integer | The snapshot omits the count. Store null. |
| `prevalence` | nullable float | `NumericValue` divided by 100. Preserve the source percentage and precision in the raw snapshot. |
| `source` | string | WHO GHO, indicator code, and retrieval snapshot identifier. |
| `quality_flag` | string | Record count availability and any comparability issues found during scientific review. |

Keep `ParentLocationCode` available for geographical grouping and `Date` as source update metadata. The reporting year and the source update date serve different purposes. Represent absent observations as missing.

## Count-backed WHO GLASS xMart snapshot

`tested` maps to `PERCENTAGEINTERPRETABLEAST` and `resistant` maps to `PERCENTAGERESISTANT`. The pipeline checks that the counts reproduce `PERCENTAGERESISTANCE` before storing the reported rate as a 0–1 proportion. A zero tested count paired with an absent rate is retained with the `zero_tested_no_rate` flag and blank prevalence. Absent entity-year records are left absent. The additional fields are the M49 geography code, the rate row's relay commit timestamp, and the rate row's relay version. These relay fields describe the source load and are distinct from the reporting year and public release date. [Count source and provenance](../reports/glass_release_audit.md).
