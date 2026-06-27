# DC Cooling Optimizer

A lightweight advisor that analyzes temperature and power data from a data center and suggests actionable cooling optimizations to reduce energy costs.

## What it does

- Reads historical temperature and power readings from CSV or SQLite
- Computes per-rack and aisle-level statistics
- Identifies hot spots, cold spots, and over/under-utilized racks
- Suggests concrete actions such as:
  - Raising cold-aisle setpoints where temperatures are safe
  - Consolidating workloads to free up underutilized racks
  - Rebalancing airflow between aisles
- Estimates potential savings in kW and cooling cost

## Why this reduces data center costs

- Cooling can be 30-50% of data center energy use
- Small setpoint adjustments can yield large savings without affecting safety
- Identifying stranded capacity lets you defer capital expansion

## Quick start

```bash
pip install -r requirements.txt
python optimizer.py --input sample_data.csv --output report.json
```

## Tests

```bash
python test.py
```

## CI/CD

This project includes a GitHub Actions workflow in `.github/workflows/ci.yml` that installs dependencies, runs the unit tests, and validates the optimizer output on every push and pull request.
