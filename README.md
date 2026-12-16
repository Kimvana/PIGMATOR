# PIGMATOR


Page can be visited here [kimvana.github.io/PIGMATOR](kimvana.github.io/PIGMATOR)



## saved states in URL

States can now be exported using the export button at the top of the site.


general format:
`https://kimvana.github.io/PIGMATOR/?parameter1=value1&parameter2=value2`
There's no limit to the amount of parameters, but github does impose a ~8000 character limit for the url.

formatting:
- Parameters are separated by `&`.
- Palette colours are separated by `;`.
- Standard URL percent-encoding is supported (e.g. `%3B` for `;`).
- Duplicate parameters are rejected.
- Unknown viewers and interpolation methods fall back to defaults with warnings.
- Invalid plane positions fall back to defaults with warnings.
- Invalid palettes produce configuration errors.


### available parameters

#### 1. Viewer

Parameter: `viewer`

| Value | Viewer |
| --- | --- |
| `xy` | CIE 1931 xy |
| `rgb` | RGB |
| `cielab` | CIELAB |
| `oklab` | OKLab |
| `hsl` | HSL |
| `hsv` | HSV |
| `oklch` | OKLCh |


Default: `xy`

Example: `?viewer=cielab`

#### 2. Interpolation

Parameter: `interpolator`

| Value | Method |
| --- | --- |
| `srgb` | sRGB |
| `linrgb` | Linear RGB |
| `hsv` | HSV |
| `hsl` | HSL |
| `oklab` | OKLab |
| `cielab` | CIELAB |
| `oklch` | OKLCh |


Default: `srgb`

Example: `?interpolator=oklab`

#### 3. Palette

Two parameters are required:

- `type`: colour representation.
- `colors`: semicolon-separated palette colours.

Colours are specified in waypoint order. Components within each colour are comma-separated. Numeric values support decimal notation

| Type | Format | Component ranges |
| --- | --- | --- |
| `hex` | `RRGGBB` | Six hexadecimal digits, no `#` |
| `rgb` | `R,G,B` | 0–255 |
| `rgb01` | `R,G,B` | 0–1 |
| `hsl` | `H,S,L` | 0–360, 0–100, 0–100 |
| `hsv` | `H,S,V` | 0–360, 0–100, 0–100 |
| `oklab` | `L,a,b` | Finite numeric values |
| `cielab` | `L,a,b` | Finite numeric values; D65 |
| `xyz` | `X,Y,Z` | Finite numeric values |
| `oklch` | `L,C,h` | Finite numeric values |

Examples:

text

```text
?type=hex&colors=ff0000;00ff00;0000ff
?type=rgb&colors=255,0,0;0,255,0;0,0,255
?type=rgb01&colors=1,0,0;0,1,0;0,0,1
?type=hsl&colors=0,100,50;120,100,50
?type=hsv&colors=0,100,100;120,100,100
?type=oklab&colors=0.627955,0.224863,0.125846
?type=cielab&colors=53.2408,80.0925,67.2032
?type=xyz&colors=0.4124564,0.2126729,0.0193339
?type=oklch&colors=0.627955,0.2577,29.21
```


#### 4. Coordinate-plane positions

Parameter naming convention:

text

```text
plane_<colourspace>_<plane>
```

| Parameter | Fixed coordinate | Valid range |
| --- | --- | --- |
| `plane_rgb_xy` | B | 0 to 1 |
| `plane_rgb_xz` | G | 0 to 1 |
| `plane_rgb_yz` | R | 0 to 1 |
| `plane_cielab_xy` | b\* | −128 to 127 |
| `plane_cielab_xz` | a\* | −128 to 127 |
| `plane_cielab_yz` | L\* | 0 to 100 |
| `plane_oklab_xy` | b | −0.5 to 0.5 |
| `plane_oklab_xz` | a | −0.5 to 0.5 |
| `plane_oklab_yz` | L | 0 to 1 |
| `plane_hsl_xy` | H | 0 to 1 |
| `plane_hsl_xz` | S | 0 to 1 |
| `plane_hsl_yz` | L | 0 to 1 |
| `plane_hsv_xy` | H | 0 to 1 |
| `plane_hsv_xz` | S | 0 to 1 |
| `plane_hsv_yz` | V | 0 to 1 |
| `plane_oklch_xy` | L | 0 to 1 |
| `plane_oklch_xz` | C | 0 to 0.5 |
| `plane_oklch_yz` | h | 0 to 360 |

Default positions:

| Viewer | XY | XZ | YZ |
| --- | --- | --- | --- |
| RGB | 0 | 0 | 0 |
| CIELAB | -127 | -127 | 0 |
| OKLab | -0.5 | -0.5 | 0 |
| HSL | 0 | 0 | 0 |
| HSV | 0 | 0 | 0 |
| OKLCh | 0 | 0.2 | 0.5 |

Example:

text

```text
?viewer=cielab&plane_cielab_xy=25&plane_cielab_yz=60
```

#### 5\. Combined example

text

```text
https://kimvana.github.io/PIGMATOR/?viewer=cielab&interpolator=oklab&type=hex&colors=ff0000;00ff00;0000ff&plane_cielab_xy=25&plane_cielab_yz=60
```
