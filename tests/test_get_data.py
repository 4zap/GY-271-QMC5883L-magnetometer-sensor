import math
import unittest

from get_data import (
    raw_to_microtesla,
    calculate_heading,
    calculate_field_strength,
    wait_for_data,
    SENSOR_RANGES,
)


class TestMagneticConversion(unittest.TestCase):

    def test_all_sensor_ranges(self):
        for code, (field_range, sensitivity) in SENSOR_RANGES.items():
            with self.subTest(range_code=code):
                self.assertAlmostEqual(
                    raw_to_microtesla(30000, sensitivity),
                    field_range * 100.0
                )

    def test_positive_value(self):
        self.assertAlmostEqual(
            raw_to_microtesla(3750, 3750),
            100.0
        )

    def test_negative_value(self):
        self.assertAlmostEqual(
            raw_to_microtesla(-3750, 3750),
            -100.0
        )

    def test_zero_value(self):
        self.assertEqual(
            raw_to_microtesla(0, 3750),
            0.0
        )

    def test_invalid_sensitivity(self):
        for value in (0, -1, math.nan, math.inf):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    raw_to_microtesla(1000, value)

    def test_hardware_reference(self):
        self.assertAlmostEqual(
            raw_to_microtesla(-1089, 3750),
            -29.04,
            places=2
        )


class TestHeading(unittest.TestCase):

    def test_north(self):
        self.assertAlmostEqual(
            calculate_heading(1, 0), 0
        )

    def test_east(self):
        self.assertAlmostEqual(
            calculate_heading(0, 1), 90
        )

    def test_south(self):
        self.assertAlmostEqual(
            calculate_heading(-1, 0), 180
        )

    def test_west(self):
        self.assertAlmostEqual(
            calculate_heading(0, -1), 270
        )

    def test_declination(self):
        self.assertAlmostEqual(
            calculate_heading(1, 0, 3), 3
        )

    def test_offset(self):
        self.assertAlmostEqual(
            calculate_heading(1, 0, 0, 90), 90
        )

    def test_positive_wraparound(self):
        self.assertAlmostEqual(
            calculate_heading(1, 0, 370), 10
        )

    def test_negative_wraparound(self):
        self.assertAlmostEqual(
            calculate_heading(1, 0, -10), 350
        )

    def test_zero_field(self):
        with self.assertRaises(ValueError):
            calculate_heading(0, 0)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            calculate_heading(math.nan, 1)

    def test_scaling_independence(self):
        self.assertAlmostEqual(
            calculate_heading(-0.3, -0.12),
            calculate_heading(-30, -12)
        )


class TestFieldStrength(unittest.TestCase):

    def test_known_vector(self):
        self.assertAlmostEqual(
            calculate_field_strength(3, 4, 12),
            13.0
        )

    def test_zero_field(self):
        self.assertEqual(
            calculate_field_strength(0, 0, 0),
            0.0
        )

    def test_negative_components(self):
        self.assertAlmostEqual(
            calculate_field_strength(-3, -4, -12),
            13.0
        )

    def test_invalid_measurement(self):
        with self.assertRaises(ValueError):
            calculate_field_strength(math.nan, 0, 0)


class TestDataReady(unittest.TestCase):

    def test_data_ready(self):
        class MockSensor:
            data_ready = True

        wait_for_data(MockSensor(), 0.1)

    def test_timeout(self):
        class MockSensor:
            data_ready = False

        with self.assertRaises(TimeoutError):
            wait_for_data(MockSensor(), 0.05)


if __name__ == "__main__":
    unittest.main()
