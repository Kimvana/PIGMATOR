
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
