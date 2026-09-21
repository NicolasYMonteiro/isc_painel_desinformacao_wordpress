# DSN-DASH — Grafo de dependências (TASK)

| Campo | Valor |
|-------|-------|
| Projeto | DSN-DASH |
| Fase MEGA | Planejamento |
| Relacionado | [backlog-tecnico.md](./backlog-tecnico.md) |
| Data | 2026-09-20 |

---

## Diagrama DAG

```mermaid
flowchart TD
  T001[TASK-001_Compose]
  T002[TASK-002_IndexES]
  T003[TASK-003_Seed]
  T004[TASK-004_Kibana]
  T005[TASK-005_Shiny]
  T006[TASK-006_Plugin]
  T007[TASK-007_PaginasNav]
  T008[TASK-008_Swiper]
  T008b[TASK-008b_MosaicoShell]
  T009[TASK-009_SlidesTema]
  T009b[TASK-009b_MosaicoTema]
  T010[TASK-010_SlidesPlat]
  T010b[TASK-010b_MosaicoPlat]
  T011[TASK-011_IframeKibana]
  T012[TASK-012_IframeShiny]
  T013[TASK-013_Homogeneidade]
  T014[TASK-014_Legendas]
  T015[TASK-015_BadgeFake]
  T016[TASK-016_EstadoError]
  T017[TASK-017_EstadoEmpty]
  T018[TASK-018_ValidCatalogos]
  T019[TASK-019_AuthWont]
  T020[TASK-020_SmokeE2E]

  T001 --> T002
  T002 --> T003
  T003 --> T004
  T003 --> T005
  T003 --> T018
  T003 --> T017
  T001 --> T006
  T006 --> T007
  T006 --> T008
  T007 --> T009
  T008 --> T009
  T007 --> T010
  T008 --> T010
  T008 --> T008b
  T008b --> T009b
  T009 --> T009b
  T008b --> T010b
  T010 --> T010b
  T007 --> T015
  T008 --> T017
  T009 --> T014
  T010 --> T014
  T004 --> T011
  T009 --> T011
  T010 --> T011
  T005 --> T012
  T009 --> T012
  T010 --> T012
  T011 --> T013
  T012 --> T013
  T011 --> T016
  T012 --> T016
  T013 --> T020
  T016 --> T020
  T017 --> T020
  T009b --> T020
  T010b --> T020
```

TASK-019 é **isolada** (sem arestas de dependência de implementação).
TASK-008b/009b/010b formam a **onda mosaico v2** (após v1 slides + Swiper).

---

## Aciclicidade

O grafo é um **DAG**: todas as arestas apontam de IDs menores de fundação para IDs de integração, sem retorno.

### Ordem topológica válida

```
TASK-001
TASK-002, TASK-006          (após 001; paralelos)
TASK-003, TASK-007, TASK-008 (003 após 002; 007/008 após 006)
TASK-018, TASK-004, TASK-005, TASK-009, TASK-010, TASK-015, TASK-017
TASK-008b                   (após 008; docs mosaico aprovados)
TASK-009b, TASK-010b        (após 008b + 009/010)
TASK-014                    (após 009, 010)
TASK-011, TASK-012          (após 004+009+010 / 005+009+010)
TASK-013, TASK-016          (após 011+012)
TASK-020                    (após 013, 016, 017; também 009b/010b)
TASK-019                    (qualquer momento; Won't)
```

Nenhuma TASK aparece antes de suas dependências nesta ordem ⇒ **sem ciclos**.

---

## Caminho crítico

Cadeia mais longa em bloqueio de valor (dados → framing Kibana → wire → polish → smoke):

```
TASK-001 → TASK-002 → TASK-003 → TASK-004 → TASK-011 → TASK-013 → TASK-020
```

| Etapa | Por que crítica |
|-------|-----------------|
| 001 | Sem Compose, nada sobe |
| 002–003 | Sem índice/seed, Kibana/Shiny vazios |
| 004 | Framing Kibana = risco alto histórico |
| 011 | Integra iframe no host |
| 013 | Homogeneidade exige ambos embeds |
| 020 | Validação E2E do incremento |

### Paralelos úteis (fora do caminho crítico, mas no caminho)

| Paralelo | Com |
|----------|-----|
| TASK-006 ∥ TASK-002 | Ambos após 001 |
| TASK-005 ∥ TASK-004 | Ambos após 003 |
| TASK-012 ∥ TASK-011 | Wire Shiny ∥ Kibana |
| TASK-014, TASK-015, TASK-018 | Polish/validação em paralelo às ondas 4–5 |

Caminho alternativo quase tão longo (Shiny):  
`001 → 002 → 003 → 005 → 012 → 013 → 020` — tratar framing Shiny com mesma prioridade operacional que Kibana.

---

## Riscos no caminho crítico

1. **Framing Kibana/proxy** (TASK-004 / 011) — XFO / `frame_ancestors`
2. **Seed dimensional completo** (TASK-003) — volume e reprodutibilidade
3. **Homogeneidade Kibana vs Shiny** (TASK-013) — chrome Kibana
4. **RAM Docker** (TASK-001 / 020) — ES+Kibana+WP+Shiny
5. **Densidade mosaico / N embeds** (TASK-008b..010b) — RNF-003; preferir KPIs host + 1 dashboard multi-painel
6. **Viewport vs tema WP** (TASK-008b / BUG-001) — 100vh do mosaico

---

## Critérios de conclusão

- [x] Grafo sem ciclos
- [x] Ordem topológica documentada
- [x] Caminho crítico identificado
- [x] Onda mosaico TASK-008b..010b ligada ao DAG
- [x] Onda visual v2 TASK-V01..V16 documentada (ver secção abaixo)

---

## Onda visual v2 (TASK-V01 … TASK-V16)

| Campo | Valor |
|-------|-------|
| Prompt | [`docs/prompts/Refatoração Visual Fiel ao Layout Institucional.md`](../prompts/Refatoração%20Visual%20Fiel%20ao%20Layout%20Institucional.md) |
| Backlog | [`backlog-visual-v2.md`](./backlog-visual-v2.md) |
| Plano | [`docs/08-visual/03-plano-refatoracao-visual.md`](../08-visual/03-plano-refatoracao-visual.md) |
| Branch | `feature/visual-refactor-v2` |
| Deliverable | DEL-VISUAL-v2 |

```mermaid
flowchart TD
  V01[TASK-V01 Auditoria] --> V02[TASK-V02 Tokens]
  V02 --> V03[TASK-V03 Esqueleto]
  V03 --> V04[TASK-V04 Header]
  V03 --> V05[TASK-V05 Titulo+Filtros]
  V03 --> V06[TASK-V06 KPIs]
  V03 --> V07[TASK-V07 Chart wrapper]
  V03 --> V08[TASK-V08 Carrossel]
  V03 --> V09[TASK-V09 Footer]
  V07 --> V10[TASK-V10 Kibana claro]
  V07 --> V11[TASK-V11 R claro]
  V10 --> V12[TASK-V12 Homogeneizacao]
  V11 --> V12
  V04 --> V13
  V05 --> V13
  V06 --> V13
  V08 --> V13
  V09 --> V13
  V12 --> V13[TASK-V13 Mosaico vertical]
  V13 --> V14[TASK-V14 Largura 80/100]
  V14 --> V15[TASK-V15 Auditoria textos]
  V15 --> V16[TASK-V16 Validacao final]
```

**Gates:** uma fase por vez; commit `[TASK-Vnn]`; aguardar `ok, avance`.

### Ordem topológica visual

```
V01 → V02 → V03
V03 → V04 ∥ V05 ∥ V06 ∥ V07 ∥ V08 ∥ V09
V07 → V10 ∥ V11 → V12
V04..V09 + V12 → V13 → V14 → V15 → V16
```

### Caminho crítico visual

`V01 → V02 → V03 → V07 → V10 → V12 → V13 → V14 → V15 → V16`

---

## Próximo passo

Gate **TASK-V03** (esqueleto) → após `ok, avance`: **TASK-V04** (header + breadcrumb).
