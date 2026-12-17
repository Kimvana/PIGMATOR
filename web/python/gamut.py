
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
    Generate the complete sRGB gamut boundary as XYZ D65
    wireframe polylines.

    The gamut is defined by the six faces of the linear
    RGB unit cube.

    Returns:
        list[list[tuple]]:
            A list of polylines. Each polyline contains
            XYZ D65 coordinates.

    No filled surfaces or volume geometry are generated.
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

    # Each face is defined by one fixed RGB axis
    # and its corresponding boundary value.
    for fixed_axis in range(3):

        varying_axes = [
            axis for axis in range(3)
            if axis != fixed_axis
        ]

        for boundary in (0.0, 1.0):

            # Grid lines in the first varying direction.
            for fixed_value in values:

                line = []

                for varying_value in values:

                    rgb = [0.0, 0.0, 0.0]

                    rgb[fixed_axis] = boundary
                    rgb[varying_axes[0]] = varying_value
                    rgb[varying_axes[1]] = fixed_value

                    line.append(
                        conv.linear_rgb_to_xyz(tuple(rgb))
                    )

                wireframe.append(line)

            # Grid lines in the second varying direction.
            for fixed_value in values:

                line = []

                for varying_value in values:

                    rgb = [0.0, 0.0, 0.0]

                    rgb[fixed_axis] = boundary
                    rgb[varying_axes[0]] = fixed_value
                    rgb[varying_axes[1]] = varying_value

                    line.append(
                        conv.linear_rgb_to_xyz(tuple(rgb))
                    )

                wireframe.append(line)

    return wireframe


def transform_wireframe(
    wireframe_xyz,
    conversion_function
):
    """
    Transform XYZ wireframe polylines into another
    three-dimensional colour-space representation.

    The original XYZ geometry is not modified.

    Returns:
        list[list[tuple]]:
            Transformed polylines.
    """

    return [
        [
            conversion_function(point)
            for point in line
        ]
        for line in wireframe_xyz
    ]
