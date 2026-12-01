"""Undo-step names in the interface language.

Commands and macros name themselves in English (the core knows nothing about
the interface language, and code compares some of these names). The Edit
menu and the toolbar tooltips show them through :func:`command_label`.
"""

from __future__ import annotations

import re

from ui.i18n import tr

# English pattern → catalog template; the groups fill the template's {0}, {1}.
_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"^Assign structure to (.+)$"), "Assign structure to {0}"),
    (re.compile(r"^Add peak (.+)$"), "Add peak {0}"),
    (re.compile(r"^Delete peak (.+)$"), "Delete peak {0}"),
    (re.compile(r"^Delete (\d+) peaks$"), "Delete {0} peaks"),
    (re.compile(r'^Assign "(.+)" to (.+)$'), 'Assign "{0}" to {1}'),
    (re.compile(r'^Remove "(.+)" from (.+)$'), 'Remove "{0}" from {1}'),
    (re.compile(r"^Edit vibration text for (.+)$"), "Edit vibration text for {0}"),
)


def command_label(text: str) -> str:
    """The undo-step name *text* in the active language."""
    if not text:
        return ""
    for pattern, template in _PATTERNS:
        match = pattern.match(text)
        if match:
            return tr(template).format(*match.groups())
    return tr(text)
