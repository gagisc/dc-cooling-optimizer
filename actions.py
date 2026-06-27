def suggest_setpoint_adjustment(aisle_temp, safe_max=27.0, current_setpoint=22.0):
    max_temp = max(aisle_temp.values()) if aisle_temp else 0
    headroom = safe_max - max_temp
    if headroom > 2.0:
        new_setpoint = round(current_setpoint + min(headroom - 1.0, 2.0), 1)
        return {
            "type": "raise_setpoint",
            "severity": "opportunity",
            "message": f"Aisle temperatures are {round(headroom, 1)}C below safe max",
            "new_setpoint_c": new_setpoint,
            "savings_estimate_kw": round(0.05 * (new_setpoint - current_setpoint), 2),
            "suggestion": f"Raise cold-aisle setpoint to {new_setpoint}C to save cooling energy",
        }
    return None


def suggest_consolidation(rack_power, avg_power, threshold_ratio=0.4):
    underutilized = [r for r, p in rack_power.items() if p < avg_power * threshold_ratio]
    if len(underutilized) >= 2:
        return {
            "type": "consolidate_workloads",
            "severity": "opportunity",
            "message": f"Racks {', '.join(underutilized)} are below {int(threshold_ratio * 100)}% of average load",
            "suggestion": "Consolidate workloads to free up entire racks and power down unused equipment",
        }
    return None


def suggest_hotspot_action(rack_temp, safe_max=27.0):
    hot_racks = {r: t for r, t in rack_temp.items() if t > safe_max}
    if hot_racks:
        hottest = max(hot_racks, key=hot_racks.get)
        return {
            "type": "hotspot_rebalance",
            "severity": "warning",
            "message": f"Rack {hottest} is at {hot_racks[hottest]}C, above safe max {safe_max}C",
            "suggestion": "Check airflow, blanking panels, and fan status; consider moving workload to a cooler rack",
        }
    return None


def suggest_airflow_rebalance(aisle_temp, imbalance_threshold=2.0):
    if len(aisle_temp) < 2:
        return None
    temps = list(aisle_temp.values())
    diff = max(temps) - min(temps)
    if diff > imbalance_threshold:
        coolest = min(aisle_temp, key=aisle_temp.get)
        hottest = max(aisle_temp, key=aisle_temp.get)
        return {
            "type": "airflow_rebalance",
            "severity": "opportunity",
            "message": f"Temperature imbalance of {round(diff, 1)}C between aisles {coolest} and {hottest}",
            "suggestion": "Rebalance perforated tiles or fan speeds to even out aisle temperatures",
        }
    return None
