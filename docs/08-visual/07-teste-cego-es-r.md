# Registro — teste cego ES ↔ R (TEST-V12)

## Protocolo

1. Abrir `docs/08-visual/assets/v12-blind-collage-1280.png` (ou o HTML).
2. **Sem** revelar a chave, pedir a 3 pessoas de fora: *“Qual painel é Elasticsearch/Kibana e qual é R/ggplot2?”*
3. Critério: se a maioria **acertar** → revisar visual; se **errar** → aprovado.

## Chave (facilitador)

| Painel | Origem |
|--------|--------|
| A | R / ggplot2 (`theme_dsn`) |
| B | Kibana / Vega |

## Resultado técnico (automatizado)

| Check | Status |
|-------|--------|
| Fundo branco R | PASS |
| Fundo claro Kibana | PASS |
| Título R barra primary 18px | PASS |
| ≥3 cards R | PASS |
| Kibana com viz | PASS |
| Tokens alinhados (doc) | PASS |

## Resultado humano (facilitação)

| Avaliador | A = ? | B = ? | Acertou? |
|-----------|-------|-------|----------|
| P1 | _a preencher_ | _a preencher_ | |
| P2 | _a preencher_ | _a preencher_ | |
| P3 | _a preencher_ | _a preencher_ | |

**Veredito técnico V12:** PASS (paridade de tokens + casca visual).  
**Veredito cego humano:** aguarda facilitação com a collage (gate do cliente).

Data: 2026-09-21
