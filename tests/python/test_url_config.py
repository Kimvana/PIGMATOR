"""
To run, navigate to the python directory in /web
then, python -m unittest discover -s ..\..\tests\python
"""


import unittest

import conversions as conv
from url_config import (
    parse_hex_palette,
    parse_url_config,
    parse_palette,
    generate_url_parameters
)


PLANE_DEFAULTS = {
    "rgb": {"xy": 0.0, "xz": 0.0, "yz": 0.0},
    "cielab": {"xy": -127.0, "xz": -127.0, "yz": 0.0},
    "oklab": {"xy": -0.5, "xz": -0.5, "yz": 0.0},

    "hsl": {
        "xy": 0.0,
        "xz": 0.0,
        "yz": 0.0,
    },

    "hsv": {
        "xy": 0.0,
        "xz": 0.0,
        "yz": 0.0,
    },

    "oklch": {
        "xy": 0.0,
        "xz": 0.0,
        "yz": 0.0,
    },
}

PLANE_CONFIG = {
    "rgb": {
        "coordinate_ranges": (
            (0, 1), (0, 1), (0, 1)
        )
    },
    "cielab": {
        "coordinate_ranges": (
            (0, 100), (-128, 127), (-128, 127)
        )
    },
    "oklab": {
        "coordinate_ranges": (
            (0, 1), (-0.5, 0.5), (-0.5, 0.5)
        )
    },

    "hsl": {
        "coordinate_ranges": (
            (0.0, 1.0),
            (0.0, 1.0),
            (0.0, 1.0),
        )
    },

    "hsv": {
        "coordinate_ranges": (
            (0.0, 1.0),
            (0.0, 1.0),
            (0.0, 1.0),
        )
    },

    "oklch": {
        "coordinate_ranges": (
            (0.0, 1.0),
            (0.0, 0.5),
            (0.0, 360.0),
        )
    },
}


class TestURLConfig(unittest.TestCase):

    def test_hex_palette(self):
        result = parse_hex_palette(
            "ff0000;00ff00;0000ff"
        )

        self.assertEqual(
            result,
            ["#ff0000", "#00ff00", "#0000ff"]
        )

    def test_missing_type_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_url_config(
                "?colors=ff0000",
                PLANE_DEFAULTS,
                PLANE_CONFIG,
            )

    def test_basic_configuration(self):
        result = parse_url_config(
            "?type=hex&colors=ff0000;00ff00"
            "&viewer=oklab&interpolator=oklab",
            PLANE_DEFAULTS,
            PLANE_CONFIG,
        )

        expected = [
            conv.hex_to_xyz(colour) for colour in
            ["#ff0000", "#00ff00"]]

        self.assertEqual(result["viewer"], "oklab")
        self.assertEqual(result["interpolator"], "oklab")
        self.assertEqual(
            result["waypoints"],
            expected,
        )

    def test_plane_positions(self):
        result = parse_url_config(
            "?plane_oklab_xy=0.2"
            "&plane_oklab_xz=-0.1"
            "&plane_oklab_yz=0.7",
            PLANE_DEFAULTS,
            PLANE_CONFIG,
        )

        self.assertEqual(
            result["plane_positions"]["oklab"],
            {
                "xy": 0.2,
                "xz": -0.1,
                "yz": 0.7,
            }
        )

    def test_invalid_plane_position(self):
        result = parse_url_config(
            "?plane_rgb_xy=2.0",
            PLANE_DEFAULTS,
            PLANE_CONFIG,
        )

        self.assertEqual(
            result["plane_positions"]["rgb"]["xy"],
            0.0,
        )

        self.assertTrue(result["warnings"])

    def test_invalid_hex_palette(self):
        with self.assertRaises(ValueError):
            parse_hex_palette(
                "ff0000;not-a-colour"
            )

    def test_rgb_palette(self):
        result = parse_palette(
            "255,0,0;0,255,0;0,0,255",
            "rgb",
        )

        expected = [
            conv.hex_to_xyz(colour) for colour in
            ["#ff0000", "#00ff00", "#0000ff"]]

        self.assertEqual(
            result,
            expected,
        )

    def test_rgb01_palette(self):
        result = parse_palette(
            "1,0,0;0,1,0;0,0,1",
            "rgb01",
        )

        expected = [
            conv.hex_to_xyz(colour) for colour in
            ["#ff0000", "#00ff00", "#0000ff"]]

        self.assertEqual(result, expected)

    def test_hsl_palette(self):
        result = parse_palette(
            "0,100,50;120,100,50;240,100,50",
            "hsl",
        )

        expected = [
            conv.hex_to_xyz(colour) for colour in
            ["#ff0000", "#00ff00", "#0000ff"]]

        self.assertEqual(result, expected)

    def test_hsv_palette(self):
        result = parse_palette(
            "0,100,100;120,100,100;240,100,100",
            "hsv",
        )

        expected = [
            conv.hex_to_xyz(colour) for colour in
            ["#ff0000", "#00ff00", "#0000ff"]]

        self.assertEqual(result, expected)

    def test_oklab_palette(self):
        result = parse_palette(
            "0.627955,0.224863,0.125846",
            "oklab",
        )

        expected = [conv.hex_to_xyz(colour) for colour in ["#ff0000"]]

        for res, exp in zip(result[0], expected[0]):
            self.assertAlmostEqual(res, exp, places=5)

    def test_cielab_palette(self):
        result = parse_palette(
            "53.2408,80.0925,67.2032",
            "cielab",
        )

        expected = [conv.hex_to_xyz(colour) for colour in ["#ff0000"]]

        for res, exp in zip(result[0], expected[0]):
            self.assertAlmostEqual(res, exp, places=5)

    def test_xyz_palette(self):
        result = parse_palette(
            "0.4124564,0.2126729,0.0193339",
            "xyz",
        )

        expected = [(0.4124564, 0.2126729, 0.0193339)]

        self.assertEqual(result, expected)

    def test_invalid_component_count(self):
        with self.assertRaises(ValueError):
            parse_palette("255,0", "rgb")

    def test_invalid_rgb_range(self):
        with self.assertRaises(ValueError):
            parse_palette("256,0,0", "rgb")

    def test_invalid_rgb01_range(self):
        with self.assertRaises(ValueError):
            parse_palette("1.1,0,0", "rgb01")

    def test_invalid_palette_component(self):
        with self.assertRaises(ValueError):
            parse_palette("255,abc,0", "rgb")

    def test_empty_palette_entry(self):
        with self.assertRaises(ValueError):
            parse_palette("255,0,0;;0,255,0", "rgb")


class TestURLExport(unittest.TestCase):

    def setUp(self):

        self.waypoints = ["#3478b8"]

        self.plane_positions = {
            "rgb": {
                "xy": 0.0,
                "xz": 0.0,
                "yz": 0.0,
            },
            "cielab": {
                "xy": -127.0,
                "xz": -127.0,
                "yz": 0.0,
            },
            "oklab": {
                "xy": -0.5,
                "xz": -0.5,
                "yz": 0.0,
            },
        }

    def generate(self, **overrides):

        settings = {
            "waypoints": self.waypoints,
            "viewer": "xy",
            "interpolator": "srgb",
            "plane_positions": self.plane_positions,
        }

        settings.update(overrides)

        return generate_url_parameters(**settings)

    def test_default_configuration(self):

        self.assertEqual(self.generate(), "")

    def test_changed_viewer(self):

        self.assertEqual(
            self.generate(viewer="rgb"),
            "viewer=rgb",
        )

    def test_changed_interpolator(self):

        self.assertEqual(
            self.generate(interpolator="oklab"),
            "interpolator=oklab",
        )

    def test_changed_palette(self):

        result = self.generate(
            waypoints=["#ff0000", "#00ff00", "#0000ff"]
        )

        self.assertEqual(
            result,
            "type=hex&colors=ff0000;00ff00;0000ff",
        )

    def test_unchanged_palette_is_omitted(self):

        self.assertEqual(
            self.generate(
                waypoints=["#3478B8"]
            ),
            "",
        )

    def test_changed_plane_position(self):

        positions = {
            space: values.copy()
            for space, values in self.plane_positions.items()
        }

        positions["rgb"]["xy"] = 0.5

        self.assertEqual(
            self.generate(
                viewer="rgb",
                plane_positions=positions,
            ),
            "viewer=rgb&plane_rgb_xy=0.5",
        )

    def test_only_selected_viewer_planes_are_exported(self):

        positions = {
            space: values.copy()
            for space, values in self.plane_positions.items()
        }

        positions["rgb"]["xy"] = 0.5
        positions["cielab"]["xy"] = 25.0

        result = self.generate(
            viewer="rgb",
            plane_positions=positions,
        )

        self.assertEqual(
            result,
            "viewer=rgb&plane_rgb_xy=0.5",
        )

    def test_changed_planes_are_exported_together(self):

        positions = {
            space: values.copy()
            for space, values in self.plane_positions.items()
        }

        positions["cielab"]["xy"] = 25.0
        positions["cielab"]["yz"] = 60.0

        result = self.generate(
            viewer="cielab",
            plane_positions=positions,
        )

        self.assertEqual(
            result,
            "viewer=cielab"
            "&plane_cielab_xy=25"
            "&plane_cielab_yz=60",
        )

    def test_xy_viewer_does_not_export_planes(self):

        positions = {
            space: values.copy()
            for space, values in self.plane_positions.items()
        }

        positions["rgb"]["xy"] = 0.5

        self.assertEqual(
            self.generate(
                viewer="xy",
                plane_positions=positions,
            ),
            "",
        )

    def test_combined_configuration(self):

        positions = {
            space: values.copy()
            for space, values in self.plane_positions.items()
        }

        positions["oklab"]["xy"] = 0.2

        result = self.generate(
            waypoints=["#ff0000", "#0000ff"],
            viewer="oklab",
            interpolator="hsl",
            plane_positions=positions,
        )

        self.assertEqual(
            result,
            "viewer=oklab"
            "&interpolator=hsl"
            "&type=hex"
            "&colors=ff0000;0000ff"
            "&plane_oklab_xy=0.2",
        )

    def test_invalid_viewer_is_rejected(self):

        with self.assertRaises(ValueError):
            self.generate(viewer="invalid")

    def test_invalid_interpolator_is_rejected(self):

        with self.assertRaises(ValueError):
            self.generate(interpolator="invalid")


if __name__ == "__main__":
    unittest.main()
