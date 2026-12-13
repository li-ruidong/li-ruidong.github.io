"""Shared validation and HTML formatting. No network or third-party packages."""
import html
import re
from urllib.parse import urlsplit


def require(condition, message):
    if not condition:
        raise ValueError(message)


def esc(text):
    return html.escape(str(text), quote=True)


def slug(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", value),
            f"Invalid id: {value!r}")
    return value


def url(value):
    """Only accept explicit web links, site paths and page fragments."""
    require(isinstance(value, str) and value and not re.search(r"[\s\\\x00-\x1f]", value),
            f"Invalid URL: {value!r}")
    parts = urlsplit(value)
    local = value.startswith(("/", "#")) and not value.startswith("//")
    remote = parts.scheme in {"https", "http"} and parts.hostname and not parts.username
    require(local or remote, f"Expected /path or https:// URL: {value}")
    return esc(value)


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def month(value):
    value = str(value)
    require(re.fullmatch(r"[12]\d{3}(?:-(?:0[1-9]|1[0-2]))?", value),
            f"Expected YYYY or YYYY-MM, got {value!r}")
    return value if len(value) == 4 else f"{MONTHS[int(value[5:])-1]} {value[:4]}"
