
"""
Gamut geometry generation.

All gamut geometry is generated in CIE XYZ D65.
Visualisation-specific coordinate transformations are
kept separate from the geometry generation.
"""

import conversions as conv


DEFAULT_GRID_DIVISIONS = 8


def generate_srgb_wireframe_xyz(
    divisions=DEFAULT_GRID_DIVISIONS
):
    """
    Generate the sRGB gamut boundary as individually
    coloured XYZ D65 wireframe segments.

    Each segment contains:
        xyz: two XYZ D65 endpoints.
        colour: representative sRGB display colour.
    """

    if not isinstance(divisions, int) or divisions < 1:
        raise ValueError(
            "Divisions must be a positive integer."
        )

    values = [
        i / divisions
        for i in range(divisions + 1)
    ]

    wireframe = []

    for fixed_axis in range(3):

        varying_axes = [
            axis for axis in range(3)
            if axis != fixed_axis
        ]

        for boundary in (0.0, 1.0):

            for direction in (0, 1):

                for fixed_value in values:

                    line_rgb = []

                    for varying_value in values:

                        rgb = [0.0, 0.0, 0.0]
                        rgb[fixed_axis] = boundary

                        if direction == 0:
                            rgb[varying_axes[0]] = varying_value
                            rgb[varying_axes[1]] = fixed_value
                        else:
                            rgb[varying_axes[0]] = fixed_value
                            rgb[varying_axes[1]] = varying_value

                        line_rgb.append(tuple(rgb))

                    # Create one independently coloured
                    # segment between each pair of points.
                    for i in range(divisions):

                        rgb_start = line_rgb[i]
                        rgb_end = line_rgb[i + 1]

                        midpoint = tuple(
                            (a + b) / 2
                            for a, b in zip(
                                rgb_start,
                                rgb_end
                            )
                        )

                        colour = conv.linear_to_srgb(
                            midpoint
                        )

                        xyz_start = conv.linear_rgb_to_xyz(
                            rgb_start
                        )

                        xyz_end = conv.linear_rgb_to_xyz(
                            rgb_end
                        )

                        wireframe.append({
                            "xyz": [
                                xyz_start,
                                xyz_end
                            ],
                            "colour": colour,
                        })

    return wireframe


def transform_wireframe(
    wireframe_xyz,
    conversion_function
):
    """Transform individual wireframe segments."""

    return [
        {
            "points": [
                conversion_function(point)
                for point in segment["xyz"]
            ],
            "colour": segment["colour"],
        }
        for segment in wireframe_xyz
    ]
