#!/usr/bin/env python3
"""Generate Sony ZV-E10 PP10 look LUTs with Python's standard library.

Run python3 tools/camera_bridge/generate_luts.py to write the six cubes.
The input is normalized BT.2020 RGB using the standard ARIB STD-B67 HLG
transfer. Sony's PP10 preset uses HLG2. This generator applies the standard
HLG curve directly to the normalized RGB code values supplied by the editor.
The masters and Natural Fresh output display-referred Rec.709 for a gamma 2.4
display (BT.1886 at ideal black). The three original HLG looks retain their
BT.709 OETF. Feed the LUT decoded HLG RGB before any SDR conversion.
"""

from itertools import product
from math import exp, log
from pathlib import Path
from typing import NamedTuple


LUT_SIZE = 33
OUTPUT_DIR = Path(__file__).resolve().parent / "luts"

# ITU-R BT.2100 Table 5 (HLG). Work in relative display light with black
# at zero and nominal 1000 cd/m² peak normalized to one.
HLG_A = 0.17883277
HLG_B = 1.0 - 4.0 * HLG_A
HLG_C = 0.5 - HLG_A * log(4.0 * HLG_A)
HLG_SYSTEM_GAMMA = 1.2
BT2020_LUMA = (0.2627, 0.6780, 0.0593)

# BT.709 XYZ-to-RGB multiplied by BT.2020 RGB-to-XYZ. Both use D65.
BT2020_TO_BT709 = (
    (1.660491002108434, -0.587641138788550, -0.072849863319885),
    (-0.124550474521591, 1.132899897125960, -0.008349422604369),
    (-0.018150763354905, -0.100578898008007, 1.118729661362913),
)
BT709_LUMA = (0.212639005871510, 0.715168678767756, 0.072192315360734)

RGB = tuple[float, float, float]


class Look(NamedTuple):
    name: str
    midtone_gain: float
    toe_strength: float
    shoulder_start: float
    saturation: float
    split_tone: bool = False
    master_shadow_cool: float | None = None
    natural_fresh: bool = False

    @property
    def uses_gamma_24(self) -> bool:
        return self.master_shadow_cool is not None or self.natural_fresh


LOOKS = (
    Look("HLG Clean", midtone_gain=5.50, toe_strength=0.12, shoulder_start=0.48, saturation=1.00),
    Look(
        "HLG Cinematic",
        midtone_gain=5.35,
        toe_strength=0.38,
        shoulder_start=0.46,
        saturation=1.04,
        split_tone=True,
    ),
    Look("HLG Youtube", midtone_gain=6.15, toe_strength=0.23, shoulder_start=0.51, saturation=1.07),
    Look(
        "Master Studio",
        midtone_gain=4.85,
        toe_strength=0.15,
        shoulder_start=0.33,
        saturation=0.98,
        master_shadow_cool=0.045,
    ),
    Look(
        "Master Film",
        midtone_gain=4.95,
        toe_strength=0.53,
        shoulder_start=0.34,
        saturation=1.02,
        master_shadow_cool=0.20,
    ),
    Look(
        "Natural Fresh",
        midtone_gain=4.80,
        toe_strength=0.035,
        shoulder_start=0.16,
        saturation=1.00,
        natural_fresh=True,
    ),
)


def dot(rgb: RGB, weights: RGB) -> float:
    return rgb[0] * weights[0] + rgb[1] * weights[1] + rgb[2] * weights[2]


def inverse_hlg_oetf(code: float) -> float:
    if code <= 0.5:
        return code**2 / 3.0
    return (exp((code - HLG_C) / HLG_A) + HLG_B) / 12.0


def hlg_scene_to_linear_709(scene_rgb: RGB) -> RGB:
    scene_luma = dot(scene_rgb, BT2020_LUMA)
    ootf_gain = scene_luma ** (HLG_SYSTEM_GAMMA - 1.0)
    display_rgb = tuple(value * ootf_gain for value in scene_rgb)
    return tuple(dot(display_rgb, row) for row in BT2020_TO_BT709)


def smoothstep(start: float, end: float, value: float) -> float:
    t = max(0.0, min(1.0, (value - start) / (end - start)))
    return t * t * (3.0 - 2.0 * t)


def soft_knee(value: float, start: float) -> float:
    """Join a unit-slope segment to a Reinhard shoulder approaching one."""
    if value <= start:
        return value
    excess = value - start
    headroom = 1.0 - start
    return start + headroom * (excess / (headroom + excess))


def bt709_oetf(value: float) -> float:
    if value < 0.018:
        return 4.5 * value
    return 1.099 * value**0.45 - 0.099


def grade_master_chroma(rgb: RGB, luma: float, mapped: float, saturation: float, shadow_cool: float) -> RGB:
    # Relative channel differences separate the cream knit, beige wall and
    # amber practical even when exposure changes. Work before gamut compression.
    rg = (rgb[0] - rgb[1]) / luma
    gb = (rgb[1] - rgb[2]) / luma
    gold = smoothstep(0.24, 0.59, rg) * smoothstep(0.39, 0.56, gb)
    yellow_cast = smoothstep(0.02, 0.20, gb) * (1.0 - smoothstep(0.63, 0.95, gb))
    yellow_cast *= smoothstep(-0.70, -0.32, rg) * (1.0 - gold)

    # Muted yellow-green fabric and paint need more correction than skin.
    # Bring them toward cream; leave a red-green difference in cheeks and lips.
    cream = yellow_cast * (1.0 - smoothstep(0.05, 0.30, rg))
    rg += cream * (0.23 * gb - rg)
    gb *= 1.0 - 0.42 * yellow_cast - 0.31 * cream

    # Fade chroma into black, with a small blue bias below facial midtones.
    shadow = 1.0 - smoothstep(0.008, 0.14, mapped)
    highlight = smoothstep(0.30, 0.85, mapped)
    saturation *= 1.0 - 0.87 * shadow * (1.0 - gold)
    saturation *= 1.0 - 0.33 * highlight * (1.0 - gold)
    rg *= saturation
    gb = gb * saturation - shadow_cool * shadow * (1.0 - gold)

    # Reconstruct chroma with zero Rec.709 luminance so the shoulder survives.
    green = BT709_LUMA[2] * gb - BT709_LUMA[0] * rg
    return (mapped * (green + rg), mapped * green, mapped * (green - gb))


def grade_natural_fresh(rgb: RGB, luma: float, toe: float, shoulder: float) -> tuple[float, RGB]:
    """Match the PP10 frame to the lit cheek, cream shirt and hanging ivy in the reference."""
    rg = (rgb[0] - rgb[1]) / luma
    gb = (rgb[1] - rgb[2]) / luma
    ambient = 1.0 - smoothstep(0.015, 0.14, luma)
    leaf = smoothstep(0.56, 1.06, gb - 0.45 * rg + 0.24 * ambient)
    leaf *= 1.0 - smoothstep(-0.20, 0.25, rg)
    skin = smoothstep(-0.25, 0.52, rg)
    yellow = max(0.0, gb)
    warm = yellow / (yellow + 0.10) * (1.0 - leaf)
    warm *= 1.0 - 0.70 * smoothstep(0.60, 1.30, gb)

    # Lift shaded foliage while holding black. Keep density in the key-lit cheek.
    shadow = toe / (toe + 0.008) / (1.0 + toe / 0.105) ** 2
    mapped = soft_knee(toe * (1.0 + (0.95 + 2.15 * leaf) * shadow), shoulder)
    density = smoothstep(0.14, 0.48, mapped)
    mapped -= 1.15 * warm * skin * density * mapped**1.6 * (1.0 - mapped)

    # The lit knit and skin share a yellow cast. Red-green separation is
    # stronger in skin, allowing a peach correction while keeping the knit cream.
    cast = 0.32 * (1.0 - ambient * (1.0 - skin) ** 2) - 0.14 * ambient * (1.0 - skin)
    peach = 0.66 - 1.30 * (min(rg, 0.85) - 0.32)
    rg += warm * (cast + skin * peach) - 0.16 * leaf
    gb -= warm * (0.48 - 0.22 * skin)
    green = BT709_LUMA[2] * gb - BT709_LUMA[0] * rg
    return mapped, (mapped * (green + rg), mapped * green, mapped * (green - gb))


def apply_look(rgb: RGB, look: Look) -> RGB:
    luma = dot(rgb, BT709_LUMA)
    if luma <= 0.0:
        return (0.0, 0.0, 0.0)

    exposed = luma * look.midtone_gain
    toe = exposed * (1.0 - look.toe_strength / (1.0 + exposed / 0.08))
    if look.natural_fresh:
        mapped, (red, green, blue) = grade_natural_fresh(rgb, luma, toe, look.shoulder_start)
    else:
        mapped = soft_knee(toe, look.shoulder_start)
        if look.master_shadow_cool is not None:
            red, green, blue = grade_master_chroma(rgb, luma, mapped, look.saturation, look.master_shadow_cool)
        else:
            saturation = look.saturation * (1.0 - 0.24 * smoothstep(0.55, 0.96, mapped))
            chroma_scale = mapped / luma * saturation
            red, green, blue = ((value - luma) * chroma_scale for value in rgb)

    if look.split_tone:
        cool = 1.0 - smoothstep(0.025, 0.24, mapped)
        warm = smoothstep(0.22, 0.70, mapped) * (1.0 - smoothstep(0.86, 0.96, mapped))
        red_shift = mapped * (0.045 * warm - 0.035 * cool)
        blue_shift = mapped * (0.090 * cool - 0.075 * warm)
        red_weight, green_weight, blue_weight = BT709_LUMA
        red += red_shift
        green -= (red_weight * red_shift + blue_weight * blue_shift) / green_weight
        blue += blue_shift

    # Measure chroma against the Rec.709 boundary along this hue direction.
    # A soft knee brings negative and over-range channels into gamut together.
    chroma = (red, green, blue)
    boundary_ratio = max(max(chroma) / (1.0 - mapped), -min(chroma) / mapped)
    knee = 0.72 if look.master_shadow_cool is not None else 0.80
    if boundary_ratio > knee:
        compression = soft_knee(boundary_ratio, knee) / boundary_ratio
        chroma = tuple(value * compression for value in chroma)

    if look.uses_gamma_24:
        return tuple(max(0.0, min(1.0, mapped + value)) ** (1.0 / 2.4) for value in chroma)
    return tuple(max(0.0, min(1.0, bt709_oetf(mapped + value))) for value in chroma)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    samples = [inverse_hlg_oetf(index / (LUT_SIZE - 1)) for index in range(LUT_SIZE)]
    # itertools.product advances the rightmost item first (.cube order is R, G, B).
    grid = [hlg_scene_to_linear_709((r, g, b)) for b, g, r in product(samples, repeat=3)]

    for look in LOOKS:
        filename = look.name.lower().replace(" ", "_")
        path = OUTPUT_DIR / f"studio_{filename}.cube"
        with path.open("w", encoding="ascii", newline="\n") as cube:
            if look.uses_gamma_24:
                cube.write("# Decoded full-range BT.2020 / ARIB STD-B67 HLG RGB -> Rec.709 / gamma 2.4 SDR\n")
                setup = "Sony ZV-E10 PP10" if look.natural_fresh else "Sony ZV-E10 PP10, 5000 K key"
                cube.write(f"# {setup}. Apply once before any HLG-to-SDR conversion.\n")
            else:
                cube.write("# BT.2020 / ARIB STD-B67 HLG to BT.709 / BT.1886 viewing\n")
            cube.write(f'TITLE "Studio {look.name}"\n')
            cube.write(f"LUT_3D_SIZE {LUT_SIZE}\n\n")
            for rgb in grid:
                red, green, blue = apply_look(rgb, look)
                cube.write(f"{red:.6f} {green:.6f} {blue:.6f}\n")
        print(f"Wrote {path} ({len(grid):,} samples)")


if __name__ == "__main__":
    main()
