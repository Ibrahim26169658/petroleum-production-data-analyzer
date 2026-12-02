
import unittest
import math
import os
import tempfile
import csv

from production_analyzer import (
    validate_production,
    register_well,
    calculate_total_production,
    calculate_average_production,
    calculate_maximum_production,
    calculate_minimum_production,
    retrieve_well,
    count_production_records,
    calculate_overall_total,
    calculate_overall_average,
    find_highest_producing_well,
    find_lowest_producing_well,
    save_production_data,
    load_production_data,
    export_production_to_csv,
    generate_production_summary,
    CorruptedDataError,
)


class TestProductionAnalyzer(unittest.TestCase):

    def setUp(self):
        self.wells = {
            "Taura-1": [800, 850, 900],
            "Kano-2": [600, 650, 700]
        }

    def test_valid_production(self):
        self.assertTrue(validate_production(850))

    def test_negative_production(self):
        self.assertFalse(validate_production(-500))

    def test_text_production(self):
        self.assertFalse(validate_production("invalid"))

    def test_boolean_production(self):
        self.assertFalse(validate_production(True))

    def test_nan_production(self):
        self.assertFalse(validate_production(math.nan))

    def test_infinite_production(self):
        self.assertFalse(validate_production(math.inf))

    def test_zero_production(self):
        self.assertTrue(validate_production(0))

    def test_total_production(self):
        self.assertEqual(
            calculate_total_production([800, 850, 900]), 2550
        )

    def test_average_production(self):
        self.assertEqual(
            calculate_average_production([800, 850, 900]), 850
        )

    def test_maximum_production(self):
        self.assertEqual(
            calculate_maximum_production([800, 850, 900]), 900
        )

    def test_minimum_production(self):
        self.assertEqual(
            calculate_minimum_production([800, 850, 900]), 800
        )

    def test_empty_average(self):
        self.assertEqual(calculate_average_production([]), 0)

    def test_empty_maximum(self):
        self.assertEqual(calculate_maximum_production([]), 0)

    def test_empty_minimum(self):
        self.assertEqual(calculate_minimum_production([]), 0)

    def test_register_valid_well(self):
        wells = {}
        self.assertTrue(register_well(wells, "Taura-1", [800, 850]))

    def test_reject_duplicate_case_insensitive(self):
        wells = {"Taura-1": [800, 850]}
        self.assertFalse(register_well(wells, "taura-1", [600, 700]))

    def test_reject_invalid_well_data(self):
        wells = {}
        self.assertFalse(register_well(wells, "Kano-2", [600, "invalid"]))

    def test_reject_empty_well_name(self):
        wells = {}
        self.assertFalse(register_well(wells, "   ", [800, 850]))

    def test_retrieve_well(self):
        self.assertEqual(
            retrieve_well(self.wells, "Taura-1"), [800, 850, 900]
        )

    def test_missing_well(self):
        self.assertIsNone(retrieve_well(self.wells, "Abuja-5"))

    def test_count_records(self):
        self.assertEqual(
            count_production_records(self.wells, "Taura-1"), 3
        )

    def test_overall_total(self):
        self.assertEqual(calculate_overall_total(self.wells), 4500)

    def test_overall_average(self):
        self.assertEqual(calculate_overall_average(self.wells), 750)

    def test_empty_overall_total(self):
        self.assertEqual(calculate_overall_total({}), 0)

    def test_empty_overall_average(self):
        self.assertEqual(calculate_overall_average({}), 0)

    def test_highest_producing_well(self):
        self.assertEqual(
            find_highest_producing_well(self.wells), "Taura-1"
        )

    def test_lowest_producing_well(self):
        self.assertEqual(
            find_lowest_producing_well(self.wells), "Kano-2"
        )

    def test_highest_well_empty_database(self):
        self.assertIsNone(find_highest_producing_well({}))

    def test_lowest_well_empty_database(self):
        self.assertIsNone(find_lowest_producing_well({}))

    def test_json_save_and_load(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "production.json")
            save_production_data(self.wells, filename)
            loaded = load_production_data(filename)
            self.assertEqual(loaded, self.wells)

    def test_missing_json_file(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "missing.json")
            self.assertEqual(load_production_data(filename), {})

    def test_csv_export(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "production.csv")
            export_production_to_csv(self.wells, filename)
            self.assertTrue(os.path.exists(filename))

    def test_production_summary(self):
        report = generate_production_summary(
            "Taura-1", [800, 850, 900]
        )
        self.assertIn("Total Production: 2550 barrels", report)
        self.assertIn("Maximum Production: 900 (Day 3)", report)


    # ---------- added after the Project 02 review ----------

    def test_decimal_values_supported(self):
        data = [450.5, 475.75, 500.25]
        self.assertTrue(all(validate_production(x) for x in data))
        self.assertEqual(calculate_total_production(data), 1426.5)
        self.assertAlmostEqual(calculate_average_production(data), 475.5)

    def test_zero_values_in_calculations(self):
        data = [0, 500, 600]
        self.assertEqual(calculate_total_production(data), 1100)
        self.assertEqual(calculate_minimum_production(data), 0)
        report = generate_production_summary("Abuja-4", data)
        self.assertIn("Minimum Production: 0 (Day 1)", report)

    def test_ranking_uses_average_not_single_day(self):
        wells = {
            "PeakWell": [1000, 0, 0, 0],
            "SteadyWell": [400, 400, 400, 400],
        }
        self.assertEqual(find_highest_producing_well(wells), "SteadyWell")
        self.assertEqual(find_lowest_producing_well(wells), "PeakWell")
        self.assertEqual(
            find_highest_producing_well(wells, by="peak"), "PeakWell"
        )

    def test_ranking_methods_can_differ(self):
        wells = {"Long": [100] * 10, "Short": [300, 300]}
        self.assertEqual(
            find_highest_producing_well(wells, by="average"), "Short"
        )
        self.assertEqual(
            find_highest_producing_well(wells, by="total"), "Long"
        )

    def test_ranking_unknown_method_rejected(self):
        with self.assertRaises(ValueError):
            find_highest_producing_well(self.wells, by="best")

    def test_corrupted_json_raises_and_keeps_data(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "production.json")
            save_production_data(self.wells, filename)
            with open(filename, encoding="utf-8") as file:
                damaged_text = file.read()[:-15]
            with open(filename, "w", encoding="utf-8") as file:
                file.write(damaged_text)

            with self.assertRaises(CorruptedDataError):
                load_production_data(filename)

            with open(filename, encoding="utf-8") as file:
                self.assertEqual(file.read(), damaged_text)
            with open(filename + ".corrupt", encoding="utf-8") as file:
                self.assertEqual(file.read(), damaged_text)

    def test_second_corruption_keeps_first_backup(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "production.json")
            for text in ("{broken-one", "{broken-two"):
                with open(filename, "w", encoding="utf-8") as file:
                    file.write(text)
                with self.assertRaises(CorruptedDataError):
                    load_production_data(filename)

            with open(filename + ".corrupt", encoding="utf-8") as file:
                self.assertEqual(file.read(), "{broken-one")
            with open(filename + ".corrupt2", encoding="utf-8") as file:
                self.assertEqual(file.read(), "{broken-two")

    def test_load_rejects_invalid_contents(self):
        bad_documents = {
            "top level is a list": "[1, 2, 3]",
            "well is not a list": '{"A": "text"}',
            "text value": '{"A": [100, "x"]}',
            "negative value": '{"A": [100, -5]}',
            "NaN value": '{"A": [100, NaN]}',
            "empty well": '{"A": []}',
            "duplicate names": '{"A": [1], "a": [2]}',
        }
        with tempfile.TemporaryDirectory() as directory:
            for label, text in bad_documents.items():
                with self.subTest(label):
                    filename = os.path.join(directory, "bad.json")
                    with open(filename, "w", encoding="utf-8") as file:
                        file.write(text)
                    with self.assertRaises(CorruptedDataError):
                        load_production_data(filename)

    def test_save_rejects_invalid_data_and_keeps_old_file(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "production.json")
            save_production_data(self.wells, filename)
            with self.assertRaises(ValueError):
                save_production_data({"Bad": [100, -1]}, filename)
            self.assertEqual(load_production_data(filename), self.wells)

    def test_save_leaves_no_temporary_files(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "production.json")
            save_production_data(self.wells, filename)
            self.assertEqual(os.listdir(directory), ["production.json"])

    def test_csv_export_content(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = os.path.join(directory, "production.csv")
            export_production_to_csv(self.wells, filename)
            with open(filename, newline="", encoding="utf-8") as file:
                rows = list(csv.reader(file))
        self.assertEqual(rows[0], ["Well Name", "Day", "Production (barrels)"])
        self.assertEqual(rows[1], ["Taura-1", "1", "800"])
        self.assertEqual(len(rows), 7)


if __name__ == "__main__":
    unittest.main()
