# ============================================================
# Water Quality Checker — Government of Canada Format
# ============================================================
# Works with the national long-term monitoring CSVs from:
# https://data-donnees.az.ec.gc.ca
# ============================================================

import csv
from collections import defaultdict

# ── STEP 1: Safe limits (Health Canada / WHO guidelines) ────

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


# ── STEP 2: Read the CSV ─────────────────────────────────────

def load_data(filename):
    """Read the Government of Canada water quality CSV."""
    rows = []
    with open(filename, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


# ── STEP 3: Check each row ───────────────────────────────────

def check_readings(rows):
    """
    Go through every row. If the variable has a safe limit defined,
    check whether the value exceeds it. Collect all violations.
    """
    violations = []
    skipped = 0

    for row in rows:
        variable = row["VARIABLE"].strip().upper()

        if variable not in SAFE_LIMITS:
            continue  # we don't have a limit for this parameter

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
                "site":      row["SITE_NO"].strip(),
                "date":      row["DATE_TIME_HEURE"][:10],
                "parameter": limits["label"],
                "value":     value,
                "unit":      limits["unit"],
                "direction": direction,
                "limit":     limit_hit,
            })

    return violations, skipped


# ── STEP 4: Print the report ─────────────────────────────────

def print_report(violations, total_rows, skipped):
    print()
    print("=" * 65)
    print("  ST. LAWRENCE RIVER BASIN — WATER QUALITY SAFETY REPORT")
    print("=" * 65)

    if not violations:
        print("\n  ✅ No violations found across all checked parameters.")
        return

    # Group violations by parameter for a clean summary
    by_param = defaultdict(list)
    for v in violations:
        by_param[v["parameter"]].append(v)

    print(f"\n  {len(violations)} violation(s) found across "
          f"{len(by_param)} parameter(s).\n")

    for param, viols in by_param.items():
        worst = max(viols, key=lambda x: abs(x["value"] - x["limit"]))
        print(f"  ── {param} ─────────────────────────────")
        print(f"     Violations : {len(viols)}")
        print(f"     Limit      : {viols[0]['limit']} {viols[0]['unit']}")
        print(f"     Worst value: {worst['value']} {worst['unit']} "
              f"[{worst['direction']}] at {worst['site']} on {worst['date']}")

        # Show top 5 worst
        top5 = sorted(viols, key=lambda x: x["value"], reverse=True)[:5]
        print(f"     Top {min(5,len(viols))} readings above limit:")
        for v in top5:
            print(f"       • {v['site']}  {v['date']}  "
                  f"{v['value']:>8.2f} {v['unit']}  [{v['direction']}]")
        print()

    print("=" * 65)
    print(f"  Rows checked : {total_rows:,}")
    print(f"  Rows skipped : {skipped} (missing or non-numeric values)")
    print("=" * 65)
    print()


# ── STEP 5: Run ──────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    # Accept a file path as a command-line argument, or use the default name
    filename = sys.argv[1] if len(sys.argv) > 1 else "Water-Qual-Eau-St-Lawrence-St-Laurent-2000-present.csv"

    print(f"Loading '{filename}' ...")
    rows = load_data(filename)
    print(f"Found {len(rows):,} rows.\n")
    print("Checking against safe limits ...")

    violations, skipped = check_readings(rows)
    print_report(violations, len(rows), skipped)
