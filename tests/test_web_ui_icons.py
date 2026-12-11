"""Guardrails for Material Symbols icon syntax and single icon source in ui/."""

from __future__ import annotations

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
_BAD_ICON_RE = re.compile(r"\b(i-material-symbols-[a-z0-9-]+|i-lucide-[a-z0-9-]+)\b")


def find_invalid_icon_classes(text: str) -> list[str]:
    """Return hyphenated Material Symbols or Lucide classes that break or split icon sets."""
    return _BAD_ICON_RE.findall(text)


def test_find_invalid_icon_classes_catches_defects() -> None:
    assert find_invalid_icon_classes('icon="i-material-symbols-home-outline-rounded"') == [
        "i-material-symbols-home-outline-rounded"
    ]
    assert find_invalid_icon_classes('icon="i-lucide-search"') == ["i-lucide-search"]
    assert find_invalid_icon_classes('icon="i-material-symbols:home-outline-rounded"') == []


def test_ui_uses_colon_material_symbols_only() -> None:
    targets = [ROOT / "ui" / "vite.config.ts", *(ROOT / "ui" / "src").rglob("*.vue"), *(ROOT / "ui" / "src").rglob("*.ts")]
    offenders: list[str] = []
    for path in targets:
        text = path.read_text(encoding="utf-8")
        for match in find_invalid_icon_classes(text):
            offenders.append(f"{path.relative_to(ROOT)}: {match}")
    assert not offenders, (
        "Use `i-material-symbols:<icon-name>` (colon, not hyphen) and avoid `i-lucide-*`. "
        "@nuxt/icon splits hyphenated collection prefixes at the first hyphen otherwise:\n"
        + "\n".join(offenders)
    )
