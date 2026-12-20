# Relatório — Qualidade dos gráficos NM + Vacinas Instagram

**Data:** 2026-03-11  
**Space:** `nm---space-de-testes`  
**Padrão:** [docs/08-visual/padrao-qualidade-graficos-nm.md](../08-visual/padrao-qualidade-graficos-nm.md)

## Atividades

1. **Padrão de qualidade** documentado (ordenação desc, títulos, eixos, legenda, taxonomia de vacinas, Vega).
2. **Auditoria** dos painéis `[NM]` → `data/exports/nm_chart_quality_audit.json`.
3. **Ordenação maior→menor** nas barras de Vacinas (WA/YT/IG) via reordenação dos filtros Lens pela contagem ES; Vega de frequência com `sort: "-x"`; Links YT com sort desc quando aplicável.
4. **Instagram — Vacinas citadas:** Hashtags removido do layout; novo Lens `nm-ig-vacinas-citadas` com a mesma taxonomia do WhatsApp sobre `caption_text`/`hashtags`/`title`. **Há dados** (não é gráfico vazio).
5. **Títulos/eixos:** dimensão `Vacina`/`Plataforma`/`Termo`/`Tempo`; métrica `Citações`/`Quantidade`.
6. Script: `scripts/nm_chart_quality.py`. Contagens: `data/exports/nm_vaccine_counts.json`.

### Contagens Instagram (top)

| Vacina | Citações (aprox.) |
|--------|-------------------|
| Covid | 2234 |
| Gripe | 126 |
| Dengue | 73 |
| HPV | 48 |
| Poliomelite | 46 |
| Sarampo | 24 |
| … | (zeros omitidos no gráfico IG) |

### Layout final dos dashs `[NM]`

- **WhatsApp:** Vacinas citadas · Volume…
- **Instagram:** Vacinas citadas · Volume…
- **YouTube:** Vacinas · Volume · Links outras plataformas · Links redes nas descrições · Frequência termos

## Validação

- Ordem dos filtros = ordem desc das contagens (API).
- Originais `/s/public` intactos.
- Home `http://localhost:8080/` ainda embute o dash IG NM.

## Limitações

1. Lens `filters` **não ordena sozinho** pela métrica — a ordem depende da lista; o script recalcula via ES.
2. Contagens usam `query_string`/`multi_match` nos campos de texto; podem diferir levemente do KQL do Lens no Kibana.
3. Embed NM continua dependente do proxy `:5602` + `.env`.
4. Produção (InfinityFree) não atualizada neste passo.

## Recomendações

1. Revisar visualmente os 3 dashs no Kibana autenticado.
2. Reexecutar `py -3 scripts/nm_chart_quality.py` após novos loads de dados para refrescar a ordem.
3. Após aprovação, promover cópias / publicar o plugin.
