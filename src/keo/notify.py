"""Lightweight webhook notifications and media-server library refresh."""

from __future__ import annotations

import ipaddress
import json
import logging
import socket
import urllib.parse
import urllib.request
from collections.abc import Callable

log = logging.getLogger(__name__)
REQUEST_TIMEOUT_SECONDS = 5
_METADATA_HOSTS = {"metadata.google.internal", "metadata.goog", "metadata.aws.internal"}
_LINK_LOCAL_V4 = ipaddress.ip_network("169.254.0.0/16")
_LINK_LOCAL_V6 = ipaddress.ip_network("fe80::/10")
_AWS_IMDS_V6 = ipaddress.ip_network("fd00:ec2::254/128")


def _is_blocked_ip(raw_ip: str) -> bool:
    try:
        addr = ipaddress.ip_address(raw_ip.split("%", 1)[0])
    except ValueError:
        return False
    if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped is not None:
        return addr.ipv4_mapped in _LINK_LOCAL_V4
    if isinstance(addr, ipaddress.IPv4Address):
        return addr in _LINK_LOCAL_V4
    return addr in _LINK_LOCAL_V6 or addr in _AWS_IMDS_V6


def _is_blocked_metadata_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return True
    host = parsed.hostname.strip().rstrip(".").casefold()
    if host in _METADATA_HOSTS:
        return True
    if _is_blocked_ip(host):
        return True
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        return False
    return any(_is_blocked_ip(info[4][0]) for info in infos if info[4])


def _is_discord(url: str) -> bool:
    low = url.casefold()
    return "discord.com/api/webhooks/" in low or "discordapp.com/api/webhooks/" in low


def send_notification(
    url: str,
    title: str,
    message: str,
    *,
    opener: Callable[..., object] = urllib.request.urlopen,
) -> bool:
    """POST a short JSON notification to ntfy, Gotify, Discord, or a generic webhook."""
    target = url.strip()
    if not target.startswith(("http://", "https://")):
        return False
    if _is_blocked_metadata_url(target):
        log.warning("Blocked media refresh URL pointing to link-local/metadata address: %s", target)
        return False
    if _is_blocked_metadata_url(target):
        log.warning("Blocked webhook URL pointing to link-local/metadata address: %s", target)
        return False
    payload = (
        {"content": f"**{title}**\n{message}"}
        if _is_discord(target)
        else {"title": title, "message": message, "content": f"{title}: {message}"}
    )
    req = urllib.request.Request(
        target,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with opener(req, timeout=REQUEST_TIMEOUT_SECONDS):
            return True
    except Exception as exc:
        log.warning("Notification to %s failed: %s", target, exc)
        return False


def trigger_media_refresh(
    url: str,
    *,
    opener: Callable[..., object] = urllib.request.urlopen,
) -> bool:
    """Send a single HTTP GET to refresh Navidrome/Subsonic, Jellyfin, or Plex."""
    target = url.strip()
    if not target.startswith(("http://", "https://")):
        return False
    if _is_blocked_metadata_url(target):
        log.warning("Blocked media refresh URL pointing to link-local/metadata address: %s", target)
        return False
    req = urllib.request.Request(target, method="GET")
    try:
        with opener(req, timeout=REQUEST_TIMEOUT_SECONDS):
            return True
    except Exception as exc:
        log.warning("Media server refresh %s failed: %s", target, exc)
        return False

