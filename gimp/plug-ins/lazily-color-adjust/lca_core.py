# SPDX-License-Identifier: MIT
"""LazilyColorAdjust color math and validation; standard library only."""
from dataclasses import dataclass
from datetime import datetime
import json
import math
from pathlib import Path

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
            raise ProfileError('JSONの項目が重複しています。')
        result[key] = value
    return result


def parse_profile(text):
    if not isinstance(text, str) or len(text.encode('utf-8')) > MAX_BYTES:
        raise ProfileError('100KB以下のJSONを選んでください。')
    try:
        p = json.loads(text, object_pairs_hook=_unique_object,
                       parse_constant=lambda _: (_ for _ in ()).throw(ProfileError('有限でない数値があります。')))
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise ProfileError('JSONを読み取れません。LazilyColorAdjustで保存したJSONを選んでください。') from exc
    if not isinstance(p, dict) or p.get('app') != 'LazilyColorAdjust':
        raise ProfileError('LazilyColorAdjustのJSONではありません。')
    if (type(p.get('schemaVersion')) is not int or p['schemaVersion'] != 1
            or p.get('method') != 'linear-density-ratio-v1'
            or p.get('colorSpace') != 'sRGB' or p.get('baselineDensity') != 60):
        raise ProfileError('対応していない補正方式です。')
    when = p.get('adjustedAt')
    try:
        if not isinstance(when, str) or 'T' not in when:
            raise ValueError()
        date = datetime.fromisoformat(when.replace('Z', '+00:00'))
        if date.tzinfo is None:
            raise ValueError()
    except ValueError as exc:
        raise ProfileError('調整日時が正しくありません。') from exc
    meta = p.get('metadata')
    if not isinstance(meta, dict) or any(not isinstance(meta.get(k), str) or len(meta[k]) > 200
                                         for k in ('printer', 'paper', 'quality')):
        raise ProfileError('印刷条件の形式が正しくありません。')
    rows = p.get('colors')
    if not isinstance(rows, list) or len(rows) != 7:
        raise ProfileError('7色分の補正値が必要です。')
    factors, densities = {}, {}
    for row in rows:
        if not isinstance(row, dict):
            raise ProfileError('色の情報が正しくありません。')
        key = row.get('id')
        if not isinstance(key, str) or key not in COLOR_IDS or key in factors:
            raise ProfileError('色の情報が不足または重複しています。')
        density, stored = row.get('selectedDensity'), row.get('correctionFactor')
        if density is None:
            raise ProfileError('未測定の色があります。7色すべてを調整してから保存してください。')
        if type(density) is not int or not 20 <= density <= 100:
            raise ProfileError('濃さの値が範囲外です。')
        expected = 60 / density
        if type(stored) not in (float, int) or not math.isfinite(stored) or abs(stored - expected) > 1e-6:
            raise ProfileError('選択した濃さと補正係数が一致しません。')
        factors[key], densities[key] = expected, density
    return Profile(factors, densities, meta['printer'], when)


def load_profile(path):
    try:
        with Path(path).open('rb') as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ProfileError('100KB以下のJSONを選んでください。')
        return parse_profile(raw.decode('utf-8-sig'))
    except (OSError, UnicodeError) as exc:
        raise ProfileError('JSONを開けません。保存場所と文字コードを確認してください。') from exc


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
        raise ValueError('RGBAバッファのサイズが正しくありません。')
    out = bytearray(data)
    for i in range(0, len(out), 4):
        r, g, b = transform_rgb(out[i] / 255, out[i+1] / 255, out[i+2] / 255, lut)
        out[i], out[i+1], out[i+2] = round(r*255), round(g*255), round(b*255)
    return bytes(out)
