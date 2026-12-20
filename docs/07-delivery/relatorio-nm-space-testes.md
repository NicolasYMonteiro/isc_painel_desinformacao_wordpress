# Relatório — Kibana space de testes + carrossel por plataforma

**Data:** 2026-03-10  
**Space:** `https://isc.metodosdigitais.org/s/nm---space-de-testes/`  
**Regra:** alterações só em cópias `[NM]` / objetos novos; originais em `/s/public` intactos.

## Atividades realizadas

### 1. Inventário
- Localizado o gráfico do print no dashboard público **Whatsapp ISC** (`3c74f05d-9932-4e8c-80e6-d417c6125c34`).
- Painel original: TSVB **Menções específicas - ao longo do tempo** (`c5c0ba64-70da-4a4d-8484-87d294df41ef`), com valores `0` na legenda.

### 2. Cópias no space `nm---space-de-testes`

| Plataforma | Original (public) | Cópia [NM] |
|------------|-------------------|------------|
| YouTube | `e1b79c57-0a0e-4b0c-891e-c1a9778cabcb` | `fce8bb7f-7ee5-40ec-ba2c-85da02390e1e` |
| Instagram | `759a82de-bab5-4fae-b0d8-e350112b1787` | `54783f04-9d09-4d12-9ae9-4c445877f991` |
| WhatsApp | `3c74f05d-9932-4e8c-80e6-d417c6125c34` | `d512d611-ca25-4b4c-8fa5-bb3d73c8ea24` |

Referências (index-patterns/tags/searches) foram copiadas com `createNewCopies`.

### 3. Legenda sem quantitativos (WhatsApp / vacinas)
- Na **cópia** WhatsApp, o painel TSVB foi substituído por **Lens area** equivalente.
- Configuração: `legendStats: []`, `valueLabels: hide` (nomes/cores mantidos; sem coluna de valores).
- Título do painel: `Whatsapp: Vacinas citadas / Volume de vídeos/mensagens coletados ao longo do tempo`.

### 4. Frequência de termos YouTube
- Tentativa de criar índice `youtube_term_frequency_nm`: **bloqueada** (403 `indices:admin/create` para o usuário atual).
- Solução adotada (sem alterar índices existentes): visualização **Vega** com os 19 termos embutidos a partir de `frequência termos youtube.xlsx`.
- ID: `nm-viz-yt-term-frequency`
- Anexada ao dashboard `[NM] YouTube ISC` (painel `nm-panel-yt-term-frequency-vega`).

### 5. Plugin WordPress
- [`class-dsn-shortcode.php`](../../wp-content/plugins/dsn-dashboard/includes/class-dsn-shortcode.php): eixo `plataforma` usa `nm_platform_slides()` apontando aos IDs `[NM]` no space de testes; eixo `tema`/landing permanece no dash público.
- [`class-dsn-pages.php`](../../wp-content/plugins/dsn-dashboard/includes/class-dsn-pages.php): removido o redirect `/por-plataforma/` → `/por-tema/`.

### 6. Artefatos auxiliares
- Script: `scripts/kibana_nm_space_ops.py` (`inventory` / `apply` / `verify`)
- Estado: `data/exports/nm_space_state.json`

## Validação

- Dashboards `[NM]` presentes e renomeados no space de testes.
- Originais públicos sem prefixo `[NM]` e títulos originais preservados.
- Painel vacinas (cópia) = Lens com `legendStats` vazio.
- Viz Vega de frequência presente no YouTube `[NM]`.
- Plugin referencia os três IDs do space NM; redirect de plataforma desativado.

## URLs úteis

- Space home: https://isc.metodosdigitais.org/s/nm---space-de-testes/app/home#/
- [NM] YouTube: https://isc.metodosdigitais.org/s/nm---space-de-testes/app/dashboards#/view/fce8bb7f-7ee5-40ec-ba2c-85da02390e1e
- [NM] Instagram: https://isc.metodosdigitais.org/s/nm---space-de-testes/app/dashboards#/view/54783f04-9d09-4d12-9ae9-4c445877f991
- [NM] WhatsApp: https://isc.metodosdigitais.org/s/nm---space-de-testes/app/dashboards#/view/d512d611-ca25-4b4c-8fa5-bb3d73c8ea24

## Limitações

1. **Sem `create_index`:** o usuário não pode criar índice ES novo; a frequência YouTube ficou em Vega (dados no saved object), não em índice dedicado.
2. **Embed anônimo:** o space `nm---space-de-testes` exige login; iframes do carrossel WP podem pedir autenticação (diferente de `/s/public`).
3. **Lens vacinas:** a série temporal foi recriada na cópia (não é mais TSVB); validar visualmente se a forma da área bate com o print no intervalo desejado.
4. **Ambiente local:** PHP CLI não está disponível nesta máquina para lint; revisão estática do plugin foi feita.

## Recomendações

1. Pedir privilege `create_index`/`write` em um índice `*_nm` e migrar os 19 termos do Vega para ES + Lens/Data View.
2. Antes de produção pública: promover cópias aprovadas para `/s/public` (ou habilitar anonymous no space de testes só se a política de segurança permitir).
3. Manter prefixo `[NM]` e o mapa em `data/exports/nm_space_state.json` como fonte de verdade dos IDs.
4. Smoke visual no Kibana autenticado + navegação do carrossel em `/por-plataforma/`.
