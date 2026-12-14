# Scientific validation notes

The starter snapshot reports proportions among tested bloodstream infections in participating surveillance systems. The proportions can depend on who gets cultured, which sites participate, and how laboratories classify susceptibility. Coverage varies across countries and years. [WHO SDG 3.d.2 methods](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5751).

## Checks before modelling

- Review case definitions, denominator definitions, testing standards, and breakpoint changes against the [WHO 2025 surveillance report](https://www.who.int/publications/i/item/9789240116337).
- Review the [GLASS release audit](../reports/glass_release_audit.md). The xMart export provides interpretable AST and resistant counts for the two indicators. Check cross-export comparability before switching the modelling source.
- Audit each country–indicator series for gaps, consecutive years, and reporting changes. Document inclusion criteria and the treatment of missing observations.
- Review release timing and revisions before choosing evaluation cutoffs so each forecast uses only information available at its forecast date.
