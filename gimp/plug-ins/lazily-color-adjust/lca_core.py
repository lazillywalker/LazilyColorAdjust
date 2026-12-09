# SPDX-License-Identifier: MIT
"""LazilyColorAdjust color math and validation; standard library only."""
from dataclasses import dataclass
from datetime import datetime
import json
import math
from pathlib import Path
from lca_i18n import _

COLOR_IDS = ('red', 'green', 'blue', 'cyan', 'magenta', 'yellow', 'gray')
CORNERS = {'gray': 0, 'blue': 1, 'green': 2, 'cyan': 3,
           'red': 4, 'magenta': 5, 'yellow': 6}
MAX_BYTES = 100_000


class ProfileError(ValueError):
    pass


@dataclass(frozen=True)
class Profile:
    factors: dict
    densities: dict
    printer: str
    adjusted_at: str


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProfileError(_("Duplicate JSON keys."))
        result[key] = value
    return result


def parse_profile(text):
    if not isinstance(text, str) or len(text.encode('utf-8')) > MAX_BYTES:
        raise ProfileError(_("Choose a JSON file of 100 KB or less."))
    try:
        p = json.loads(text, object_pairs_hook=_unique_object,
                       parse_constant=lambda _value: (_ for _ in ()).throw(ProfileError(_("The profile contains a non-finite number."))))
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise ProfileError(_("Could not read the JSON. Choose a profile saved by LazilyColorAdjust.")) from exc
    if not isinstance(p, dict) or p.get('app') != 'LazilyColorAdjust':
        raise ProfileError(_("This is not a LazilyColorAdjust profile."))
    if (type(p.get('schemaVersion')) is not int or p['schemaVersion'] != 1
            or p.get('method') != 'linear-density-ratio-v1'
            or p.get('colorSpace') != 'sRGB' or p.get('baselineDensity') != 60):
        raise ProfileError(_("Unsupported correction method."))
    when = p.get('adjustedAt')
    try:
        if not isinstance(when, str) or 'T' not in when:
            raise ValueError()
        date = datetime.fromisoformat(when.replace('Z', '+00:00'))
        if date.tzinfo is None:
            raise ValueError()
    except ValueError as exc:
        raise ProfileError(_("Invalid calibration date.")) from exc
    meta = p.get('metadata')
    if not isinstance(meta, dict) or any(not isinstance(meta.get(k), str) or len(meta[k]) > 200
                                         for k in ('printer', 'paper', 'quality')):
        raise ProfileError(_("Invalid print settings."))
    rows = p.get('colors')
    if not isinstance(rows, list) or len(rows) != 7:
        raise ProfileError(_("Correction values for all seven colors are required."))
    factors, densities = {}, {}
    for row in rows:
        if not isinstance(row, dict):
            raise ProfileError(_("Invalid color entry."))
        key = row.get('id')
        if not isinstance(key, str) or key not in COLOR_IDS or key in factors:
            raise ProfileError(_("Color entries are missing or duplicated."))
        density, stored = row.get('selectedDensity'), row.get('correctionFactor')
        if density is None:
            raise ProfileError(_("Some colors are unmeasured. Calibrate all seven colors and save the profile again."))
        if type(density) is not int or not 20 <= density <= 100:
            raise ProfileError(_("The selected density is out of range."))
        expected = 60 / density
        if type(stored) not in (float, int) or not math.isfinite(stored) or abs(stored - expected) > 1e-6:
            raise ProfileError(_("Selected densities and correction factors do not match."))
        factors[key], densities[key] = expected, density
    return Profile(factors, densities, meta['printer'], when)


def load_profile(path):
    try:
        with Path(path).open('rb') as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ProfileError(_("Choose a JSON file of 100 KB or less."))
        return parse_profile(raw.decode('utf-8-sig'))
    except (OSError, UnicodeError) as exc:
        raise ProfileError(_("Could not open the JSON. Check the file location and text encoding.")) from exc


def make_lut(profile):
    """Eight corrected RGB cube corners, using the previous photo experiment."""
    lut = [None] * 8
    lut[7] = (1.0, 1.0, 1.0)
    for key, vertex in CORNERS.items():
        k = profile.factors[key]
        lut[vertex] = tuple(max(0.0, min(1.0, 1 - k * (1 - ((vertex >> shift) & 1))))
                            for shift in (2, 1, 0))
    return tuple(lut)


def transform_rgb(r, g, b, lut):
    """Encoded sRGB in [0,1]; tetrahedral interpolation around neutral diagonal."""
    if r >= g:
        if g >= b:
            hi, mid, lo, primary, secondary = r, g, b, 4, 6
        elif r >= b:
            hi, mid, lo, primary, secondary = r, b, g, 4, 5
        else:
            hi, mid, lo, primary, secondary = b, r, g, 1, 5
    elif r >= b:
        hi, mid, lo, primary, secondary = g, r, b, 2, 6
    elif g >= b:
        hi, mid, lo, primary, secondary = g, b, r, 2, 3
    else:
        hi, mid, lo, primary, secondary = b, g, r, 1, 3
    weights = (1 - hi, hi - mid, mid - lo, lo)
    corners = (lut[0], lut[primary], lut[secondary], lut[7])
    return tuple(sum(weights[n] * corners[n][channel] for n in range(4))
                 for channel in range(3))


def transform_rgba_u8(data, lut):
    """Preserve alpha byte-for-byte. No Pillow/NumPy dependency in GIMP."""
    if len(data) % 4:
        raise ValueError(_("Invalid RGBA buffer size."))
    out = bytearray(data)
    for i in range(0, len(out), 4):
        r, g, b = transform_rgb(out[i] / 255, out[i+1] / 255, out[i+2] / 255, lut)
        out[i], out[i+1], out[i+2] = round(r*255), round(g*255), round(b*255)
    return bytes(out)
