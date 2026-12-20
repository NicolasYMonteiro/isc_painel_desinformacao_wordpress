"""Catálogo canônico de títulos enriquecidos dos painéis do carrossel NM.

Formato: {O quê} — {unidade/contexto}, {plataforma}, {período}
"""

from __future__ import annotations

PERIOD = {
    "youtube": "abr/2005–mai/2026",
    "instagram": "ago/2011–set/2026",
    "whatsapp": "mai/2025–out/2026",
    "telegram": "jan/2020–atual",
}

# platform -> list of (match_keys, title)
# match_keys: all must appear in lowercased title (or panelIndex hints)
PANEL_TITLES: dict[str, list[tuple[tuple[str, ...], str]]] = {
    "youtube": [
        (("vacina",), "Vacinas citadas — menções em vídeos, YouTube, abr/2005–mai/2026"),
        (
            ("volume",),
            "Volume de vídeos ao longo do tempo — coleta YouTube, abr/2005–mai/2026",
        ),
        (
            ("links", "outras", "plataforma"),
            "Links para outras plataformas — descrições de vídeos, YouTube, abr/2005–mai/2026",
        ),
        (
            ("links", "redes"),
            "Links de redes sociais ao longo do tempo — descrições, YouTube, abr/2005–mai/2026",
        ),
        (
            ("frequ",),
            "Frequência de termos YouTube — menções em metadados, YouTube, abr/2005–mai/2026",
        ),
        (
            ("termo",),
            "Frequência de termos YouTube — menções em metadados, YouTube, abr/2005–mai/2026",
        ),
    ],
    "instagram": [
        (
            ("classifica",),
            "Classificação dos posts — planilha vacinas, Instagram (snapshot)",
        ),
        (
            ("menç", "longo"),
            "Menções por vacina ao longo do tempo — planilha, Instagram (snapshot)",
        ),
        (
            ("menc", "longo"),
            "Menções por vacina ao longo do tempo — planilha, Instagram (snapshot)",
        ),
        (
            ("menção",),
            "Menções por vacina — planilha, Instagram (snapshot)",
        ),
        (
            ("mencoe",),
            "Menções por vacina — planilha, Instagram (snapshot)",
        ),
        (
            ("menç",),
            "Menções por vacina — planilha, Instagram (snapshot)",
        ),
        (
            ("volume",),
            "Volume de posts ao longo do tempo — coleta Instagram, ago/2011–set/2026",
        ),
        (
            ("nota",),
            "Nota metodológica — planilhas Instagram (triagem por palavras-chave)",
        ),
        (
            ("metodol",),
            "Nota metodológica — planilhas Instagram (triagem por palavras-chave)",
        ),
        # Só “Vacinas citadas” (não classificação/menções — essas têm “vacina” no texto)
        (
            ("vacinas citadas",),
            "Vacinas citadas — menções em posts, Instagram, ago/2011–set/2026",
        ),
        (
            ("vacina", "citad"),
            "Vacinas citadas — menções em posts, Instagram, ago/2011–set/2026",
        ),
    ],
    "whatsapp": [
        (
            ("vacina",),
            "Vacinas citadas — menções em mensagens, WhatsApp, mai/2025–out/2026",
        ),
        (
            ("volume",),
            "Volume de mensagens ao longo do tempo — coleta WhatsApp, mai/2025–out/2026",
        ),
    ],
    "telegram": [
        (
            ("vacina",),
            "Vacinas citadas — menções em mensagens, Telegram, jan/2020–atual",
        ),
        (
            ("volume",),
            "Volume de mensagens ao longo do tempo — coleta Telegram, jan/2020–atual",
        ),
        (
            ("vídeo",),
            "Vídeos mais partilhados — top IDs YouTube em chats, Telegram, jan/2020–atual",
        ),
        (
            ("video",),
            "Vídeos mais partilhados — top IDs YouTube em chats, Telegram, jan/2020–atual",
        ),
        (
            ("partilh",),
            "Vídeos mais partilhados — top IDs YouTube em chats, Telegram, jan/2020–atual",
        ),
    ],
}

# Convenience constants for builders that set titles by key
YT = {k: t for keys, t in PANEL_TITLES["youtube"] for k in keys[:1]}
TITLE = {
    "youtube": {
        "vacinas": "Vacinas citadas — menções em vídeos, YouTube, abr/2005–mai/2026",
        "volume": "Volume de vídeos ao longo do tempo — coleta YouTube, abr/2005–mai/2026",
        "links_plat": "Links para outras plataformas — descrições de vídeos, YouTube, abr/2005–mai/2026",
        "links_desc": "Links de redes sociais ao longo do tempo — descrições, YouTube, abr/2005–mai/2026",
        "freq": "Frequência de termos YouTube — menções em metadados, YouTube, abr/2005–mai/2026",
    },
    "instagram": {
        "vacinas": "Vacinas citadas — menções em posts, Instagram, ago/2011–set/2026",
        "volume": "Volume de posts ao longo do tempo — coleta Instagram, ago/2011–set/2026",
        "classificacao": "Classificação dos posts — planilha vacinas, Instagram (snapshot)",
        "mencoes": "Menções por vacina — planilha, Instagram (snapshot)",
        "mencoes_ano": "Menções por vacina ao longo do tempo — planilha, Instagram (snapshot)",
        "disclaimer": "Nota metodológica — planilhas Instagram (triagem por palavras-chave)",
    },
    "whatsapp": {
        "vacinas": "Vacinas citadas — menções em mensagens, WhatsApp, mai/2025–out/2026",
        "volume": "Volume de mensagens ao longo do tempo — coleta WhatsApp, mai/2025–out/2026",
    },
    "telegram": {
        "vacinas": "Vacinas citadas — menções em mensagens, Telegram, jan/2020–atual",
        "volume": "Volume de mensagens ao longo do tempo — coleta Telegram, jan/2020–atual",
        "videos": "Vídeos mais partilhados — top IDs YouTube em chats, Telegram, jan/2020–atual",
    },
}


def resolve_title(platform: str, current_title: str, panel_index: str = "") -> str | None:
    """Return enriched title for a panel, or None if no rule matches."""
    rules = PANEL_TITLES.get(platform) or []
    hay = f"{current_title} {panel_index}".lower()
    # Prefer longer/more specific key sets first
    ranked = sorted(rules, key=lambda r: len(r[0]), reverse=True)
    for keys, title in ranked:
        if all(k in hay for k in keys):
            return title
    return None


def subtitle_from_title(title: str) -> str:
    """Text after the em dash, for panel description / tooltip."""
    if " — " in title:
        return title.split(" — ", 1)[1].strip()
    return title


def apply_title_to_panel(panel: dict, title: str) -> None:
    panel["title"] = title
    cfg = panel.get("embeddableConfig") or {}
    attrs = cfg.get("attributes")
    if isinstance(attrs, dict):
        attrs["title"] = title
        desc = subtitle_from_title(title)
        if not (attrs.get("description") or "").strip():
            attrs["description"] = desc
        cfg["attributes"] = attrs
    # Saved viz / markdown panels sometimes keep description at embeddableConfig
    if "description" in cfg and not (cfg.get("description") or "").strip():
        cfg["description"] = subtitle_from_title(title)
    panel["embeddableConfig"] = cfg


def expected_titles(platform: str) -> list[str]:
    return [t for _, t in PANEL_TITLES.get(platform, [])]
