#!/usr/bin/env python3
"""
Extrai coberturas vacinais (Excel) + mensagens de desinformação (Markdown)
para o slide interativo de mapas do plugin dsn-dashboard.

Saídas:
  - data/exports/vac_desinfo_by_uf.json  (auditoria)
  - wp-content/plugins/dsn-dashboard/data/vac-desinfo.json  (runtime WP)
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "dados adicionais" / "Coberturas_Vacinais.xlsx"
MD = ROOT / "dados adicionais" / "Resultados_desinformação_vacinação.md"
GRAFICO_XLSX = ROOT / "dados adicionais" / "Grafico_Desinformacao_Vacinal.xlsx"
OUT_AUDIT = ROOT / "data" / "exports" / "vac_desinfo_by_uf.json"
OUT_PLUGIN = ROOT / "wp-content" / "plugins" / "dsn-dashboard" / "data" / "vac-desinfo.json"

UF_BY_NAME = {
    "acre": "AC",
    "alagoas": "AL",
    "amapa": "AP",
    "amazonas": "AM",
    "bahia": "BA",
    "ceara": "CE",
    "distrito federal": "DF",
    "espirito santo": "ES",
    "goias": "GO",
    "maranhao": "MA",
    "mato grosso": "MT",
    "mato grosso do sul": "MS",
    "minas gerais": "MG",
    "para": "PA",
    "paraiba": "PB",
    "parana": "PR",
    "pernambuco": "PE",
    "piaui": "PI",
    "rio de janeiro": "RJ",
    "rio grande do norte": "RN",
    "rio grande do sul": "RS",
    "rondonia": "RO",
    "roraima": "RR",
    "santa catarina": "SC",
    "sao paulo": "SP",
    "sergipe": "SE",
    "tocantins": "TO",
}

UF_NAMES = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AP": "Amapá",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais",
    "PA": "Pará",
    "PB": "Paraíba",
    "PR": "Paraná",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul",
    "RO": "Rondônia",
    "RR": "Roraima",
    "SC": "Santa Catarina",
    "SP": "São Paulo",
    "SE": "Sergipe",
    "TO": "Tocantins",
}

SHEET_META = {
    "BCG": {"id": "bcg", "label": "BCG", "kind": "year"},
    "HepB": {"id": "hepb", "label": "Hepatite B", "kind": "year"},
    "HepA": {"id": "hepa", "label": "Hepatite A", "kind": "year"},
    "Penta": {"id": "penta", "label": "Penta", "kind": "year"},
    "Tríplice": {"id": "triplice", "label": "Tríplice Viral", "kind": "year"},
    "Influenza": {"id": "influenza", "label": "Influenza (campanha)", "kind": "year"},
    "Covid": {"id": "covid", "label": "Covid-19", "kind": "dose"},
}


def strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def norm_key(text: str) -> str:
    return re.sub(r"\s+", " ", strip_accents(text).lower()).strip()


def resolve_uf(raw: str) -> str | None:
    if not raw:
        return None
    s = str(raw).strip()
    if s.upper() in UF_NAMES:
        return s.upper()
    if s.upper() == "BRASIL":
        return None
    return UF_BY_NAME.get(norm_key(s))


def round_pct(value: float | None) -> float | None:
    if value is None:
        return None
    try:
        return round(float(value), 2)
    except (TypeError, ValueError):
        return None


_HEADER_KEYS = {
    "unidade da federacao",
    "unidade federativa",
    "uf residencia",
    "uf",
}
_REGION_KEYS = {
    "norte",
    "nordeste",
    "centro-oeste",
    "centro oeste",
    "sul",
    "sudeste",
    "brasil",
    "cobertura media por regiao",
}


def _is_uf_header_row(cell0: str) -> bool:
    return cell0 in _HEADER_KEYS or cell0.startswith("uf resid")


def _uf_period_columns(header: tuple, kind: str) -> list[tuple[int, str]]:
    """Colunas da tabela UF apenas — para na 1ª célula vazia (bloco regional à direita)."""
    periods: list[tuple[int, str]] = []
    for col_i, cell in enumerate(header[1:], start=1):
        if cell is None or (isinstance(cell, str) and not str(cell).strip()):
            break
        label = str(cell).strip()
        if kind == "dose":
            m = re.search(r"(\d+)\s*doses?", label, re.I)
            period_id = f"{m.group(1)}_doses" if m else f"col_{col_i}"
            periods.append((col_i, period_id))
        else:
            try:
                year = int(float(label))
            except ValueError:
                break
            periods.append((col_i, str(year)))
    return periods


def parse_excel() -> tuple[dict, list[dict], dict]:
    wb = openpyxl.load_workbook(XLSX, data_only=True, read_only=True)
    coverage: dict[str, dict[str, dict[str, float | None]]] = {
        uf: {} for uf in UF_NAMES
    }
    series_options: list[dict] = []
    defaults = {"vaccine": "influenza", "period": "2024"}

    for sheet_name, meta in SHEET_META.items():
        if sheet_name not in wb.sheetnames:
            continue
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        if len(rows) < 5:
            continue

        header = None
        header_idx = None
        for i, row in enumerate(rows[:12]):
            if not row or row[0] is None:
                continue
            cell0 = norm_key(str(row[0] or ""))
            # Evitar a linha-título ("por ano e unidade da federação").
            if _is_uf_header_row(cell0):
                header = row
                header_idx = i
                break
        if header is None or header_idx is None:
            continue

        periods = _uf_period_columns(header, meta["kind"])
        if not periods:
            continue

        series_options.append(
            {
                "id": meta["id"],
                "label": meta["label"],
                "kind": meta["kind"],
                "periods": [p for _, p in periods],
            }
        )

        for row in rows[header_idx + 1 :]:
            if not row or row[0] is None:
                continue
            raw0 = str(row[0]).strip()
            if not raw0:
                continue
            key0 = norm_key(raw0)
            if key0 in _REGION_KEYS or key0.startswith("cobertura media"):
                continue
            uf = resolve_uf(raw0)
            if not uf:
                continue
            bucket = coverage[uf].setdefault(meta["id"], {})
            for col_i, period_id in periods:
                if col_i >= len(row):
                    continue
                bucket[period_id] = round_pct(row[col_i])

    return coverage, series_options, defaults


# "Estado de Alagoas", "Estado do Amapá", "Estado da Bahia", "Distrito Federal"
_STATE_TITLE_RE = re.compile(
    r"(?:Estado\s+d[eoa]\s+([A-Za-zÀ-ÿ\s]+?)|(Distrito\s+Federal))\s*(?:,|\.|$)",
    re.IGNORECASE,
)
_QUOTE_RE = re.compile(r"[“”\"]")


def clean_message(text: str) -> str:
    t = text.strip()
    t = t.replace("\\!", "!").replace("\\.", ".")
    t = re.sub(r"\\\\", "", t)
    t = _QUOTE_RE.sub("", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _split_md_cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _is_sep_row(cells: list[str]) -> bool:
    nonempty = [c for c in cells if c]
    if not nonempty:
        return False
    return all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in nonempty)


def _is_header_row(cells: list[str]) -> bool:
    joined = norm_key(" ".join(cells))
    return "afirmacao" in joined or (
        "mensagem" in joined and ("n" in joined or "vacina" in joined)
    )


def _cell_is_index(cell: str) -> bool:
    return bool(re.fullmatch(r"\**\d+\**", cell.replace(" ", "")))


def parse_markdown_messages() -> dict[str, list[dict]]:
    """Extrai mensagens por UF a partir das tabelas 'Estado de X'."""
    text = MD.read_text(encoding="utf-8")
    # Só títulos de tabela estadual ("Mensagens registradas/registrados"), não a coluna "Mensagem".
    blocks = re.split(r"\n(?=\| Mensagens?\s+registrad)", text, flags=re.IGNORECASE)
    by_uf: dict[str, list[dict]] = {uf: [] for uf in UF_NAMES}

    for block in blocks:
        title_m = _STATE_TITLE_RE.search(block)
        if not title_m:
            continue
        state_raw = title_m.group(1) or title_m.group(2) or ""
        uf = resolve_uf(state_raw.strip())
        if not uf:
            continue

        lines = [ln for ln in block.splitlines() if ln.strip().startswith("|")]
        if len(lines) < 3:
            continue

        afirm_idx: int | None = None
        vac_idx: int | None = None
        data_start = 1
        for i, ln in enumerate(lines):
            cells = _split_md_cells(ln)
            if _is_sep_row(cells):
                continue
            if _is_header_row(cells):
                for j, h in enumerate(cells):
                    hn = norm_key(h)
                    if "afirmacao" in hn:
                        afirm_idx = j
                    if "vacina" in hn:
                        vac_idx = j
                data_start = i + 1
                break

        msgs: list[dict] = []
        pending_parts: list[str] = []
        pending_vac: str | None = None

        def flush() -> None:
            nonlocal pending_parts, pending_vac
            if not pending_parts:
                return
            full = clean_message(" ".join(pending_parts))
            pending_parts = []
            vac_val = pending_vac
            pending_vac = None
            if len(full) < 20:
                return
            low = full.lower()
            if low in {"afirmacao", "mensagem", "mensagemm", "n"}:
                return
            if full.upper().startswith("HELENA VAI VERIFICAR"):
                return
            if norm_key(full) in {"mensagem", "afirmacao"}:
                return
            msgs.append(
                {
                    "id": f"{uf.lower()}-{len(msgs) + 1}",
                    "text": full,
                    "vaccine": vac_val or None,
                }
            )

        for ln in lines[data_start:]:
            cells = _split_md_cells(ln)
            if not cells or _is_sep_row(cells):
                continue
            if _is_header_row(cells):
                continue

            if afirm_idx is not None and afirm_idx < len(cells):
                afirm = cells[afirm_idx]
            else:
                # Maior célula com conteúdo textual
                afirm = max(cells, key=len) if cells else ""

            vac = ""
            if vac_idx is not None and vac_idx < len(cells):
                vac = re.sub(r"\*+", "", cells[vac_idx]).strip()

            afirm_clean = clean_message(afirm)
            first = cells[0].strip() if cells else ""
            second = cells[1].strip() if len(cells) > 1 else ""
            has_index = _cell_is_index(first) or _cell_is_index(second)

            # Continuação: sem índice numérico e já há mensagem em construção
            if pending_parts and not has_index:
                if afirm_clean and afirm_clean not in pending_parts[-1]:
                    pending_parts.append(afirm_clean)
                if vac:
                    pending_vac = vac
                continue

            if has_index and pending_parts:
                flush()

            if afirm_clean:
                pending_parts.append(afirm_clean)
            if vac:
                pending_vac = vac

        flush()

        seen: set[str] = set()
        uniq: list[dict] = []
        for item in msgs:
            key = item["text"][:180].lower()
            if key in seen:
                continue
            seen.add(key)
            uniq.append(item)
        by_uf[uf] = uniq

    return by_uf


def _parse_br_number(raw: str | float | int | None) -> float | None:
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    s = str(raw).strip().replace("%", "").replace("*", "").replace(",", ".")
    s = re.sub(r"[^\d.\-]", "", s)
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _pct_from_share(value: float | None) -> float | None:
    """Normaliza fração (0–1) ou percentual (0–100) para escala 0–100."""
    if value is None:
        return None
    if 0 <= value <= 1.5:
        return round(value * 100.0, 1)
    return round(value, 1)


def parse_grafico_excel() -> tuple[list[dict], list[dict], int | None, int | None]:
    """Assuntos e vacinas mencionadas a partir de Grafico_Desinformacao_Vacinal.xlsx."""
    topics: list[dict] = []
    vaccines: list[dict] = []
    n_sim: int | None = None
    n_nao: int | None = None
    if not GRAFICO_XLSX.exists():
        return topics, vaccines, n_sim, n_nao

    wb = openpyxl.load_workbook(GRAFICO_XLSX, data_only=True, read_only=True)

    if "Assuntos" in wb.sheetnames:
        ws = wb["Assuntos"]
        rows = list(ws.iter_rows(values_only=True))
        for row in rows:
            if not row or row[0] is None:
                continue
            key = norm_key(str(row[0]))
            if key.startswith("total de mensagens"):
                n_sim = int(_parse_br_number(row[1]) or 0) or None
                n_nao = int(_parse_br_number(row[2]) or 0) or None
                continue
            if key in {"assunto", "assuntos"} or "presenca" in key:
                continue
            if key.startswith("fonte") or key.startswith("cada percentual") or key.startswith("uma mensagem"):
                continue
            label = str(row[0]).strip()
            if not label:
                continue
            sim_n = _parse_br_number(row[1] if len(row) > 1 else None)
            nao_n = _parse_br_number(row[2] if len(row) > 2 else None)
            sim_pct = _pct_from_share(_parse_br_number(row[3] if len(row) > 3 else None))
            nao_pct = _pct_from_share(_parse_br_number(row[4] if len(row) > 4 else None))
            if sim_n is None and sim_pct is None:
                continue
            topics.append(
                {
                    "label": label,
                    "sim_n": int(sim_n) if sim_n is not None else None,
                    "nao_n": int(nao_n) if nao_n is not None else None,
                    "sim_pct": sim_pct,
                    "nao_pct": nao_pct,
                }
            )
        topics.sort(key=lambda x: -(x.get("sim_pct") or 0))

    if "Vacinas" in wb.sheetnames:
        ws = wb["Vacinas"]
        for row in ws.iter_rows(values_only=True):
            if not row or row[0] is None:
                continue
            key = norm_key(str(row[0]))
            if "tipo de vacina" in key or "presenca" in key:
                continue
            label = str(row[0]).strip()
            if not label:
                continue
            sim_n = _parse_br_number(row[1] if len(row) > 1 else None)
            # Aba Vacinas já traz % em escala 0–100 (inclui 0.2 = 0,2%).
            sim_pct_raw = _parse_br_number(row[2] if len(row) > 2 else None)
            nao_n = _parse_br_number(row[3] if len(row) > 3 else None)
            nao_pct_raw = _parse_br_number(row[4] if len(row) > 4 else None)
            vaccines.append(
                {
                    "label": label,
                    "sim_n": int(sim_n) if sim_n is not None else None,
                    "nao_n": int(nao_n) if nao_n is not None else None,
                    "sim_pct": round(sim_pct_raw, 1) if sim_pct_raw is not None else None,
                    "nao_pct": round(nao_pct_raw, 1) if nao_pct_raw is not None else None,
                }
            )
        vaccines.sort(key=lambda x: -(x.get("sim_pct") or 0))

    return topics, vaccines, n_sim, n_nao


def _md_table1_row_pcts(cells: list[str]) -> tuple[str, int | None, float | None, int | None, float | None] | None:
    """Extrai label, n_sim, pct_sim, n_nao, pct_nao de uma linha de dados da Tabela 1."""
    nonempty = [c for c in cells if c and c.strip()]
    if len(nonempty) < 3:
        return None
    label = re.sub(r"\*+", "", cells[0]).strip()
    if not label or label.startswith("**"):
        # keep bold section headers out
        pass
    label_clean = re.sub(r"\*+", "", label).strip()
    if not label_clean:
        return None
    # Skip header-ish
    lk = norm_key(label_clean)
    if lk in {"variavel", "n", "regiao", "p"} or lk.startswith("presenca"):
        return None
    if "classificacao" in lk or "posicionamento" in lk or "tipo de vacina" in lk:
        return None
    if lk == "regiao":
        return None

    nums: list[float] = []
    for c in cells[1:]:
        if not c or not str(c).strip():
            continue
        v = _parse_br_number(c)
        if v is not None:
            nums.append(v)
    if len(nums) < 2:
        return None
    # Expected: n_sim, pct_sim, n_nao, pct_nao
    n_sim = int(nums[0]) if len(nums) >= 1 else None
    pct_sim = nums[1] if len(nums) >= 2 else None
    n_nao = int(nums[2]) if len(nums) >= 3 else None
    pct_nao = nums[3] if len(nums) >= 4 else None
    return label_clean, n_sim, pct_sim, n_nao, pct_nao


_CLASS_LABELS = {
    "completamente verdadeiro",
    "predominantemente verdadeiro",
    "predominantemente falso",
    "completamente falso",
    "mensagem tendenciosa",
    "mensagem/interpretacao nao identificavel/classificavel.",
    "mensagem/interpretacao nao identificavel/classificavel",
}
_STANCE_LABELS = {
    "neutro",
    "pro-vacina",
    "anti-vacina",
    "tendencioso",
}


def parse_markdown_table1_aggregates() -> tuple[list[dict], list[dict]]:
    """Classificação e posicionamento a partir da Tabela 1 do MD."""
    text = MD.read_text(encoding="utf-8")
    classification: list[dict] = []
    stance: list[dict] = []
    section: str | None = None

    for ln in text.splitlines():
        stripped = ln.strip()
        if not stripped.startswith("|"):
            if (classification or stance) and stripped.lower().startswith("fonte"):
                break
            continue
        cells = _split_md_cells(ln)
        if _is_sep_row(cells):
            continue
        joined = norm_key(" ".join(cells))
        if "classificacao da mensagem" in joined:
            section = "classification"
            continue
        if "posicionamento" in joined:
            section = "stance"
            continue
        if "tipo de vacina" in joined:
            break
        if section is None:
            continue

        parsed = _md_table1_row_pcts(cells)
        if not parsed:
            continue
        label, n_sim, pct_sim, n_nao, pct_nao = parsed
        lk = norm_key(label)
        # Rejeitar rótulos numéricos / valores inválidos
        if re.fullmatch(r"[\d.,\-]+", label.replace(" ", "")):
            continue
        if n_sim is not None and n_sim < 0:
            continue
        if pct_sim is not None and (pct_sim < 0 or pct_sim > 100):
            continue

        item = {
            "label": label,
            "sim_n": n_sim,
            "sim_pct": round(pct_sim, 1) if pct_sim is not None else None,
            "nao_n": n_nao,
            "nao_pct": round(pct_nao, 1) if pct_nao is not None else None,
        }
        if section == "classification":
            if any(lk.startswith(k.rstrip(".")) for k in _CLASS_LABELS) or "nao identificavel" in lk:
                classification.append(item)
        elif section == "stance":
            if lk in _STANCE_LABELS:
                stance.append(item)

    classification.sort(key=lambda x: -(x.get("sim_pct") or 0))
    stance.sort(key=lambda x: -(x.get("sim_pct") or 0))
    return classification, stance


def build_aggregates() -> dict:
    topics, vaccines, n_sim, n_nao = parse_grafico_excel()
    classification, stance = parse_markdown_table1_aggregates()
    return {
        "period_label": "mai/2025–jul/2026",
        "n_with_misinfo": n_sim if n_sim is not None else 396,
        "n_without_misinfo": n_nao if n_nao is not None else 225,
        "topics": topics,
        "vaccines_mentioned": vaccines,
        "classification": classification,
        "stance": stance,
        "source_grafico": str(GRAFICO_XLSX.relative_to(ROOT)).replace("\\", "/"),
        "notes": [
            "Assuntos e vacinas: Grafico_Desinformacao_Vacinal.xlsx.",
            "Classificação e posicionamento: Tabela 1 do markdown de resultados.",
            "Uma mensagem pode conter mais de um assunto (proporções podem somar >100%).",
        ],
    }


def build_payload() -> dict:
    coverage, series_options, defaults = parse_excel()
    messages = parse_markdown_messages()
    aggregates = build_aggregates()

    total_msgs = sum(len(v) for v in messages.values())
    states = {}
    for uf, name in UF_NAMES.items():
        msgs = messages.get(uf, [])
        n = len(msgs)
        prop = round((n / total_msgs * 100.0), 2) if total_msgs else 0.0
        states[uf] = {
            "name": name,
            "coverage": coverage.get(uf, {}),
            "misinfo_count": n,
            "misinfo_share_pct": prop,
            "messages": msgs,
        }

    return {
        "meta": {
            "source_coverage": str(XLSX.relative_to(ROOT)).replace("\\", "/"),
            "source_messages": str(MD.relative_to(ROOT)).replace("\\", "/"),
            "notes": [
                "Cobertura: snapshot DATASUS/planilha Coberturas_Vacinais.xlsx (2020–2025; Covid por doses).",
                "Desinformação: mensagens por UF a partir do markdown de resultados (mai/2025–jul/2026).",
                "Índice de desinformação = n mensagens do estado ÷ total de mensagens com texto extraído.",
                "UFs sem bloco de mensagens no MD: AC, MA, MT, PA, RO, RR (SE/TO podem vir vazios).",
                "HPV omitido (sem série por UF).",
            ],
            "total_messages": total_msgs,
            "states_with_messages": sorted(
                [uf for uf, s in states.items() if s["misinfo_count"] > 0]
            ),
            "goal_coverage_pct": 80,
        },
        "defaults": defaults,
        "series": series_options,
        "states": states,
        "aggregates": aggregates,
        "color_scale": {
            "colors": ["#ffffcc", "#ffeda0", "#fed976", "#feb24c", "#fd8d3c", "#fc4e2a", "#e31a1c", "#b10026"],
            "label_low": "Baixa",
            "label_high": "Alta",
        },
    }


def main() -> None:
    payload = build_payload()
    OUT_AUDIT.parent.mkdir(parents=True, exist_ok=True)
    OUT_PLUGIN.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    OUT_AUDIT.write_text(text + "\n", encoding="utf-8")
    OUT_PLUGIN.write_text(text + "\n", encoding="utf-8")

    n_states = len(payload["meta"]["states_with_messages"])
    agg = payload.get("aggregates") or {}
    print(f"OK series={len(payload['series'])} msgs={payload['meta']['total_messages']} ufs_com_msg={n_states}")
    print(
        f"   aggregates topics={len(agg.get('topics') or [])} "
        f"vaccines={len(agg.get('vaccines_mentioned') or [])} "
        f"class={len(agg.get('classification') or [])} "
        f"stance={len(agg.get('stance') or [])}"
    )
    print(f"→ {OUT_AUDIT}")
    print(f"→ {OUT_PLUGIN}")
    for uf in payload["meta"]["states_with_messages"]:
        print(f"  {uf}: {payload['states'][uf]['misinfo_count']} msgs")


if __name__ == "__main__":
    main()
