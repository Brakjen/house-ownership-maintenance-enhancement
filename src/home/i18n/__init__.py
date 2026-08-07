"""Localization support for the user-facing interface.

Slice 0 ships a single language, Norwegian (Nynorsk). Strings live in
:mod:`home.i18n.nn` and are looked up by key via :func:`t`, keeping wording
consistent and leaving a clean seam for additional languages later.
"""

from __future__ import annotations

from home.i18n.nn import STRINGS


def t(key: str) -> str:
    """Look up a user-facing string by key.

    Args:
        key: The string key (for example ``"nav.home"``).

    Returns:
        str: The Nynorsk string for the key, or the key itself if it is missing
        (so a missing translation is visible rather than crashing the page).
    """
    return STRINGS.get(key, key)
