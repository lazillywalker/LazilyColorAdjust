# SPDX-License-Identifier: MIT
"""Standard gettext catalogs, matching GIMP's display language."""
import gettext
from pathlib import Path

DOMAIN = 'lazily-color-adjust'
LOCALE_DIR = Path(__file__).resolve().parent / 'locale'
_translation = gettext.translation(DOMAIN, localedir=str(LOCALE_DIR), fallback=True)
_ = _translation.gettext
