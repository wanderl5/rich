from .default_styles import DEFAULT_STYLES
from .style import Style
from .theme import Theme

LIGHT_STYLES = {
    "warning": Style(color="yellow"),
    "error": Style(color="red", bold=True),
    "success": Style(color="green"),
    "info": Style(color="blue"),
    "logging.level.debug": Style(color="green"),
    "logging.level.info": Style(color="blue"),
    "logging.level.warning": Style(color="yellow"),
    "logging.level.error": Style(color="red", bold=True),
    "logging.level.critical": Style(color="red", bold=True, reverse=True),
    "repr.str": Style(color="green"),
    "repr.number": Style(color="cyan", bold=True),
    "repr.bool_true": Style(color="bright_green", italic=True),
    "repr.bool_false": Style(color="bright_red", italic=True),
    "repr.none": Style(color="magenta", italic=True),
    "bar.back": Style(color="grey23"),
    "bar.complete": Style(color="rgb(249,38,114)"),
    "bar.finished": Style(color="rgb(114,156,31)"),
    "bar.pulse": Style(color="rgb(249,38,114)"),
    "progress.spinner": Style(color="green"),
    "status.spinner": Style(color="green"),
    "rule.line": Style(color="bright_green"),
    "prompt.choices": Style(color="magenta", bold=True),
    "prompt.default": Style(color="cyan", bold=True),
    "prompt.invalid": Style(color="red"),
}

DARK_STYLES = {
    "warning": Style(color="bright_yellow"),
    "error": Style(color="bright_red", bold=True),
    "success": Style(color="bright_green"),
    "info": Style(color="bright_blue"),
    "logging.level.debug": Style(color="bright_green"),
    "logging.level.info": Style(color="bright_blue"),
    "logging.level.warning": Style(color="bright_yellow"),
    "logging.level.error": Style(color="bright_red", bold=True),
    "logging.level.critical": Style(color="bright_red", bold=True, reverse=True),
    "repr.str": Style(color="bright_green"),
    "repr.number": Style(color="bright_cyan", bold=True),
    "repr.bool_true": Style(color="bright_green", italic=True),
    "repr.bool_false": Style(color="bright_red", italic=True),
    "repr.none": Style(color="bright_magenta", italic=True),
    "bar.back": Style(color="grey23"),
    "bar.complete": Style(color="rgb(249,38,114)"),
    "bar.finished": Style(color="rgb(114,156,31)"),
    "bar.pulse": Style(color="rgb(249,38,114)"),
    "progress.spinner": Style(color="bright_green"),
    "status.spinner": Style(color="bright_green"),
    "rule.line": Style(color="bright_green"),
    "prompt.choices": Style(color="bright_magenta", bold=True),
    "prompt.default": Style(color="bright_cyan", bold=True),
    "prompt.invalid": Style(color="bright_red"),
}

DEFAULT = Theme(DEFAULT_STYLES)
LIGHT = Theme(LIGHT_STYLES)
DARK = Theme(DARK_STYLES)
