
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



def replace_periodic_segment(
    segment,
    mode="split",
    new_colour=None,
    axis=2,
    minimum=0.0,
    maximum=360.0,
):
    """
    Replace a segment that crosses a periodic coordinate boundary.

    Parameters
    ----------
    segment : dict
        Segment containing:
            "points": two 3D coordinates
            "colour": original display colour

    mode : str
        Behaviour when a boundary crossing is detected:

        "keep":
            Return the original segment.

        "omit":
            Return no segments.

        "recolour":
            Return the original segment with new_colour.

        "split":
            Return two segments ending at opposite
            sides of the coordinate boundary.

        "connector":
            Return only the segment connecting the
            two boundary positions.

        "split_connector":
            Return two short segments and the connector.

    new_colour : tuple or None
        Optional replacement colour.

        For "recolour", this replaces the original colour.
        For "split_connector", this colours the connector.
        For "split", the original colour is retained.

    axis : int
        Coordinate axis containing the periodic dimension.
        For OKLCh hue, this is axis 2.

    minimum, maximum : float
        Coordinate boundaries.
        For OKLCh hue, these are 0 and 360.

    Returns
    -------
    list[dict]
        Replacement segments in the same format as the
        input segment.
    """

    valid_modes = {
        "keep",
        "omit",
        "recolour",
        "split",
        "connector",
        "split_connector",
    }

    if mode not in valid_modes:
        raise ValueError(
            f"Unknown replacement mode: {mode}"
        )

    if maximum <= minimum:
        raise ValueError(
            "Maximum must be greater than minimum."
        )

    points = segment["points"]

    if len(points) != 2:
        raise ValueError(
            "A segment must contain exactly two points."
        )

    if axis not in (0, 1, 2):
        raise ValueError(
            "Axis must be 0, 1 or 2."
        )

    p0 = tuple(points[0])
    p1 = tuple(points[1])

    if len(p0) != 3 or len(p1) != 3:
        raise ValueError(
            "Segment points must be three-dimensional."
        )

    original_colour = segment["colour"]
    new_colour = (
        new_colour
        if new_colour is not None
        else original_colour
    )

    def make_segment(start, end, colour):
        return {
            "points": [tuple(start), tuple(end)],
            "colour": colour,
        }

    def original_segment(colour=None):
        return make_segment(
            p0,
            p1,
            original_colour if colour is None else colour
        )

    period = maximum - minimum

    h0 = p0[axis]
    h1 = p1[axis]

    # Determine whether the segment crosses the periodic seam.
    if abs(h1 - h0) <= period / 2:
        return [original_segment()]

    # No replacement required if requested.
    if mode == "keep":
        return [original_segment()]

    if mode == "omit":
        return []

    if mode == "recolour":
        return [original_segment(new_colour)]

    # Unwrap the second coordinate to follow the shortest
    # path through the periodic coordinate.
    if h0 > h1:
        h1_unwrapped = h1 + period
        boundary = maximum
        other_boundary = minimum
    else:
        h1_unwrapped = h1 - period
        boundary = minimum
        other_boundary = maximum

    # Find the exact intersection with the periodic boundary.
    t = (boundary - h0) / (h1_unwrapped - h0)

    crossing = [
        a + t * (b - a)
        for a, b in zip(p0, p1)
    ]

    crossing[axis] = boundary

    opposite_crossing = list(crossing)
    opposite_crossing[axis] = other_boundary

    # Construct the two short segments.
    if h0 > h1:
        first_segment = make_segment(
            p0,
            crossing,
            original_colour
        )

        second_segment = make_segment(
            opposite_crossing,
            p1,
            original_colour
        )

        connector_segment = make_segment(
            crossing,
            opposite_crossing,
            new_colour
        )

    else:
        first_segment = make_segment(
            p0,
            crossing,
            original_colour
        )

        second_segment = make_segment(
            opposite_crossing,
            p1,
            original_colour
        )

        connector_segment = make_segment(
            crossing,
            opposite_crossing,
            new_colour
        )

    connector_segment["width"] = 3

    if mode == "split":
        return [
            first_segment,
            second_segment,
        ]

    if mode == "connector":
        return [connector_segment]

    if mode == "split_connector":
        return [
            first_segment,
            connector_segment,
            second_segment,
        ]

    return [original_segment()]

