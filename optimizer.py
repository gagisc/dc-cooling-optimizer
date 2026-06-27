import argparse
import json
from pathlib import Path

from actions import (
    suggest_airflow_rebalance,
    suggest_consolidation,
    suggest_hotspot_action,
    suggest_setpoint_adjustment,
)


def load_csv(path):
    import pandas as pd

    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def summarize(df):
    # Latest per rack/metric
    latest = df.sort_values("timestamp").groupby(["rack_id", "metric"]).last().reset_index()
    power_rows = latest[latest["metric"] == "power"]
    temp_rows = latest[latest["metric"] == "temperature"]

    rack_power = {
        row["rack_id"]: row["value"] for _, row in power_rows.iterrows()
    }
    rack_temp = {
        row["rack_id"]: row["value"] for _, row in temp_rows.iterrows()
    }

    # Aisle-level grouping (e.g., rack-a01 -> aisle-a)
    def aisle_of(rack_id):
        if "-" in rack_id:
            prefix = rack_id.split("-")[0]
            return prefix if len(prefix) == 1 else prefix[0]
        return rack_id[0]

    aisle_temp = {}
    for rack_id, temp in rack_temp.items():
        aisle = aisle_of(rack_id)
        aisle_temp.setdefault(aisle, []).append(temp)
    aisle_temp = {a: sum(t) / len(t) for a, t in aisle_temp.items()}

    avg_power = sum(rack_power.values()) / len(rack_power) if rack_power else 0
    total_power = sum(rack_power.values())

    return {
        "rack_power": rack_power,
        "rack_temp": rack_temp,
        "aisle_temp": aisle_temp,
        "avg_power": avg_power,
        "total_power": total_power,
    }


def generate_recommendations(summary):
    actions = []
    a = suggest_setpoint_adjustment(summary["aisle_temp"])
    if a:
        actions.append(a)
    a = suggest_consolidation(summary["rack_power"], summary["avg_power"])
    if a:
        actions.append(a)
    a = suggest_hotspot_action(summary["rack_temp"])
    if a:
        actions.append(a)
    a = suggest_airflow_rebalance(summary["aisle_temp"])
    if a:
        actions.append(a)
    return actions


def optimize(input_path, output_path=None):
    df = load_csv(input_path)
    summary = summarize(df)
    recommendations = generate_recommendations(summary)
    report = {
        "summary": summary,
        "recommendations": recommendations,
    }
    if output_path:
        with open(output_path, "w") as f:
            json.dump(report, f, indent=2)
        print(f"Report saved to {output_path}")
    print(f"Total power: {summary['total_power']}W")
    print(f"Average rack power: {summary['avg_power']:.1f}W")
    print(f"Recommendations: {len(recommendations)}")
    for rec in recommendations:
        print(f"  [{rec['severity']}] {rec['message']}")
        print(f"      -> {rec['suggestion']}")
    return report


def main():
    parser = argparse.ArgumentParser(description="Data center cooling optimizer")
    parser.add_argument("--input", default="sample_data.csv", help="CSV input file")
    parser.add_argument("--output", default="report.json", help="JSON output file")
    args = parser.parse_args()
    optimize(args.input, args.output)


if __name__ == "__main__":
    main()
