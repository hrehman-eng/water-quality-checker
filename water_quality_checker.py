# Water Quality Checker — Government of Canada Format
# Uses Government of Canada water quality data
# https://data-donnees.az.ec.gc.ca

import csv
from collections import defaultdict

# Safe limits (Health Canada / WHO guidelines) 

SAFE_LIMITS = {
    "PH (FIELD)": {
        "label": "pH", "min": 6.5, "max": 8.5, "unit": "pH"
    },
    "PH": {
        "label": "pH", "min": 6.5, "max": 8.5, "unit": "pH"
    },
    "TURBIDITY": {
        "label": "Turbidity", "min": 0, "max": 4.0, "unit": "NTU"
    },
    "LEAD TOTAL RECOVERABLE": {
        "label": "Lead (total)", "min": 0, "max": 5.0, "unit": "µg/L"
    },
    "LEAD DISSOLVED": {
        "label": "Lead (dissolved)", "min": 0, "max": 5.0, "unit": "µg/L"
    },
    "NITRATE AND NITRITE (AS N)": {
        "label": "Nitrate+Nitrite", "min": 0, "max": 10.0, "unit": "mg/L"
    },
    "DISSOLVED NITROGEN NITRATE": {
        "label": "Dissolved Nitrate", "min": 0, "max": 10.0, "unit": "mg/L N"
    },
}

# Only the parameters listed above will be checked.

# Read the CSV 

def load_data(filename):
    """Load the water quality data"""
    rows = []
    with open(filename, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


# Check each row 

def check_readings(rows):
    """Check each reading against the safe limits."""
    violations = []
    skipped = 0

    for row in rows:
        variable = row["VARIABLE"].strip().upper()

        if variable not in SAFE_LIMITS:
            continue  #Skip parameters we dont check

        raw_value = row["VALUE_VALEUR"].strip()
        if not raw_value:
            skipped += 1
            continue

        try:
            value = float(raw_value)
        except ValueError:
            skipped += 1
            continue

        limits = SAFE_LIMITS[variable]

        too_low  = value < limits["min"]
        too_high = value > limits["max"]

        if too_low or too_high:
            direction = "LOW" if too_low else "HIGH"
            limit_hit = limits["min"] if too_low else limits["max"]
            violations.append({
                "site":row["SITE_NO"].strip(),
                "date":row["DATE_TIME_HEURE"][:10],
                "parameter":limits["label"],
                "value":value,
                "unit":limits["unit"],
                "direction":direction,
                "limit":limit_hit,
            })

    return violations, skipped


# Print the results

def print_report(violations, total_rows, skipped):
    print()
    print("=" * 60)
    print("Water Quality Report")
    print("=" * 60)

    if not violations:
        print("\n  ✅ No violations found across all checked parameters.")
        return

    # Group violations by parameter 
    by_param = defaultdict(list)
    for v in violations:
        by_param[v["parameter"]].append(v)

    print(f"\n  {len(violations)} violation(s) found across {len(by_param)} parameter(s).\n")

    for param, viols in by_param.items():
        worst = max(viols, key=lambda x: abs(x["value"] - x["limit"]))
        print(f"  ── {param} ─────────────────────────────")
        print(f"     Violations : {len(viols)}")
        print(f"     Limit      : {viols[0]['limit']} {viols[0]['unit']}")
        print(f"     Worst value: {worst['value']} {worst['unit']} [{worst['direction']}] at {worst['site']} on {worst['date']}")

        # Print the highest readings
        top5 = sorted(viols, key=lambda x: x["value"], reverse=True)[:5]
        print(f"     Top {min(5,len(viols))} readings above limit:")
        for v in top5:
            print(f"       • {v['site']}  {v['date']}  {v['value']:>8.2f} {v['unit']}  [{v['direction']}]")
        print()

    print("=" * 65)
    print(f"  Rows checked : {total_rows:,}")
    print(f"  Rows skipped : {skipped} (missing or non-numeric values)")
    print("=" * 65)
    print()


# Run 

if __name__ == "__main__":
    import sys
    filename = sys.argv[1] if len(sys.argv) > 1 else "Water-Qual-Eau-St-Lawrence-St-Laurent-2000-present.csv"

    print(f"Loading {filename} ...")
    rows = load_data(filename)
    print(f"Found {len(rows):,} rows.\n")
    print("Checking water quality ...")

    violations, skipped = check_readings(rows)
    print_report(violations, len(rows), skipped)
