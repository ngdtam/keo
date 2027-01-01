"""Player-mode service container with strictly read-only catalog access."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from keo.core.catalog_reader import CatalogReader
from keo.player.store import PlayerStore


@dataclass
class PlayerServices:
    token: str
    catalog_reader: CatalogReader
    music_dir: Path | None = None
    cover_cache_dir: Path | None = None
    disable_query_apikey: bool = False
    mode: str = "player"
    player_store: PlayerStore | None = None
