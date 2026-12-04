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

_log = logging.getLogger(__name__)

_IPNetwork = ipaddress.IPv4Network | ipaddress.IPv6Network

# Ranges whose exposure deserves a warning, by what they reach.
_SENSITIVE_NETWORKS: dict[str, list[_IPNetwork]] = {
    "loopback": [
        ipaddress.ip_network("127.0.0.0/8"),
        ipaddress.ip_network("::1/128"),
    ],
    # 0.0.0.0 and :: connect to the local host on Linux.
    "unspecified (reaches the local host)": [
        ipaddress.ip_network("0.0.0.0/32"),
        ipaddress.ip_network("::/128"),
    ],
    # Holds the AWS, GCP and Azure metadata service at 169.254.169.254.
    "link-local (cloud metadata services)": [
        ipaddress.ip_network("169.254.0.0/16"),
        ipaddress.ip_network("fe80::/10"),
    ],
    # Metadata services outside link-local.
    "cloud metadata service": [
        ipaddress.ip_network("fd00:ec2::254/128"),  # AWS over IPv6
        ipaddress.ip_network("100.100.100.200/32"),  # Alibaba Cloud
        ipaddress.ip_network("192.0.0.192/32"),  # Oracle Cloud
    ],
}

HOSTNAME_HINT = (
    "hostnames are not supported; list the IP address or subnet the host "
    "resolves to (see 'HTTP sources on private networks' in "
    "docs/configuration.md)"
)


def normalize_entry(entry: str) -> str:
    """Return ``entry`` as a network in CIDR form, e.g. ``10.0.0.5/32``.

    docling-core logs a warning on every fetch for an entry that is not in this
    form, so entries are stored normalized.

    Raises:
        ValueError: ``entry`` is not an IP address or CIDR range, or it has
            host bits set (``172.28.5.0/16``), which usually is a typo.
    """
    entry = entry.strip()
    try:
        return str(ipaddress.ip_network(entry, strict=True))
    except ValueError:
        pass
    try:
        widened = ipaddress.ip_network(entry, strict=False)
    except ValueError:
        raise ValueError(
            f"allowed_private_ips entry {entry!r} is not an IP address or CIDR "
            f"range: {HOSTNAME_HINT}."
        ) from None
    host = ipaddress.ip_interface(entry).ip
    raise ValueError(
        f"allowed_private_ips entry {entry!r} has host bits set; write "
        f"{str(widened)!r} for the whole network or '{host}' for the single "
        "address."
    )


def _sensitive_kinds(network: _IPNetwork) -> list[str]:
    return [
        kind
        for kind, networks in _SENSITIVE_NETWORKS.items()
        if any(
            network.version == sensitive.version and network.overlaps(sensitive)
            for sensitive in networks
        )
    ]


def _as_network(entry: str) -> _IPNetwork | None:
    try:
        return ipaddress.ip_network(entry.strip(), strict=False)
    except ValueError:
        return None


def apply_allowed_private_ips(entries: list[str] | None) -> list[str]:
    """Add ``entries`` to docling-core's private IP allowlist.

    An entry whose network is already in the allowlist is not added again, so
    calling this again (for instance once per app instance) changes nothing.

    Returns:
        The resulting docling-core allowlist.
    """
    # Imported here rather than at module level: settings.py imports this
    # module for normalize_entry, and settings must stay importable without
    # docling-core (the container image test imports it from a dev-only env).
    from docling_core.utils.settings import settings as docling_core_settings

    merged = list(docling_core_settings.allowed_private_ips)
    present = {_as_network(entry) for entry in merged} - {None}
    for entry in entries or []:
        network = ipaddress.ip_network(entry.strip(), strict=False)
        if network not in present:
            merged.append(str(network))
            present.add(network)
    docling_core_settings.allowed_private_ips = merged

    if not entries:
        return merged

    _log.info(
        "HTTP sources may be fetched from these private addresses: %s",
        ", ".join(merged),
    )
    for entry in entries:
        network = ipaddress.ip_network(entry.strip(), strict=False)
        if network.prefixlen == 0:
            _log.warning(
                "allowed_private_ips entry %r allows every IPv%d address: it "
                "turns off the private-address check for IPv%d HTTP sources, "
                "including loopback and cloud metadata services.",
                str(network),
                network.version,
                network.version,
            )
            continue
        kinds = _sensitive_kinds(network)
        if kinds:
            _log.warning(
                "allowed_private_ips entry %r includes %s addresses; requests "
                "can make the server fetch from them.",
                str(network),
                " and ".join(kinds),
            )
    return merged
