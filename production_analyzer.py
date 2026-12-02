
import math
import json
import os
import csv


def validate_production(production):
    if isinstance(production, bool):
        return False
    if not isinstance(production, (int, float)):
        return False
    if not math.isfinite(production):
        return False
    if production < 0:
        return False
    return True


def register_well(wells, well_name, production_data):
    if not isinstance(well_name, str):
        return False

    well_name = well_name.strip()

    if not well_name:
        return False
    if not isinstance(production_data, list):
        return False
    if not production_data:
        return False
    if not all(validate_production(x) for x in production_data):
        return False

    for existing_name in wells:
        if existing_name.casefold() == well_name.casefold():
            return False

    wells[well_name] = production_data.copy()
    return True


def calculate_total_production(data):
    return sum(data)


def calculate_average_production(data):
    return sum(data) / len(data) if data else 0


def calculate_maximum_production(data):
    return max(data) if data else 0


def calculate_minimum_production(data):
    return min(data) if data else 0


def retrieve_well(wells, well_name):
    if not isinstance(well_name, str):
        return None

    for name, data in wells.items():
        if name.casefold() == well_name.strip().casefold():
            return data

    return None


def count_production_records(wells, well_name):
    data = retrieve_well(wells, well_name)
    return len(data) if data is not None else 0


def calculate_overall_total(wells):
    return sum(sum(data) for data in wells.values())


def calculate_overall_average(wells):
    values = [x for data in wells.values() for x in data]
    return sum(values) / len(values) if values else 0


def find_highest_producing_well(wells):
    valid = {name: data for name, data in wells.items() if data}
    if not valid:
        return None
    return max(valid, key=lambda name: max(valid[name]))


def find_lowest_producing_well(wells):
    valid = {name: data for name, data in wells.items() if data}
    if not valid:
        return None
    return min(valid, key=lambda name: min(valid[name]))


def save_production_data(wells, filename):
    with open(filename, "w") as file:
        json.dump(wells, file, indent=4)
    return True


def load_production_data(filename):
    if not os.path.exists(filename):
        return {}

    try:
        with open(filename, "r") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def export_production_to_csv(wells, filename):
    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Well Name", "Day", "Production (barrels)"])

        for name, data in wells.items():
            for day, production in enumerate(data, start=1):
                writer.writerow([name, day, production])

    return True


def generate_production_summary(well_name, data):
    if not data:
        return f"Well: {well_name}\nNo production data."

    total = calculate_total_production(data)
    average = calculate_average_production(data)
    maximum = calculate_maximum_production(data)
    minimum = calculate_minimum_production(data)

    max_day = data.index(maximum) + 1
    min_day = data.index(minimum) + 1

    return (
        f"Production Summary: {well_name}\n"
        f"Total Production: {total} barrels\n"
        f"Average Production: {average:.2f} barrels/day\n"
        f"Maximum Production: {maximum} (Day {max_day})\n"
        f"Minimum Production: {minimum} (Day {min_day})"
    )
