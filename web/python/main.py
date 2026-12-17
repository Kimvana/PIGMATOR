
from pyscript import when, document
from pyscript.ffi import is_none

import json
import js

import gamut
from interpolation import interpolate_palette
import vision
import conversions as conv
import assetloader as al
import url_config as uc


# ==========================================
# Palette data
# ==========================================

waypoints = [
    conv.hex_to_xyz("#3478b8")
]

interpolation_method = "srgb"

chromaticity_initialized = False

selected_colourspace = "xy"

PLANE_CONFIG = {

    "rgb": {
        "colour_function": lambda point: point,
        "coordinate_ranges": (
            (0.0, 1.0),
            (0.0, 1.0),
            (0.0, 1.0),
        ),
        "steps": (0.01, 0.01, 0.01),
    },

    "cielab": {
        "colour_function": conv.cielab_to_srgb,
        "coordinate_ranges": (
            (0.0, 100.0),
            (-128.0, 127.0),
            (-128.0, 127.0),
        ),
        "steps": (1.0, 1.0, 1.0),
    },

    "oklab": {
        "colour_function": conv.oklab_to_srgb,
        "coordinate_ranges": (
            (0.0, 1.0),
            (-0.5, 0.5),
            (-0.5, 0.5),
        ),
        "steps": (0.01, 0.01, 0.01),
    },

    "hsl": {
        "colour_function": conv.hsl_to_srgb,
        "coordinate_ranges": (
            (0.0, 1.0),
            (0.0, 1.0),
            (0.0, 1.0),
        ),
        "steps": (0.01, 0.01, 0.01),
    },

    "hsv": {
        "colour_function": conv.hsv_to_srgb,
        "coordinate_ranges": (
            (0.0, 1.0),
            (0.0, 1.0),
            (0.0, 1.0),
        ),
        "steps": (0.01, 0.01, 0.01),
    },

    "oklch": {
        "colour_function": conv.oklch_to_srgb,
        "coordinate_ranges": (
            (0.0, 1.0),
            (0.0, 0.5),
            (0.0, 360.0),
        ),
        "steps": (0.01, 0.01, 1.0),
    },
}

SRGB_GAMUT_WIREFRAME_XYZ = (
    gamut.generate_srgb_wireframe_xyz()
)

# Independent slider positions for each colour space.
plane_positions = {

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

OKLCH_SEAM_CONNECTOR_COLOUR = (
    0.45,
    0.45,
    0.45,
)


# ==========================================
# Colour calculations
# ==========================================

def get_waypoint_hex_colours():
    """Generate display colours from canonical XYZ waypoints."""

    return [
        conv.xyz_to_hex(colour)
        for colour in waypoints
    ]


def is_valid_hex(colour):
    """Check whether a colour is a valid six-digit hex value."""

    if len(colour) != 7 or not colour.startswith("#"):
        return False

    try:
        int(colour[1:], 16)
        return True
    except ValueError:
        return False


def get_contrasting_text_colour(colour):
    """Return black or white, depending on colour luminance."""

    # Convert sRGB values to linear RGB.
    linear_rgb = conv.srgb_to_linear(conv.hex_to_srgb(colour))

    # Calculate relative luminance.
    luminance = (
        0.2126 * linear_rgb[0]
        + 0.7152 * linear_rgb[1]
        + 0.0722 * linear_rgb[2]
    )

    # Select whichever text colour gives better contrast.
    black_contrast = (luminance + 0.05) / 0.05
    white_contrast = 1.05 / (luminance + 0.05)

    if black_contrast >= white_contrast:
        return "#000000"

    return "#ffffff"


# ==========================================
# Waypoint rendering
# ==========================================

def render_waypoints():
    """Rebuild the waypoint list from the Python data."""

    waypoint_list = document.querySelector("#waypoint-list")

    html = ""

    waypoints_hex = get_waypoint_hex_colours()

    for index, colour in enumerate(waypoints_hex):

        number = index + 1
        text_colour = get_contrasting_text_colour(colour)

        html += f"""
            <div class="waypoint-item" data-index="{index}" draggable="true">

                <span class="drag-handle"
                    title="Drag to reorder">
                    ⠿
                </span>

                <span class="waypoint-number"
                      style="background-color: {colour};
                             color: {text_colour};">
                    {number}
                </span>

                <label class="colour-picker-control"
                       title="Choose waypoint colour">

                    <svg viewBox="0 0 24 24"
                         class="colour-picker-icon"
                         aria-hidden="true">

                        <path d="M14.5 6.5L17.5 9.5
                                 M13 8L5 16
                                 L4 20
                                 L8 19
                                 L16 11"/>

                        <path d="M14.5 6.5L16 5
                                 C17.5 3.5 19 3.5 20 4.5
                                 C21 5.5 21 7 19.5 8.5
                                 L18 10"/>

                        <circle cx="6.5" cy="17.5" r="1"
                                fill="currentColor"
                                stroke="none"/>

                    </svg>

                    <input
                        type="color"
                        class="waypoint-colour-picker"
                        value="{colour}"
                        aria-label="Waypoint {number} colour"
                    >

                </label>

                <input
                    type="text"
                    class="waypoint-hex-input"
                    value="{colour}"
                    maxlength="7"
                    spellcheck="false"
                    aria-label="Waypoint {number} hexadecimal colour"
                >

                <button
                    type="button"
                    class="delete-waypoint"
                    data-action="delete"
                    data-index="{index}"
                    title="Delete waypoint"
                >
                    ×
                </button>

            </div>
        """

        # Add an insertion button between waypoints.
        if index < len(waypoints) - 1:
            html += f"""
                <div class="waypoint-insertion">

                    <button
                        type="button"
                        class="insert-waypoint"
                        data-action="insert"
                        data-index="{index + 1}"
                        title="Insert waypoint here"
                    >
                        +
                    </button>

                </div>
            """

    waypoint_list.innerHTML = html

    # The last remaining waypoint cannot be deleted.
    delete_buttons = waypoint_list.querySelectorAll(
        ".delete-waypoint"
    )

    if len(waypoints) == 1:
        delete_buttons[0].disabled = True

    render_updates()


# ==========================================
# Add waypoints
# ==========================================

def add_waypoint(index):
    """Insert a new waypoint at the specified position."""

    index = max(0, min(index, len(waypoints)))

    waypoints.insert(index, conv.hex_to_xyz("#808080"))

    render_waypoints()


@when("click", "#add-waypoint-top")
def add_waypoint_top(event):
    """Add a waypoint at the beginning."""

    add_waypoint(0)


@when("click", "#add-waypoint-bottom")
def add_waypoint_bottom(event):
    """Add a waypoint at the end."""

    add_waypoint(len(waypoints))


# ==========================================
# Waypoint button events
# ==========================================

@when("click", "#waypoint-list")
def waypoint_button_clicked(event):
    """Handle insertion and deletion buttons."""

    button = event.target.closest("[data-action]")

    if is_none(button):
        return

    action = button.dataset.action
    index = int(button.dataset.index)

    if action == "insert":
        add_waypoint(index)

    elif action == "delete":

        if len(waypoints) > 1:
            waypoints.pop(index)
            render_waypoints()


# ==========================================
# Waypoint input events
# ==========================================

@when("change", "#waypoint-list")
def waypoint_input_changed(event):
    """Handle colour picker and hexadecimal input changes."""

    target = event.target

    waypoint_item = target.closest(".waypoint-item")

    if is_none(waypoint_item):
        return

    index = int(waypoint_item.dataset.index)

    if target.classList.contains("waypoint-colour-picker"):

        colour = target.value.lower()

        waypoints[index] = conv.hex_to_xyz(colour)

        hex_input = waypoint_item.querySelector(
            ".waypoint-hex-input"
        )

        hex_input.value = colour
        hex_input.classList.remove("invalid")

        update_waypoint_swatch(waypoint_item, colour)
        render_updates()

    elif target.classList.contains("waypoint-hex-input"):

        colour = target.value.strip().lower()

        if is_valid_hex(colour):

            waypoints[index] = conv.hex_to_xyz(colour)

            picker = waypoint_item.querySelector(
                ".waypoint-colour-picker"
            )

            picker.value = colour

            target.classList.remove("invalid")

            update_waypoint_swatch(waypoint_item, colour)
            render_updates()

        else:
            target.classList.add("invalid")


def update_waypoint_swatch(waypoint_item, colour):
    """Update a waypoint's colour swatch and text contrast."""

    swatch = waypoint_item.querySelector(".waypoint-number")

    text_colour = get_contrasting_text_colour(colour)

    swatch.style.backgroundColor = colour
    swatch.style.color = text_colour


# ==========================================
# Drag and drop
# ==========================================

dragged_index = None


@when("dragstart", "#waypoint-list")
def waypoint_drag_start(event):
    """Record which waypoint is being dragged."""

    global dragged_index

    item = event.target.closest(".waypoint-item")

    if is_none(item):
        return

    dragged_index = int(item.dataset.index)

    item.classList.add("dragging")

    event.dataTransfer.effectAllowed = "move"
    event.dataTransfer.setData("text/plain", str(dragged_index))


@when("dragover", "#waypoint-list")
def waypoint_drag_over(event):
    """Allow dropping inside the waypoint list."""

    event.preventDefault()

    target = event.target.closest(".waypoint-item")

    if is_none(target):
        return

    # Remove previous indicators.
    items = document.querySelectorAll(".waypoint-item")

    for item in items:
        item.classList.remove("drag-over")
        item.classList.remove("drag-over-above")
        item.classList.remove("drag-over-below")

    # Determine whether the pointer is in the upper or lower half.
    rect = target.getBoundingClientRect()

    pointer_y = event.clientY
    midpoint = rect.top + rect.height / 2

    target.classList.add("drag-over")

    if pointer_y < midpoint:
        target.classList.add("drag-over-above")
    else:
        target.classList.add("drag-over-below")

    event.dataTransfer.dropEffect = "move"


@when("drop", "#waypoint-list")
def waypoint_drop(event):
    """Move the dragged waypoint to its new position."""

    global dragged_index

    event.preventDefault()

    if dragged_index is None:
        return

    target = event.target.closest(".waypoint-item")

    if is_none(target):
        dragged_index = None
        render_waypoints()
        return

    target_index = int(target.dataset.index)

    rect = target.getBoundingClientRect()
    midpoint = rect.top + rect.height / 2

    # Determine insertion position.
    insert_after = event.clientY >= midpoint

    if insert_after:
        target_index += 1

    colour = waypoints.pop(dragged_index)

    # Account for removal shifting subsequent indices.
    if target_index > dragged_index:
        target_index -= 1

    waypoints.insert(target_index, colour)

    dragged_index = None

    render_waypoints()


@when("dragend", "#waypoint-list")
def waypoint_drag_end(event):
    """Clean up drag styling."""

    global dragged_index

    dragged_index = None

    items = document.querySelectorAll(".waypoint-item")

    for item in items:
        item.classList.remove("dragging")
        item.classList.remove("drag-over")
        item.classList.remove("drag-over-above")
        item.classList.remove("drag-over-below")


# ==========================================
# Chromaticity diagram
# ==========================================

def generate_chromaticity_data():
    """Generate data for the CIE 1931 chromaticity diagram."""

    wavelengths, spectral_xy = al.load_spectral_locus()

    # Convert spectral locus coordinates into separate arrays.
    spectral_x = [point[0] for point in spectral_xy]
    spectral_y = [point[1] for point in spectral_xy]

    # Convert waypoint colours to chromaticity coordinates.
    waypoint_xy = []

    for colour in waypoints:
        xy = conv.xyz_to_xy(colour)

        waypoint_xy.append(xy)

    background = generate_chromaticity_background()

    return {
        "spectral_x": spectral_x,
        "spectral_y": spectral_y,
        "wavelengths": list(wavelengths),
        "waypoint_x": [point[0] for point in waypoint_xy],
        "waypoint_y": [point[1] for point in waypoint_xy],
        "waypoint_colours": get_waypoint_hex_colours(),
        "background": background,
    }


def generate_chromaticity_background(width=320, height=360):
    """Generate an RGBA image of the CIE 1931 chromaticity diagram."""

    wavelengths, spectral_xy = al.load_spectral_locus()

    # Close the polygon using the line of purples.
    polygon = list(spectral_xy) + [spectral_xy[0]]

    x_min, x_max = 0.0, 0.8
    y_min, y_max = 0.0, 0.9

    dx = (x_max - x_min) / (width - 1)
    dy = (y_max - y_min) / (height - 1)

    # Neutral background outside the chromaticity boundary.
    background = []

    for iy in range(height):

        # Rows are generated from top to bottom.
        y = y_max - iy * dy

        row = []

        # Find intersections between this scanline and polygon edges.
        intersections = []

        for i in range(len(polygon) - 1):

            x1, y1 = polygon[i]
            x2, y2 = polygon[i + 1]

            if (y1 <= y < y2) or (y2 <= y < y1):

                x_intersection = (
                    x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                )

                intersections.append(x_intersection)

        intersections.sort()

        # Generate RGB values for each pixel.
        for ix in range(width):

            x = x_min + ix * dx

            # Check whether this pixel lies inside the polygon.
            inside = any(
                intersections[j] <= x <= intersections[j + 1]
                for j in range(0, len(intersections) - 1, 2)
            )

            if not inside or y <= 0:

                # Fully transparent pixel outside the chromaticity boundary.
                row.append([0, 0, 0, 0])
                continue

            # Convert xyY to XYZ, assuming Y = 1.
            X = x / y
            Y = 1.0
            Z = (1.0 - x - y) / y

            xyz = (X, Y, Z)

            # Convert XYZ to linear sRGB.
            linear_rgb = conv.xyz_to_linear_srgb(xyz)

            # Remove negative RGB components.
            linear_rgb = tuple(
                max(0.0, channel)
                for channel in linear_rgb
            )

            # Normalise the largest channel to 1.
            maximum = max(linear_rgb)

            if maximum > 0:
                linear_rgb = tuple(
                    channel / maximum
                    for channel in linear_rgb
                )

            # Convert normalised linear RGB to sRGB.
            rgb = conv.linear_to_srgb(linear_rgb)

            # Convert to 8-bit RGB.
            pixel = [
                round(channel * 255)
                for channel in rgb
            ]

            row.append(pixel + [255])

        background.append(row)

    return {
        "rgb": background,
        "width": width,
        "height": height,
        "x0": x_min,
        "dx": dx,
        "y0": y_max,
        "dy": -dy,
    }


def render_chromaticity_diagram(samples=None):
    """Initialise or update the chromaticity diagram."""

    global chromaticity_initialized

    if samples is None:
        samples = interpolate_palette(
            waypoints,
            method=interpolation_method
        )

    if not chromaticity_initialized:

        data = generate_chromaticity_data()

        dynamic_data = generate_chromaticity_waypoint_data(samples)
        data.update(dynamic_data)

        js_data = js.JSON.parse(json.dumps(data))

        js.window.renderChromaticityDiagram(js_data)

        chromaticity_initialized = True

    else:

        data = generate_chromaticity_waypoint_data(samples)

        js_data = js.JSON.parse(json.dumps(data))

        js.window.updateChromaticityWaypoints(js_data)


def generate_chromaticity_waypoint_data(samples=None):
    """Generate dynamic waypoint and interpolation coordinates."""

    waypoint_xy = []

    for colour in waypoints:
        xy = conv.xyz_to_xy(colour)

        waypoint_xy.append(xy)

    data = {
        "waypoint_x": [point[0] for point in waypoint_xy],
        "waypoint_y": [point[1] for point in waypoint_xy],
        "waypoint_colours": get_waypoint_hex_colours(),
    }

    # Convert interpolated samples to chromaticity coordinates.
    if samples is not None:

        interpolation_xy = []

        for position, colour in samples:
            xy = conv.xyz_to_xy(colour)
            interpolation_xy.append(xy)

        data["interpolation_x"] = [
            point[0] if point is not None else None
            for point in interpolation_xy
        ]

        data["interpolation_y"] = [
            point[1] if point is not None else None
            for point in interpolation_xy
        ]

    return data


# ==========================================
# 3D viewer
# ==========================================


def replace_oklch_path_segments(
    path_points,
    path_colours,
):
    """
    Split OKLCh interpolation path segments at the hue seam.

    path_points:
        Consecutive XYZ-derived OKLCh viewer coordinates.

    path_colours:
        Existing display colours, one per path segment.

    Returns:
        Replacement segments in Plotly-ready format.
    """

    result = []

    for i in range(len(path_points) - 1):

        segment = {
            "points": [
                path_points[i],
                path_points[i + 1],
            ],
            "colour": path_colours[i],
        }

        replacements = gamut.replace_periodic_segment(
            segment,
            mode="split_connector",
            new_colour=OKLCH_SEAM_CONNECTOR_COLOUR,
            axis=2,
            minimum=0.0,
            maximum=360.0,
        )

        result.extend(replacements)

    return result


def generate_gamut_wireframe_data(colour_space):
    """Generate gamut wireframe coordinates for a 3D viewer."""

    convert = conv.get_conv_func_from_xyz(colour_space)

    # HSL and HSV are based on the selected RGB gamut.
    if colour_space in ("hsl", "hsv"):
        convert_point = lambda point: convert(
            point,
            clip=True
        )
    else:
        convert_point = convert

    transformed = gamut.transform_wireframe(
        SRGB_GAMUT_WIREFRAME_XYZ,
        convert_point
    )

    if colour_space == "oklch":

        transformed = [
            replacement
            for segment in transformed
            for replacement in gamut.replace_periodic_segment(
                segment,
                mode="split",
                axis=2,
                minimum=0.0,
                maximum=360.0,
            )
        ]

    return transformed


def generate_colourspace_data(samples, colour_space):
    """Generate waypoint and interpolation data for a 3D colour space."""

    convert = conv.get_conv_func_from_xyz(colour_space)
    if colour_space in ("hsl", "hsv"):
        kwargs = {"clip": True}
    else:
        kwargs = {}
    waypoint_values = [convert(colour, **kwargs) for colour in waypoints]
    interpolation_values = [
        convert(colour, **kwargs) for position, colour in samples]

    data = {
        "waypoint_x": [point[0] for point in waypoint_values],
        "waypoint_y": [point[1] for point in waypoint_values],
        "waypoint_z": [point[2] for point in waypoint_values],
        "waypoint_colours": get_waypoint_hex_colours(),

        "interpolation_x": [point[0] for point in interpolation_values],
        "interpolation_y": [point[1] for point in interpolation_values],
        "interpolation_z": [point[2] for point in interpolation_values],
        "interpolation_colours": [
            conv.xyz_to_hex(colour) for position, colour in samples],
    }

    # Prepare individually coloured interpolation segments.
    interpolation_segments = []

    for i in range(len(interpolation_values) - 1):
        segment = {
            "points": [
                interpolation_values[i],
                interpolation_values[i + 1],
            ],
            "colour": data["interpolation_colours"][i],
        }

        if colour_space == "oklch":
            replacements = gamut.replace_periodic_segment(
                segment,
                mode="split_connector",
                new_colour="#777777",
                axis=2,
                minimum=0.0,
                maximum=360.0,
            )
            interpolation_segments.extend(replacements)
        elif colour_space in ("hsl", "hsv"):
            replacements = gamut.replace_periodic_segment(
                segment,
                mode="split_connector",
                new_colour="#777777",
                axis=0,
                minimum=0.0,
                maximum=1.0,
            )
            interpolation_segments.extend(replacements)

        else:
            interpolation_segments.append(segment)

    data["interpolation_segments"] = interpolation_segments

    config = PLANE_CONFIG[colour_space]

    data["planes"] = generate_coordinate_planes(
        colour_function=config["colour_function"],
        resolution=50,
        positions=plane_positions[colour_space],
        coordinate_ranges=config["coordinate_ranges"],
    )
    data["gamut_wireframe"] = generate_gamut_wireframe_data(
        colour_space
    )
    return data


def generate_plane(
    plane,
    position,
    colour_function,
    resolution=50,
    coordinate_ranges=((0.0, 1.0), (0.0, 1.0), (0.0, 1.0)),
):
    """Generate a coloured coordinate plane."""

    # Identify the two varying axes and the fixed axis.
    plane_axes = {
        "xy": (0, 1, 2),
        "xz": (0, 2, 1),
        "yz": (1, 2, 0),
    }

    if plane not in plane_axes:
        raise ValueError(f"Invalid plane: {plane}")

    u_axis, v_axis, fixed_axis = plane_axes[plane]

    def generate_values(axis):
        minimum, maximum = coordinate_ranges[axis]

        return [
            minimum + i / (resolution - 1) * (maximum - minimum)
            for i in range(resolution)
        ]

    u_values = generate_values(u_axis)
    v_values = generate_values(v_axis)

    x = []
    y = []
    z = []
    colours = []

    for v in v_values:
        for u in u_values:

            point = [0.0, 0.0, 0.0]

            point[u_axis] = u
            point[v_axis] = v
            point[fixed_axis] = position

            point = tuple(point)

            x.append(point[0])
            y.append(point[1])
            z.append(point[2])

            rgb = colour_function(point)

            colours.append(conv.srgb_to_hex(rgb))

    i_indices = []
    j_indices = []
    k_indices = []

    for row in range(resolution - 1):
        for col in range(resolution - 1):

            p00 = row * resolution + col
            p10 = p00 + 1
            p01 = p00 + resolution
            p11 = p01 + 1

            i_indices.extend([p00, p10])
            j_indices.extend([p10, p11])
            k_indices.extend([p01, p01])

    return {
        "x": x,
        "y": y,
        "z": z,
        "i": i_indices,
        "j": j_indices,
        "k": k_indices,
        "colours": colours,
    }


def generate_coordinate_planes(
    colour_function,
    resolution=50,
    positions=None,
    coordinate_ranges=((0.0, 1.0), (0.0, 1.0), (0.0, 1.0)),
):
    """Generate three coloured orthogonal coordinate planes."""

    if resolution < 2:
        raise ValueError("Resolution must be at least 2.")

    if positions is None:
        positions = {
            "xy": 0.0,
            "xz": 0.0,
            "yz": 0.0,
        }

    return {
        name: generate_plane(
            name,
            positions[name],
            colour_function=colour_function,
            resolution=resolution,
            coordinate_ranges=coordinate_ranges,
        )
        for name in ("xy", "xz", "yz")
    }


def update_coordinate_plane(name, position):

    if name not in ("xy", "xz", "yz"):
        raise ValueError(f"Invalid plane: {name}")

    config = PLANE_CONFIG[selected_colourspace]

    plane = generate_plane(
        name,
        position,
        colour_function=config["colour_function"],
        coordinate_ranges=config["coordinate_ranges"],
    )

    js_plane = js.JSON.parse(json.dumps(plane))

    plane_indices = {
        "xy": 0,
        "xz": 1,
        "yz": 2,
    }

    js.window.updatePlane(
        plane_indices[name],
        js_plane
    )


@when("change", "#xy-plane-slider")
@when("change", "#xz-plane-slider")
@when("change", "#yz-plane-slider")
def on_plane_slider_change(event):

    slider_id = event.target.id

    plane_names = {
        "xy-plane-slider": "xy",
        "xz-plane-slider": "xz",
        "yz-plane-slider": "yz",
    }

    plane_name = plane_names[slider_id]
    position = float(event.target.value)

    plane_positions[selected_colourspace][plane_name] = position

    update_coordinate_plane(plane_name, position)


def configure_plane_controls(colour_space):

    controls = document.getElementById("plane-controls")

    if colour_space == "xy":
        controls.style.display = "none"
        return

    controls.style.display = ""

    config = PLANE_CONFIG[colour_space]
    ranges = config["coordinate_ranges"]
    steps = config["steps"]

    labels = {

        "rgb": (
            "RG plane (fixed B)",
            "RB plane (fixed G)",
            "GB plane (fixed R)",
        ),

        "cielab": (
            "L*a* plane (fixed b*)",
            "L*b* plane (fixed a*)",
            "a*b* plane (fixed L*)",
        ),

        "oklab": (
            "La plane (fixed b)",
            "Lb plane (fixed a)",
            "ab plane (fixed L)",
        ),

        "hsl": (
            "HS plane (fixed L)",
            "HL plane (fixed S)",
            "SL plane (fixed H)",
        ),

        "hsv": (
            "HS plane (fixed V)",
            "HV plane (fixed S)",
            "SV plane (fixed H)",
        ),

        "oklch": (
            "LC plane (fixed h)",
            "Lh plane (fixed C)",
            "Ch plane (fixed L)",
        ),
    }

    plane_settings = {
        "xy": (2, labels[colour_space][0]),
        "xz": (1, labels[colour_space][1]),
        "yz": (0, labels[colour_space][2]),
    }

    for name, (axis, label) in plane_settings.items():

        slider = document.getElementById(
            f"{name}-plane-slider"
        )

        minimum, maximum = ranges[axis]

        slider.setAttribute("min", str(minimum))
        slider.setAttribute("max", str(maximum))
        slider.setAttribute("step", str(steps[axis]))

        slider.value = str(plane_positions[colour_space][name])

        slider.previousElementSibling.textContent = label


# ==========================================
# Palette preview
# ==========================================

def render_palette_representation(
    samples,
    waypoint_colours,
    gradient_id,
    markers_id,
    swatches_id
):
    """Render one palette representation. Both samples and
    waypoint_colours assumed in hex."""

    gradient = document.querySelector(f"#{gradient_id}")
    markers = document.querySelector(f"#{markers_id}")
    swatches = document.querySelector(f"#{swatches_id}")

    # Construct CSS gradient stops.
    gradient_stops = [
        f"{colour} {position:.4f}%"
        for position, colour in samples
    ]

    gradient.style.background = (
        "linear-gradient(to right, "
        + ", ".join(gradient_stops)
        + ")"
    )

    # Construct waypoint markers and swatches.
    marker_html = ""
    swatch_html = ""

    for index, colour in enumerate(waypoint_colours):

        position = (
            index / (len(waypoint_colours) - 1) * 100
            if len(waypoint_colours) > 1
            else 0
        )

        marker_html += f"""
            <div
                class="palette-waypoint-marker"
                style="left: {position}%"
            ></div>
        """

        swatch_html += f"""
            <div
                class="palette-waypoint-swatch"
                style="
                    left: {position}%;
                    background-color: {colour};
                "
                title="Waypoint {index + 1}: {colour}"
            ></div>
        """

    markers.innerHTML = marker_html
    swatches.innerHTML = swatch_html


def render_palette_preview_base(model, samples):
    """The samples should be in hex (conv matrices assume this)"""
    funcs = {
        "grayscale": vision.to_grayscale,
        "protanopia": vision.simulate_protanopia,
        "deuteranopia": vision.simulate_deuteranopia,
        "tritanopia": vision.simulate_tritanopia,
    }
    samples = [
        (position, funcs[model](colour))
        for position, colour in samples
    ]

    adj_waypoints = [
        funcs[model](colour) for colour in get_waypoint_hex_colours()]

    render_palette_representation(
        samples,
        adj_waypoints,
        f"{model}-gradient",
        f"{model}-waypoint-markers",
        f"{model}-waypoint-swatches",
    )


def render_palette_preview():
    """Render all palette representations."""

    # Generate the interpolated palette only once.
    samples = interpolate_palette(
        waypoints,
        method=interpolation_method
    )
    display_samples = [
        (position, conv.xyz_to_hex(colour)) for position, colour in samples]

    # Normal-vision representation.
    render_palette_representation(
        display_samples,  # must be hex!
        get_waypoint_hex_colours(),  # must be hex!
        "palette-gradient",
        "palette-waypoint-markers",
        "palette-waypoint-swatches"
    )

    # Grayscale representation.
    render_palette_preview_base("grayscale", display_samples)

    # Protanopia representation.
    render_palette_preview_base("protanopia", display_samples)

    # Deuteranopia representation
    render_palette_preview_base("deuteranopia", display_samples)

    # Tritanopia representation.
    render_palette_preview_base("tritanopia", display_samples)

    return samples


# ==========================================
# Interpolation method selection
# ==========================================

@when("change", "#interpolation-method")
def interpolation_method_changed(event):
    """Handle changes to the selected interpolation method."""

    global interpolation_method

    interpolation_method = event.target.value

    render_updates()


# ==========================================
# 3D viewer method selection
# ==========================================

@when("change", "#colour-space-selector")
def colourspace_changed(event):

    global selected_colourspace
    global chromaticity_initialized

    selected_colourspace = event.target.value
    configure_plane_controls(selected_colourspace)

    # Force reinitialisation when returning to chromaticity.
    if selected_colourspace == "xy":
        chromaticity_initialized = False

    render_updates()


# ==========================================
# Renderer updates
# ==========================================

def render_updates():
    samples = render_palette_preview()
    if selected_colourspace == "xy":
        js.window.setActiveColourspace("xy")
        render_chromaticity_diagram(samples)

    else:
        data = generate_colourspace_data(
            samples,
            selected_colourspace
        )
        print(
            "PYTHON GAMUT:",
            "gamut_wireframe" in data,
            len(data.get("gamut_wireframe", []))
        )
        js_data = js.JSON.parse(json.dumps(data))

        print(
            "SERIALISED GAMUT:",
            js_data.gamut_wireframe
        )

        js.window.renderSelectedColourspace(
            selected_colourspace,
            js_data
        )


# ==========================================
# export button
# ==========================================

async def export_shareable_link(event=None):

    query_string = uc.generate_url_parameters(
        waypoints=get_waypoint_hex_colours(),
        viewer=selected_colourspace,
        interpolator=interpolation_method,
        plane_positions=plane_positions,
    )

    success = await js.exportPigmatorLink(query_string)

    if success:
        print("PIGMATOR link copied to clipboard.")
    else:
        print("Could not copy PIGMATOR link.")


# ==========================================
# Initialisation functions
# ==========================================

def initialise_application():
    """
    Initialise PIGMATOR using URL configuration where supplied.
    """

    global waypoints
    global interpolation_method
    global selected_colourspace
    global plane_positions
    global chromaticity_initialized

    # Read the browser URL query string.
    query_string = str(js.window.location.search)

    # Parse configuration.
    try:
        config = uc.parse_url_config(
            query_string=query_string,
            plane_defaults=plane_positions,
            plane_config=PLANE_CONFIG,
            default_viewer="xy",
            default_interpolator="srgb",
        )

    except ValueError as error:
        print(f"URL configuration error: {error}")
        print("Using default PIGMATOR configuration.")
        return initialise_default_configuration()

    # Apply palette if supplied.
    if config["waypoints"] is not None:
        waypoints = config["waypoints"]

    # Apply interpolation and viewer.
    interpolation_method = config["interpolator"]
    selected_colourspace = config["viewer"]

    # Apply plane positions.
    plane_positions = config["plane_positions"]

    # Update HTML selectors.
    document.getElementById(
        "interpolation-method"
    ).value = interpolation_method

    document.getElementById(
        "colour-space-selector"
    ).value = selected_colourspace

    # Display parser warnings.
    for warning in config["warnings"]:
        print(f"URL configuration warning: {warning}")

    # Initialise the interface.
    initialise_default_configuration()


def initialise_default_configuration():
    """Initialise the application using its existing defaults."""

    global chromaticity_initialized

    chromaticity_initialized = False

    configure_plane_controls(selected_colourspace)
    render_waypoints()


# ==========================================
# Initialisation
# ==========================================

initialise_application()
