"""
There's two types of functions here. The primary functions contain the
actual logic (matrices, equations, etc) and are marked with a comment.

The secondary functions (unmarked) chain multiple others (primary or
secondary) together to allow more different steps.
"""

import colorsys
import math


# ==========================================
# helper functions
# ==========================================

def real_cbrt(value):
    """Calculate the real cube root, including negative values."""

    return math.copysign(
        abs(value) ** (1 / 3),
        value
    )


def get_conv_func_to_xyz(method):
    match method:
        case "srgb" | "rgb":
            return srgb_to_xyz
        case "linrgb":
            return linear_rgb_to_xyz
        case "hsv":
            return hsv_to_xyz
        case "hsl":
            return hsl_to_xyz
        case "oklab":
            return oklab_to_xyz
        case "cielab":
            return cielab_to_xyz
        case "oklch":
            return oklch_to_xyz
        case _:
            raise ValueError(
                f"Unsupported interpolation method: {method}"
            )


def get_conv_func_from_xyz(method):
    match method:
        case "srgb" | "rgb":
            return xyz_to_srgb
        case "linrgb":
            return xyz_to_linear_srgb
        case "hsv":
            return xyz_to_hsv
        case "hsl":
            return xyz_to_hsl
        case "oklab":
            return xyz_to_oklab
        case "cielab":
            return xyz_to_cielab
        case "oklch":
            return xyz_to_oklch
        case _:
            raise ValueError(
                f"Unsupported interpolation method: {method}"
            )


# ==========================================
# sRGB conversion
# ==========================================

# ---------- RGB <-> RGB ----------

# primary!
def hex_to_srgb(colour):
    """Convert a hexadecimal colour to encoded sRGB values."""

    return tuple(
        int(colour[i:i + 2], 16) / 255
        for i in (1, 3, 5)
    )


# primary!
def srgb_to_hex(rgb):
    """Convert encoded sRGB values to a hexadecimal colour. Clips!!"""

    # Clip values to the sRGB display gamut.
    rgb = tuple(
        max(0.0, min(1.0, channel))
        for channel in rgb
    )

    return "#" + "".join(
        f"{round(channel * 255):02x}"
        for channel in rgb
    )


# primary!
def srgb_to_linear(rgb):
    """Convert extended encoded sRGB to extended linear RGB."""

    def decode(channel):

        sign = -1.0 if channel < 0 else 1.0
        channel = abs(channel)

        if channel <= 0.04045:
            linear = channel / 12.92
        else:
            linear = ((channel + 0.055) / 1.055) ** 2.4

        return sign * linear

    return tuple(decode(channel) for channel in rgb)


# primary!
def linear_to_srgb(rgb):
    """Convert extended linear RGB to extended encoded sRGB."""

    def encode(channel):

        sign = -1.0 if channel < 0 else 1.0
        channel = abs(channel)

        if channel <= 0.0031308:
            encoded = 12.92 * channel
        else:
            encoded = (
                1.055 * channel ** (1 / 2.4) - 0.055
            )

        return sign * encoded

    return tuple(encode(channel) for channel in rgb)


# ---------- RGB <-> XYZ ----------

def hex_to_xyz(colour):
    """Convert hexadecimal sRGB to CIE XYZ D65."""

    return srgb_to_xyz(hex_to_srgb(colour))


def xyz_to_hex(xyz):
    """Convert XYZ to clipped hexadecimal sRGB for display."""

    return srgb_to_hex(xyz_to_srgb(xyz))


def srgb_to_xyz(rgb):
    """Convert encoded sRGB to CIE XYZ D65."""

    return linear_rgb_to_xyz(srgb_to_linear(rgb))


def xyz_to_srgb(xyz):
    """Convert CIE XYZ D65 to extended encoded sRGB."""

    return linear_to_srgb(xyz_to_linear_srgb(xyz))


# primary!
def linear_rgb_to_xyz(rgb):
    """Convert linear sRGB to CIE XYZ D65."""

    matrix = (
        (0.4124564, 0.3575761, 0.1804375),
        (0.2126729, 0.7151522, 0.0721750),
        (0.0193339, 0.1191920, 0.9503041),
    )

    return tuple(
        sum(row[i] * rgb[i] for i in range(3))
        for row in matrix
    )


# primary!
def xyz_to_linear_srgb(xyz):
    """Convert CIE XYZ D65 to extended linear sRGB."""

    matrix = (
        ( 3.2404542, -1.5371385, -0.4985314),
        (-0.9692660,  1.8760108,  0.0415560),
        ( 0.0556434, -0.2040259,  1.0572252),
    )

    return tuple(
        sum(row[i] * xyz[i] for i in range(3))
        for row in matrix
    )


# ==========================================
# HSV/L conversion
# ==========================================

# primary!
def srgb_to_hsv(rgb):
    r, g, b = rgb
    return colorsys.rgb_to_hsv(r, g, b)


# primary!
def hsv_to_srgb(hsv):
    h, s, v = hsv
    return colorsys.hsv_to_rgb(h, s, v)


def hsv_to_xyz(hsv):
    return srgb_to_xyz(hsv_to_srgb(hsv))


def xyz_to_hsv(xyz, clip=False):
    srgb = xyz_to_srgb(xyz)

    if clip:
        srgb = tuple(
            max(0.0, min(1.0, channel))
            for channel in srgb
        )

    return srgb_to_hsv(srgb)


# primary!
def srgb_to_hsl(rgb):
    r, g, b = rgb
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return (h, s, l)


# primary!
def hsl_to_srgb(hsl):
    h, s, l = hsl
    return colorsys.hls_to_rgb(h, l, s)


def hsl_to_xyz(hsl):
    return srgb_to_xyz(hsl_to_srgb(hsl))


def xyz_to_hsl(xyz, clip=False):
    srgb = xyz_to_srgb(xyz)

    if clip:
        srgb = tuple(
            max(0.0, min(1.0, channel))
            for channel in srgb
        )

    return srgb_to_hsl(srgb)


# ==========================================
# OKLab conversion
# ==========================================

def xyz_to_oklab(xyz):
    """Convert CIE XYZ D65 to extended OKLab."""

    return linear_rgb_to_oklab(xyz_to_linear_srgb(xyz))


def oklab_to_xyz(lab):
    """Convert extended OKLab to CIE XYZ D65."""

    return linear_rgb_to_xyz(oklab_to_linear_rgb(lab))


# primary!
def linear_rgb_to_oklab(rgb):
    """Convert linear RGB to OKLab."""

    r, g, b = rgb

    l = (
        0.4122214708 * r
        + 0.5363325363 * g
        + 0.0514459929 * b
    )

    m = (
        0.2119034982 * r
        + 0.6806995451 * g
        + 0.1073969566 * b
    )

    s = (
        0.0883024619 * r
        + 0.2817188376 * g
        + 0.6299787005 * b
    )

    l_ = real_cbrt(l)
    m_ = real_cbrt(m)
    s_ = real_cbrt(s)

    L = (
        0.2104542553 * l_
        + 0.7936177850 * m_
        - 0.0040720468 * s_
    )

    a = (
        1.9779984951 * l_
        - 2.4285922050 * m_
        + 0.4505937099 * s_
    )

    b = (
        0.0259040371 * l_
        + 0.7827717662 * m_
        - 0.8086757660 * s_
    )

    return L, a, b


# primary!
def oklab_to_linear_rgb(lab):
    """Convert OKLab to linear RGB."""

    L, a, b = lab

    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b

    l = l_ ** 3
    m = m_ ** 3
    s = s_ ** 3

    r = (
        4.0767416621 * l
        - 3.3077115913 * m
        + 0.2309699292 * s
    )

    g = (
        -1.2684380046 * l
        + 2.6097574011 * m
        - 0.3413193965 * s
    )

    b = (
        -0.0041960863 * l
        - 0.7034186147 * m
        + 1.7076147010 * s
    )

    return r, g, b


def srgb_to_oklab(rgb):
    """Convert encoded sRGB to OKLab."""

    return linear_rgb_to_oklab(srgb_to_linear(rgb))


def oklab_to_srgb(lab):
    """Convert OKLab to encoded sRGB."""

    return linear_to_srgb(oklab_to_linear_rgb(lab))


# ==========================================
# OKLCh conversion
# ==========================================

def oklab_to_oklch(lab):
    """Convert OKLab to OKLCh."""

    L, a, b = lab

    C = math.sqrt(a ** 2 + b ** 2)

    if C < 1e-12:
        h = 0.0
    else:
        h = math.degrees(math.atan2(b, a)) % 360

    return L, C, h


def oklch_to_oklab(lch):
    """Convert OKLCh to OKLab."""

    L, C, h = lch

    angle = math.radians(h)

    a = C * math.cos(angle)
    b = C * math.sin(angle)

    return L, a, b


def xyz_to_oklch(xyz):
    """Convert CIE XYZ D65 to OKLCh."""

    return oklab_to_oklch(xyz_to_oklab(xyz))


def oklch_to_xyz(lch):
    """Convert OKLCh to CIE XYZ D65."""

    return oklab_to_xyz(oklch_to_oklab(lch))


def oklch_to_srgb(lch):
    """Convert OKLCh to extended encoded sRGB."""

    return xyz_to_srgb(oklch_to_xyz(lch))


# ==========================================
# XYZ conversion
# ==========================================

# primary!
def xyz_to_xy(xyz):
    """Convert CIE XYZ to CIE 1931 xy chromaticity coordinates."""

    X, Y, Z = xyz
    total = X + Y + Z

    if total == 0:
        return None

    x = X / total
    y = Y / total

    return x, y


# ==========================================
# CIELAB conversion
# ==========================================

# primary!
def xyz_to_cielab(xyz):
    """Convert CIE XYZ to CIELAB using the D65 reference white."""

    X, Y, Z = xyz

    # D65 reference white
    Xn = 0.95047
    Yn = 1.00000
    Zn = 1.08883

    delta = 6 / 29

    def f(t):
        if t > delta ** 3:
            return t ** (1 / 3)

        return t / (3 * delta ** 2) + 4 / 29

    fx = f(X / Xn)
    fy = f(Y / Yn)
    fz = f(Z / Zn)

    L = 116 * fy - 16
    a = 500 * (fx - fy)
    b = 200 * (fy - fz)

    return L, a, b


# primary!
def cielab_to_xyz(lab):
    """Convert CIELAB to CIE XYZ using the D65 reference white."""

    L, a, b = lab

    Xn = 0.95047
    Yn = 1.00000
    Zn = 1.08883

    delta = 6 / 29

    fy = (L + 16) / 116
    fx = fy + a / 500
    fz = fy - b / 200

    def f_inv(t):
        if t > delta:
            return t ** 3

        return 3 * delta ** 2 * (t - 4 / 29)

    X = Xn * f_inv(fx)
    Y = Yn * f_inv(fy)
    Z = Zn * f_inv(fz)

    return X, Y, Z


def srgb_to_cielab(rgb):
    """Convert encoded sRGB to CIELAB."""

    return xyz_to_cielab(srgb_to_xyz(rgb))


def cielab_to_srgb(lab):
    """Convert CIELAB (D65) to gamma-encoded sRGB."""

    return xyz_to_srgb(cielab_to_xyz(lab))
