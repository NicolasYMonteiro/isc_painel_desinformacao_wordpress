# Landing Desktop - 4 — Requisitos de implementação

| Campo | Valor |
|-------|-------|
| Projeto | DSN-DASH |
| Artefato | REQ-LANDING-D4 |
| Fonte da verdade | Figma `Sem título`, fileKey `3GV8NlBgquweJd4eH4qX7U`, frame **Desktop - 4** (`79:26`), 1440 × 7037 |
| URL | https://www.figma.com/design/3GV8NlBgquweJd4eH4qX7U/Sem-t%C3%ADtulo?node-id=79-26 |
| Data | 2026-11-12 |
| Estado | Implementado no plugin (substitui o aceite visual Desktop - 3 na landing) |
| Predecessor | [requisitos-landing-desktop-3.md](requisitos-landing-desktop-3.md) |

Este documento descreve **o que** a landing deve refletir no Desktop - 4. Decisões do D3 que não conflitam (slot dinâmico do painel, copy literal, scroll vertical, fora de escopo do mosaico/Kibana) continuam válidas.

---

## Decisões fechadas

1. **A página reflete o Desktop - 4 por completo.** Frames `Nav Items` ocultos (`79:104`…`79:127`) e o logo legado `projdesinfo 1` (`79:130`) não entram.
2. **O bloco do painel cresce.** O retângulo cinza `#636363` e o rótulo “PAINEL” 96 px são só marcação no Figma. Na página entra o dashboard embed já produzido.
3. **Textos visíveis são literais** do frame 79:26 (hero enxuto; texto longo em **MAIS SOBRE O PROJETO**; equipe com **Coordenação** / **Participantes**).
4. **Assets de `assets/assets novos/`** alimentam logo, hero, notícias, comunicação e assinaturas. Ícones da pílula institucional, chevron e Instagram vêm do export Figma (sem URL temporária em runtime).
5. **Aceite visual em 1440 px de largura.** Não há frame mobile; abaixo disso a ordem se mantém sem layout novo.

---

## Ordem das seções

1. Header sticky verde `#269126` (logo branco, nav branca, pílula `#005C00` com 4 instituições)
2. `#apresentacao` — hero (título vermelho, copy curta, CTA, seringa 3D)
3. `#metodologia` — faixa verde translúcida + acordeão 1–6
4. `#painel` — embed do dashboard
5. `#disseminacao` — NOTÍCIAS + PROJETO DE COMUNICAÇÃO
6. `#publicacoes` — PUBLICAÇÕES (placeholders)
7. `#mais-sobre` — MAIS SOBRE O PROJETO + `#equipe`
8. `#contato` — ENTRE EM CONTATO
9. Footer — marca + redes + assinatura institucional

---

## Tokens confirmados (79:26)

| Uso | Valor |
|-----|--------|
| Header / faixa sobre o projeto | `#269126` |
| Pílula instituições | `#005C00` |
| Título hero | `#ab1919`, Inter Bold 50 px + Medium 32 px |
| Corpo hero | `#005c00`, Inter Bold 18 px |
| Faixa metodologia | `rgba(38,145,38,0.81)` |
| Fundo página | `#f5f5f5` |
| Botões CTA | `#ab1919`, raio ~17.5–24.5 px |
| Footer | degradê `#4CAC33` → `#005C00` |
| Fonte | Inter (Regular, Medium, Bold, Black) |

---

## Links do frame

| Elemento | Destino |
|----------|---------|
| Notícia 1–3 | URLs `pecsufba.org/...` do Figma |
| Posters comunicação | Posts Instagram do Figma |
| Pílula | ufba.br, isc.ufba.br, pecsufba.org, labhdufba.github.io |
| Redes | Instagram pecsoficial / labhdufba |
| CTA “SAIBA MAIS…” | âncora `#mais-sobre` |
| Publicações “ACESSE AQUI” | placeholder (sem URL no Figma) |

---

## Fora de escopo

- Redesign de mosaico, embeds Kibana/Shiny, rotas `/por-tema/` e `/por-plataforma/`
- Frame mobile
- Conteúdo real das publicações científicas (ainda placeholder no Figma)
- Painéis 5 e 6 do acordeão (fechados, sem corpo no frame)
