# WHO GLASS release and count audit

Audited `who-glass-xmart-sdg-3d2-2026-12-12/glass_sdg_cta.json` against `who-gho-sdg-3d2-2026-12-12`. The public xMart extract contains 3,989 measure rows. SHA-256 `fc8b4177c7c68060de3fcee8af282cdf0da6eefc29066a8b21211ae68b2bde48`. [Exact public API query](https://xmart-api-public.who.int/DATA_/RELAY_GLASS_AMR_CTA?%24filter=IND_GRP_CODE+eq+%27AMR_CTA_SDG_IND%27+and+DIM_GEO_CODE_TYPE+eq+%27COUNTRY%27+and+DIM_MEMBER_1_CODE+eq+%27BLOOD%27+and+DIM_MEMBER_4_CODE+eq+%27Total%27+and+%28%28DIM_MEMBER_2_CODE+eq+%27Escherichia+coli%27+and+DIM_MEMBER_3_CODE+eq+%27Third-generation+cephalosporins%27%29+or+%28DIM_MEMBER_2_CODE+eq+%27Staphylococcus+aureus%27+and+DIM_MEMBER_3_CODE+eq+%27Methicillin%27%29%29+and+IND_CODE+in+%28%27PERCENTAGERESISTANCE%27%2C%27PERCENTAGERESISTANT%27%2C%27PERCENTAGEINTERPRETABLEAST%27%29&%24select=DIM_GEO_CODE_ISO3%2CDIM_GEO_CODE_M49%2CDIM_GEO_CODE_TYPE%2CDIM_TIME%2CDIM_MEMBER_1_CODE%2CDIM_MEMBER_2_CODE%2CDIM_MEMBER_3_CODE%2CDIM_MEMBER_4_CODE%2CIND_CODE%2CIND_GRP_CODE%2CVALUE_NUMERIC%2COBSERVATION_STATUS%2CSys_FirstCommitDateUtc%2CSys_CommitDateUtc%2CSys_Version&%24count=true).

## Count availability

The extract selects national or territorial blood results, all ages, and the two original organism–antibiotic groups. Counts are paired at the same country, year and indicator. A verified pair has integer counts with a positive interpretable AST denominator, and the resistant count divided by that denominator reproduces the reported percentage within 0.00001 pp. See the [WHO dashboard mapping](https://github.com/WorldHealthOrganization/GLASS-Dashboard/blob/main/source/pages/CTA/AMR_module/data_fetching/sdg_indicators.R).

| Indicator | Country-years | Reported rates | Entities | Verified count pairs | 2024 rates |
| --- | --- | --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 670 | 670 | 108 | 670 | 104 |
| MRSA | 660 | 659 | 109 | 659 | 103 |

## Release timing and revisions

WHO announced the dashboard releases covering 2016–2023 on 25 September 2025 and 2016–2024 on 30 November 2026. These are publication dates for the dashboard releases. [2025 release](https://www.who.int/news/item/25-09-2025-updated-who-dashboard-offers-new-insights-on-antimicrobial-resistance-and-use), [2026 release](https://www.who.int/singapore/news/detail-global/30-11-2026-who-updates-the-global-dashboard-on-antimicrobial-resistance-and-use).

| xMart row version | Measure rows |
| --- | --- |
| 1 | 3989 |

| Current xMart commit date | Measure rows |
| --- | --- |
| 2026-11-30 | 3989 |

The first and current xMart commit timestamps differ for 0 rows. These timestamps describe the relay load. The public extract supplies the current values and cannot establish the date of first public availability for each observation or reconstruct earlier versions. [WHO xMart API documentation](https://extranet.who.int/xmart4/docs/xmart_api/use_API.html).

## Comparison against the legacy GHO snapshot

| Indicator | Matched country-years | Absolute gap >0.05 pp | Absolute gap >1 pp |
| --- | --- | --- | --- |
| Third-generation cephalosporin-resistant E. coli | 503 | 110 | 57 |
| MRSA | 496 | 41 | 22 |

Matching is by country code and year within the two candidate corresponding indicator definitions. Differences across exports can reflect updates, coverage or methodology. They cannot identify which individual values were revised without archived exports with the same definitions. Validate comparability before using the xMart series as a replacement. Preserve each snapshot intact.
