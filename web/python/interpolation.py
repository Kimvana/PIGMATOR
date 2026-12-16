
"""
Colour interpolation functions for PIGMATOR.

Supported interpolation methods:
- sRGB
- linRGB
- HSV
- HSL
- OKLab
- CIELAB
- OKLCh

All interpolation calculations are independent of the browser interface.
"""

import conversions as conv


# ==========================================
# Interpolation
# ==========================================

def interpolate_values(start, end, t):
    """Linearly interpolate between two sets of coordinates."""

    return tuple(
        a + (b - a) * t
        for a, b in zip(start, end)
    )


def interpolate_hue(h1, h2, t, period=1.0):
    """
    Interpolate between two hue angles using the shortest path.

    Hue is expressed in [0, period).
    """

    difference = (
        (h2 - h1 + period / 2) % period
        - period / 2
    )

    return (h1 + t * difference) % period


def interpolate_palette(
    waypoints,
    method="srgb",
    samples_per_segment=24
):
    """
    Interpolate a palette between consecutive waypoints.

    Parameters
    ----------
    waypoints : list
        List of xyz waypoint colours.

    method : str
        Interpolation method: 'srgb', 'linrgb', 'hsv', 'hsl', 'oklab',
        'cielab' or 'oklch'.

    samples_per_segment : int
        Number of interpolation intervals per segment.

    Returns
    -------
    list
        List of (position, xyz colour) pairs.

        Position is expressed as a percentage from 0 to 100.
    """

    if not waypoints:
        return []

    if method not in (
        "srgb", "oklab", "linrgb", "hsv", "hsl", "cielab", "oklch"
    ):
        raise ValueError(f"Unsupported interpolation method: {method}")

    if samples_per_segment < 1:
        raise ValueError("samples_per_segment must be at least 1")

    if len(waypoints) == 1:
        return [(0.0, waypoints[0])]

    convfunc = conv.get_conv_func_from_xyz(method)
    backconvfunc = conv.get_conv_func_to_xyz(method)
    converted = [convfunc(colour) for colour in waypoints]

    result = []

    number_of_segments = len(waypoints) - 1

    for segment in range(number_of_segments):

        start = converted[segment]
        end = converted[segment + 1]

        for sample in range(samples_per_segment + 1):

            # Avoid duplicating shared waypoint samples.
            if segment > 0 and sample == 0:
                continue

            t = sample / samples_per_segment

            # Interpolate in the selected colour space.
            if method in ("hsv", "hsl"):
                hue = interpolate_hue(start[0], end[0], t)
                other_channels = interpolate_values(
                    start[1:], end[1:], t)
                interpolated = (hue, *other_channels)

            elif method in ("oklch",):
                if start[1] < 1e-12:
                    if end[1] < 1e-12:
                        hue = 0.0
                    else:
                        hue = end[2]
                elif end[1] < 1e-12:
                    hue = start[2]
                else:
                    hue = interpolate_hue(start[2], end[2], t, period=360.0)
                other_channels = interpolate_values(
                    start[:2], end[:2], t)
                interpolated = (*other_channels, hue)

            else:
                interpolated = interpolate_values(start, end, t)

            colour = backconvfunc(interpolated)

            # All segments have equal parameter spacing.
            position = (
                (segment + t)
                / number_of_segments
                * 100
            )

            result.append((position, colour))

    return result
