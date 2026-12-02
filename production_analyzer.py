
import math
import json
import os
import csv
import shutil
import tempfile


class CorruptedDataError(ValueError):
    """Raised when a saved production file exists but cannot be trusted."""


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


RANKING_METHODS = {
    "average": calculate_average_production,   # mean daily rate (default)
    "total": calculate_total_production,       # cumulative production
    "peak": calculate_maximum_production,      # best single day
}


def _pick_well(wells, by, chooser):
    if by not in RANKING_METHODS:
        raise ValueError(
            f"Unknown ranking method {by!r}. "
            f"Choose from: {', '.join(RANKING_METHODS)}"
        )

    measure = RANKING_METHODS[by]
    valid = {name: data for name, data in wells.items() if data}
    if not valid:
        return None

    return chooser(valid, key=lambda name: measure(valid[name]))


def find_highest_producing_well(wells, by="average"):
    """Well with the highest average daily production (or by='total'/'peak')."""
    return _pick_well(wells, by, max)


def find_lowest_producing_well(wells, by="average"):
    """Well with the lowest average daily production (or by='total'/'peak')."""
    return _pick_well(wells, by, min)


def check_wells_data(wells):
    """Raise ValueError (with the reason) if the wells dictionary is not valid."""
    if not isinstance(wells, dict):
        raise ValueError("Production data must be a dictionary of well name -> list.")

    seen = set()
    for name, data in wells.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Invalid well name: {name!r}")

        key = name.strip().casefold()
        if key in seen:
            raise ValueError(f"Duplicate well name (ignoring case): {name!r}")
        seen.add(key)

        if not isinstance(data, list) or not data:
            raise ValueError(f"Well {name!r} needs a non-empty list of values.")

        for position, value in enumerate(data, start=1):
            if not validate_production(value):
                raise ValueError(
                    f"Well {name!r}, record {position}: "
                    f"invalid production value {value!r}"
                )


def save_production_data(wells, filename):
    """Validate, then write safely: temp file first, then replace the old file."""
    check_wells_data(wells)

    directory = os.path.dirname(os.path.abspath(filename))
    handle, temp_path = tempfile.mkstemp(dir=directory, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump(wells, file, indent=4)
        os.replace(temp_path, filename)
    except BaseException:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise
    return True


def _backup_path(filename):
    candidate = filename + ".corrupt"
    counter = 1
    while os.path.exists(candidate):
        counter += 1
        candidate = f"{filename}.corrupt{counter}"
    return candidate


def load_production_data(filename):
    """Return the saved wells, {} if there is no file yet.

    A damaged or invalid file is never silently replaced by {}: a backup copy
    is kept and CorruptedDataError is raised so the problem is visible.
    """
    if not os.path.exists(filename):
        return {}

    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
        check_wells_data(data)
    except ValueError as error:   # includes JSONDecodeError and UnicodeDecodeError
        backup = _backup_path(filename)
        shutil.copy2(filename, backup)
        raise CorruptedDataError(
            f"{filename} could not be trusted ({error}). "
            f"A copy was saved as {backup}; the original was left untouched."
        ) from error

    return data


def export_production_to_csv(wells, filename):
    with open(filename, "w", newline="", encoding="utf-8") as file:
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
