# Water Quality Checker — St. Lawrence River Basin

A Python script that screens Government of Canada long-term water quality
monitoring data against drinking water safety guidelines, flagging any
reading that falls outside the acceptable range for pH, turbidity, lead,
or nitrate/nitrite.

## Data source
Environment and Climate Change Canada's national long-term water quality
monitoring dataset, covering the St. Lawrence River Basin from 2000 to
present.
https://data-donnees.az.ec.gc.ca

## Methodology
Each row in the source CSV records a single measurement of a given
`VARIABLE` at a given site and date. The script matches recognized
variable names (e.g. `PH (FIELD)`, `TURBIDITY`, `LEAD TOTAL RECOVERABLE`,
`NITRATE AND NITRITE (AS N)`) against a set of safe-range limits and flags
any value falling outside that range.

Thresholds are based on Health Canada's *Guidelines for Canadian Drinking
Water Quality* [1], with pH and turbidity operating within typical
treatment/aesthetic ranges commonly applied in drinking water screening:

| Parameter | Acceptable range | Basis |
|---|---|---|
| pH | 6.5 – 8.5 | Typical operational/aesthetic screening range |
| Turbidity | 0 – 4.0 NTU | Operational guidance (turbidity impairs disinfection effectiveness) |
| Lead (total/dissolved) | 0 – 5.0 µg/L | Health Canada MAC for total lead = 0.005 mg/L (5 µg/L) [2] |
| Nitrate/Nitrite (as N) | 0 – 10.0 mg/L | Health Canada MAC for nitrate |

Rows with missing or non-numeric values are skipped and counted separately
rather than treated as violations or silently dropped.

## What it does
1. Loads the source CSV.
2. Checks every recognized parameter reading against its safe range.
3. Groups violations by parameter and reports:
   - total violation count
   - the single worst reading (largest deviation from the limit) per
     parameter, with site and date
   - the top 5 highest readings per parameter
4. Reports total rows checked and rows skipped due to missing/invalid data.

## Example findings
Running this script against the full St. Lawrence Basin dataset
(170,000+ records, 41 monitoring sites, 2000–present) surfaced 1,700+
turbidity exceedances and a single lead reading of 46 µg/L at a Quebec
site — over 9x the Health Canada guideline of 5 µg/L.

## Usage
```
python3 water_quality_checker.py <path-to-csv>
```
If no path is given, it defaults to
`Water-Qual-Eau-St-Lawrence-St-Laurent-2000-present.csv` in the same
directory. No external dependencies — uses only the Python standard
library (`csv`, `collections`).

## Limitations
- Thresholds are applied uniformly across all sites and dates; Health
  Canada guidelines allow some parameters (e.g. pH) a wider acceptable
  range in the distribution system than the aesthetic/operational range
  used here, so pH flags in particular should be read as a conservative
  screening result rather than a strict guideline violation.
- A single-point exceedance (e.g. the 46 µg/L lead reading) indicates a
  site- or sample-specific issue and should be treated as a flag for
  follow-up sampling, not evidence of a basin-wide trend.

## References
[1] Health Canada. *Guidelines for Canadian Drinking Water Quality —
Summary Table.*
https://www.canada.ca/en/health-canada/services/environmental-workplace-health/reports-publications/water-quality/guidelines-canadian-drinking-water-quality-summary-table.html

[2] Health Canada. *Guidelines for Canadian Drinking Water Quality:
Guideline Technical Document — Lead.*
https://www.canada.ca/en/health-canada/services/publications/healthy-living/guidelines-canadian-drinking-water-quality-guideline-technical-document-lead.html
