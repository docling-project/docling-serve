"""Let HTTP sources reach selected private addresses.

docling-core refuses to fetch an HTTP source whose host resolves to an address
that is not globally routable (SSRF protection). Its ``allowed_private_ips``
setting, read from ``DOCLINGCORE_ALLOWED_PRIVATE_IPS``, lists the exceptions.
``DOCLING_SERVE_ALLOWED_PRIVATE_IPS`` adds to that list, so operators configure
it like every other docling-serve setting (comma-separated or JSON, env var or
config file).
"""

import ipaddress
import logging

from docling_core.utils.settings import settings as docling_core_settings

_log = logging.getLogger(__name__)

# Ranges whose exposure deserves a warning: they reach the server itself or,
# for link-local, the cloud instance metadata service (169.254.169.254).
_SENSITIVE_NETWORKS = {
    "loopback": [
        ipaddress.ip_network("127.0.0.0/8"),
        ipaddress.ip_network("::1/128"),
    ],
    "link-local": [
        ipaddress.ip_network("169.254.0.0/16"),
        ipaddress.ip_network("fe80::/10"),
    ],
}


def _sensitive_kinds(entry: str) -> list[str]:
    network = ipaddress.ip_network(entry, strict=False)
    return [
        kind
        for kind, networks in _SENSITIVE_NETWORKS.items()
        if any(
            network.version == sensitive.version and network.overlaps(sensitive)
            for sensitive in networks
        )
    ]


def apply_allowed_private_ips(entries: list[str] | None) -> list[str]:
    """Add ``entries`` to docling-core's private IP allowlist.

    Entries already in the allowlist are kept once, so calling this again (for
    instance once per app instance) changes nothing.

    Returns:
        The resulting docling-core allowlist.
    """
    current = list(docling_core_settings.allowed_private_ips)
    merged = current + [entry for entry in entries or [] if entry not in current]
    docling_core_settings.allowed_private_ips = merged

    if not entries:
        return merged

    _log.warning(
        "HTTP sources may be fetched from these private addresses: %s",
        ", ".join(merged),
    )
    for entry in entries:
        kinds = _sensitive_kinds(entry)
        if kinds:
            _log.warning(
                "allowed_private_ips entry %r includes %s addresses; requests "
                "can make the server fetch from them.",
                entry,
                " and ".join(kinds),
            )
    return merged
