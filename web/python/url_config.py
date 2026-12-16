
"""
URL configuration parsing for PIGMATOR.

This module is independent of the browser interface and
the main application.
"""

from urllib.parse import parse_qs, urlencode
import math
import re

import conversions as conv


VALID_VIEWERS = (
    "xy",
    "rgb",
    "cielab",
    "oklab",
    "hsl",
    "hsv",
    "oklch",
)

VALID_INTERPOLATORS = (
    "srgb",
    "linrgb",
    "hsv",
    "hsl",
    "oklab",
    "oklch",
    "cielab",
)

VALID_INPUT_TYPES = (
    "hex",
    "rgb",
    "rgb01",
    "hsl",
    "hsv",
    "oklab",
    "cielab",
    "xyz",
    "oklch",
)

PLANE_AXES = {
    "xy": 2,
    "xz": 1,
    "yz": 0,
}

HEX_PATTERN = re.compile(r"^[0-9a-fA-F]{6}$")

DEFAULT_WAYPOINTS = ["#3478b8"]

DEFAULT_VIEWER = "xy"

DEFAULT_INTERPOLATOR = "srgb"

DEFAULT_PLANE_POSITIONS = {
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


def _get_parameter(parameters, name, default=None):
    """Retrieve a parameter and reject duplicate occurrences."""

    values = parameters.get(name)

    if values is None:
        return default

    if len(values) != 1:
        raise ValueError(
            f"URL parameter '{name}' must occur only once."
        )

    return values[0]


def parse_hex_palette(value):
    """
    Parse a semicolon-separated palette of six-digit hex colours.

    The URL representation does not include '#' characters.

    Returns hexadecimal strings with '#' prefixes, as expected
    by the existing PIGMATOR application.
    """

    if not value:
        raise ValueError("The palette cannot be empty.")

    colours = value.split(";")

    if any(not HEX_PATTERN.fullmatch(c) for c in colours):
        raise ValueError(
            "Invalid hexadecimal palette. "
            "Use six-digit hexadecimal colours without '#', "
            "separated by semicolons."
        )

    return [
        f"#{colour.lower()}"
        for colour in colours
    ]


def parse_palette(value, input_type):
    """
    Parse a semicolon-separated palette and convert it
    into the application's internal CIE xyz format.

    Components within each colour are comma-separated.
    """

    if not value:
        raise ValueError("The palette cannot be empty.")

    colours = value.split(";")

    if any(not colour.strip() for colour in colours):
        raise ValueError("The palette contains an empty colour.")

    if input_type == "hex":
        return [
            conv.hex_to_xyz(colour)
            for colour in parse_hex_palette(value)
        ]

    result = []

    for colour in colours:

        try:
            components = [
                float(component.strip())
                for component in colour.split(",")
            ]
        except ValueError:
            raise ValueError(
                f"Invalid numeric colour: '{colour}'."
            )

        if len(components) != 3:
            raise ValueError(
                f"Each {input_type} colour must contain "
                "exactly three components."
            )

        if not all(math.isfinite(c) for c in components):
            raise ValueError(
                f"Colour '{colour}' contains a non-finite value."
            )

        if input_type == "rgb":
            if not all(0 <= c <= 255 for c in components):
                raise ValueError(
                    "RGB components must be between 0 and 255."
                )

            srgb = tuple(c / 255 for c in components)
            xyz = conv.srgb_to_xyz(srgb)

        elif input_type == "rgb01":
            if not all(0 <= c <= 1 for c in components):
                raise ValueError(
                    "RGB01 components must be between 0 and 1."
                )

            srgb = tuple(components)
            xyz = conv.srgb_to_xyz(srgb)

        elif input_type == "hsl":
            h, s, l = components

            if not 0 <= h <= 360 or not 0 <= s <= 100 or not 0 <= l <= 100:
                raise ValueError(
                    "HSL requires hue between 0 and 360, "
                    "and saturation/lightness between 0 and 100."
                )

            xyz = conv.hsl_to_xyz((
                h / 360,
                s / 100,
                l / 100,
            ))

        elif input_type == "hsv":
            h, s, v = components

            if not 0 <= h <= 360 or not 0 <= s <= 100 or not 0 <= v <= 100:
                raise ValueError(
                    "HSV requires hue between 0 and 360, "
                    "and saturation/value between 0 and 100."
                )

            xyz = conv.hsv_to_xyz((
                h / 360,
                s / 100,
                v / 100,
            ))

        elif input_type == "oklab":
            xyz = conv.oklab_to_xyz(components)

        elif input_type == "cielab":
            xyz = conv.cielab_to_xyz(components)

        elif input_type == "xyz":
            xyz = tuple(components)

        elif input_type == "oklch":
            xyz = conv.oklch_to_xyz(components)

        else:
            raise ValueError(
                f"Unsupported input type: '{input_type}'."
            )

        result.append(xyz)

    return result


def parse_url_config(
    query_string,
    plane_defaults,
    plane_config,
    default_viewer="xy",
    default_interpolator="srgb",
):
    """
    Parse PIGMATOR URL configuration.

    Parameters
    ----------
    query_string : str
        Browser URL query string, including or excluding '?'.

    plane_defaults : dict
        Existing plane_positions dictionary from main.py.

    plane_config : dict
        Existing PLANE_CONFIG dictionary from main.py.

    default_viewer : str
        Default viewer identifier.

    default_interpolator : str
        Default interpolation method.

    Returns
    -------
    dict
        Validated application configuration.
    """

    query_string = query_string.lstrip("?")

    parameters = parse_qs(
        query_string,
        keep_blank_values=True,
    )

    warnings = []

    # --------------------------------------------------
    # Viewer
    # --------------------------------------------------

    viewer = _get_parameter(
        parameters,
        "viewer",
        default_viewer,
    )

    if viewer not in VALID_VIEWERS:
        warnings.append(
            f"Unknown viewer '{viewer}'. "
            f"Using '{default_viewer}'."
        )
        viewer = default_viewer

    # --------------------------------------------------
    # Interpolation method
    # --------------------------------------------------

    interpolator = _get_parameter(
        parameters,
        "interpolator",
        default_interpolator,
    )

    if interpolator not in VALID_INTERPOLATORS:
        warnings.append(
            f"Unknown interpolator '{interpolator}'. "
            f"Using '{default_interpolator}'."
        )
        interpolator = default_interpolator

    # --------------------------------------------------
    # Palette and input type
    # --------------------------------------------------

    colours_value = _get_parameter(
        parameters,
        "colors",
    )

    input_type = _get_parameter(
        parameters,
        "type",
    )

    if colours_value is not None and input_type is None:
        raise ValueError(
            "The 'type' parameter is required "
            "when supplying a palette."
        )

    if input_type is None:
        input_type = "hex"

    if input_type not in VALID_INPUT_TYPES:
        raise ValueError(
            f"Unsupported input type: '{input_type}'."
        )

    waypoints = None

    if colours_value is not None:
        waypoints = parse_palette(
            colours_value,
            input_type,
        )

    # --------------------------------------------------
    # Plane positions
    # --------------------------------------------------

    positions = {
        space: values.copy()
        for space, values in plane_defaults.items()
    }

    for space in ("rgb", "cielab", "oklab", "hsl", "hsv", "oklch"):

        ranges = plane_config[space]["coordinate_ranges"]

        for plane, axis in PLANE_AXES.items():

            parameter_name = f"plane_{space}_{plane}"

            value = _get_parameter(
                parameters,
                parameter_name,
            )

            if value is None:
                continue

            try:
                position = float(value)

                if not math.isfinite(position):
                    raise ValueError

            except ValueError:
                warnings.append(
                    f"Invalid value for '{parameter_name}'. "
                    "Using the default."
                )
                continue

            minimum, maximum = ranges[axis]

            if not minimum <= position <= maximum:
                warnings.append(
                    f"'{parameter_name}' is outside its "
                    f"valid range ({minimum} to {maximum}). "
                    "Using the default."
                )
                continue

            positions[space][plane] = position

    return {
        "viewer": viewer,
        "interpolator": interpolator,
        "input_type": input_type,
        "waypoints": waypoints,
        "plane_positions": positions,
        "warnings": warnings,
    }


# --------------------------------------------------
# URL generator
# --------------------------------------------------

def _format_parameter_value(value):
    """Format numeric URL parameters without unnecessary decimals."""

    return format(float(value), ".15g")


def generate_url_parameters(
    waypoints,
    viewer,
    interpolator,
    plane_positions,
    default_waypoints=None,
    default_viewer=DEFAULT_VIEWER,
    default_interpolator=DEFAULT_INTERPOLATOR,
    default_plane_positions=None,
):
    """
    Generate URL parameters for the simple link export.

    Only settings differing from their defaults are exported.

    Palette colours are always exported as six-digit hexadecimal.
    Only plane positions belonging to the selected 3D viewer
    are considered. Parameter waypoints always assumed to be in hex.
    """

    if default_waypoints is None:
        default_waypoints = DEFAULT_WAYPOINTS

    if default_plane_positions is None:
        default_plane_positions = DEFAULT_PLANE_POSITIONS

    if viewer not in VALID_VIEWERS:
        raise ValueError(f"Unsupported viewer: '{viewer}'.")

    if interpolator not in VALID_INTERPOLATORS:
        raise ValueError(
            f"Unsupported interpolator: '{interpolator}'."
        )

    parameters = []

    # --------------------------------------------------
    # Viewer
    # --------------------------------------------------

    if viewer != default_viewer:
        parameters.append(("viewer", viewer))

    # --------------------------------------------------
    # Interpolation method
    # --------------------------------------------------

    if interpolator != default_interpolator:
        parameters.append(("interpolator", interpolator))

    # --------------------------------------------------
    # Palette
    # --------------------------------------------------

    normalised_waypoints = [
        colour.lower()
        for colour in waypoints
    ]

    normalised_defaults = [
        colour.lower()
        for colour in default_waypoints
    ]

    if normalised_waypoints != normalised_defaults:

        # Validate and remove '#' prefixes.
        hex_colours = parse_hex_palette(
            ";".join(
                colour.lstrip("#")
                for colour in normalised_waypoints
            )
        )

        parameters.append(("type", "hex"))

        parameters.append((
            "colors",
            ";".join(
                colour[1:]
                for colour in hex_colours
            ),
        ))

    # --------------------------------------------------
    # Relevant plane positions
    # --------------------------------------------------

    if viewer in ("rgb", "cielab", "oklab", "hsl", "hsv", "oklch"):

        current_positions = plane_positions[viewer]
        default_positions = default_plane_positions[viewer]

        for plane in ("xy", "xz", "yz"):

            position = float(current_positions[plane])
            default = float(default_positions[plane])

            if position != default:

                parameters.append((
                    f"plane_{viewer}_{plane}",
                    _format_parameter_value(position),
                ))

    return urlencode(parameters).replace("%3B", ";")
