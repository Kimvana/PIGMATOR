
import conversions as conv
import gamut


def test_srgb_wireframe_has_six_faces():

    wireframe = gamut.generate_srgb_wireframe_xyz()

    assert len(wireframe) == 864


def test_wireframe_lines_have_correct_number_of_points():

    wireframe = gamut.generate_srgb_wireframe_xyz(
        divisions=8
    )

    assert all(len(line) == 9 for line in wireframe)


def test_wireframe_resolution_is_configurable():

    wireframe = gamut.generate_srgb_wireframe_xyz(
        divisions=4
    )

    assert len(wireframe) == 60

    assert all(len(line) == 5 for line in wireframe)


def test_wireframe_points_are_xyz_d65():

    wireframe = gamut.generate_srgb_wireframe_xyz()

    for line in wireframe:
        for xyz in line:

            assert len(xyz) == 3

            assert all(
                isinstance(value, (int, float))
                for value in xyz
            )


def test_wireframe_matches_linear_rgb_conversion():

    wireframe = gamut.generate_srgb_wireframe_xyz()

    for line in wireframe:
        for xyz in line:

            # Recover the original linear RGB coordinates.
            rgb = conv.xyz_to_linear_srgb(xyz)

            # Every point must lie on the sRGB cube boundary.
            assert all(
                -1e-6 <= channel <= 1 + 1e-6
                for channel in rgb
            )

            assert any(
                abs(channel) < 1e-6
                or abs(channel - 1) < 1e-6
                for channel in rgb
            )


def test_transform_wireframe_preserves_structure():

    wireframe = gamut.generate_srgb_wireframe_xyz()

    transformed = gamut.transform_wireframe(
        wireframe,
        conv.xyz_to_srgb
    )

    assert len(transformed) == len(wireframe)

    for original, converted in zip(wireframe, transformed):

        assert len(original) == len(converted)

        assert all(
            len(point) == 3
            for point in converted
        )


def test_rgb_transformation_recovers_cube_coordinates():

    wireframe = gamut.generate_srgb_wireframe_xyz()

    transformed = gamut.transform_wireframe(
        wireframe,
        conv.xyz_to_linear_srgb
    )

    for line in transformed:
        for rgb in line:

            assert all(
                -1e-6 <= channel <= 1 + 1e-6
                for channel in rgb
            )


def test_periodic_segment_without_crossing_is_unchanged():

    segment = {
        "points": [(0.5, 0.2, 20), (0.6, 0.3, 40)],
        "colour": (1.0, 0.0, 0.0),
    }

    result = gamut.replace_periodic_segment(segment)

    assert result == [segment]


def test_periodic_segment_split():

    segment = {
        "points": [(0.5, 0.2, 359), (0.6, 0.4, 1)],
        "colour": (1.0, 0.0, 0.0),
    }

    result = gamut.replace_periodic_segment(
        segment,
        mode="split",
    )

    assert len(result) == 2

    assert result[0]["points"][1][2] == 360
    assert result[1]["points"][0][2] == 0

    # Both segments retain the original colour.
    assert all(
        s["colour"] == segment["colour"]
        for s in result
    )


def test_periodic_segment_split_connector():

    segment = {
        "points": [(0.5, 0.2, 359), (0.6, 0.4, 1)],
        "colour": (1.0, 0.0, 0.0),
    }

    grey = (0.45, 0.45, 0.45)

    result = gamut.replace_periodic_segment(
        segment,
        mode="split_connector",
        new_colour=grey,
    )

    assert len(result) == 3

    assert result[0]["points"][1][2] == 360
    assert result[1]["points"][0][2] == 360
    assert result[1]["points"][1][2] == 0
    assert result[2]["points"][0][2] == 0

    assert result[0]["colour"] == segment["colour"]
    assert result[1]["colour"] == grey
    assert result[2]["colour"] == segment["colour"]


def test_periodic_segment_crossing_in_reverse():

    segment = {
        "points": [(0.5, 0.2, 1), (0.6, 0.4, 359)],
        "colour": (1.0, 0.0, 0.0),
    }

    result = gamut.replace_periodic_segment(
        segment,
        mode="split_connector",
        new_colour=(0.45, 0.45, 0.45),
    )

    assert len(result) == 3

    assert result[0]["points"][1][2] == 0
    assert result[1]["points"][0][2] == 0
    assert result[1]["points"][1][2] == 360
    assert result[2]["points"][0][2] == 360


def test_periodic_segment_omit():

    segment = {
        "points": [(0.5, 0.2, 359), (0.6, 0.4, 1)],
        "colour": (1.0, 0.0, 0.0),
    }

    result = gamut.replace_periodic_segment(
        segment,
        mode="omit",
    )

    assert result == []


def test_periodic_segment_recolour():

    segment = {
        "points": [(0.5, 0.2, 359), (0.6, 0.4, 1)],
        "colour": (1.0, 0.0, 0.0),
    }

    grey = (0.45, 0.45, 0.45)

    result = gamut.replace_periodic_segment(
        segment,
        mode="recolour",
        new_colour=grey,
    )

    assert len(result) == 1
    assert result[0]["colour"] == grey
    assert result[0]["points"] == segment["points"]

