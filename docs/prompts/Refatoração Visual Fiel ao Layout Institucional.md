[MODO]: agent (com gates de aprovação — pausa e reporta entre fases)

[OBJETIVO GERAL]
Refatorar visualmente o dashboard DSN-DASH para ficar FIEL ao layout institucional
PCDaS/Fiocruz, corrigindo os problemas apontados pelo cliente:
(1) eliminar QUALQUER componente de tema escuro; tema sempre claro;
(2) ajustar largura do painel para 80% em desktop e 100% em telas menores;
(3) reorganizar a página no layout vertical institucional em blocos
    (header → breadcrumb → título → filtros → KPIs → gráficos → footer);
(4) tornar TODOS os gráficos legíveis, com título, eixos rotulados e valores visíveis;
(5) textos amigáveis, sem jargão técnico.
Cada fase tem gate obrigatório antes de avançar.

[CONTEXTO RICO]
- Projeto: DSN-DASH (dashboard de desinformação)
- Stack: WordPress + ElasticSearch/Kibana (iframe) + R/Shiny (iframe) + Docker
- Páginas: 2 (Por Tema / Por Plataforma), carrossel Swiper.js SEM scroll vertical
- Referência canônica: PCDaS/Fiocruz
  (https://pcdas.icict.fiocruz.br/conjunto-de-dados/sistema-de-informacao-sobre-nascidos-vivos/analise-visual/)
- Estado atual: rejeitado 3x pelo cliente. Motivos registrados:
  * Componentes escuros aparecem mesmo com "tema claro"
  * Largura do painel errada em desktop e mobile
  * Layout não segue o padrão vertical em blocos da referência
  * Gráficos feios: sem título, sem rótulos de eixo, sem valores
  * Textos técnicos/genéricos em vez de amigáveis

- FALHAS ANTERIORES QUE ESTE PROMPT DEVE EVITAR (aprendizado):
  * Kibana embutido ignorou tema claro → fundo cinza escuro vazou
  * ggplot2 com tema default (fundo cinza #EBEBEB) → precisou theme_minimal + fundo branco
  * Shiny com Bootstrap dark parcial
  * Largura fixada em 100vw ou com padding gigante em desktop
  * Layout em 2 colunas horizontais em vez de blocos verticais
  * Gráficos sem `labs(title=, x=, y=)` e sem `geom_text` para valores

- Delimitações:
  * NÃO usar NENHUMA cor com luminosidade < 30% como fundo de bloco
  * NÃO usar tema dark em hipótese alguma, nem em iframe de terceiros
  * NÃO quebrar o carrossel. NÃO introduzir scroll vertical na página
  * NÃO alterar dados, apenas apresentação
  * NÃO pular gates. NÃO agrupar fases

[PALETA OBRIGATÓRIA — TEMA CLARO ESTRITO]
- primary      #1351B4   (azul institucional — texto, links, botões)
- primary-dark #0C326F   (APENAS footer e hover de botão)
- accent       #FFCD07   (destaques pontuais, nunca fundo de bloco grande)
- bg           #FFFFFF   (fundo principal de TODOS os blocos)
- bg-alt       #F8F8F8   (fundo de faixa alternada, ex.: breadcrumb)
- border       #E6E6E6   (bordas)
- text         #333333   (texto principal)
- text-soft    #555555   (texto secundário)
- success      #168821
- warning      #FF8C00
- danger       #E52207
Fonte: Rawline (fallback Raleway, Open Sans)
PROIBIDO: qualquer fundo com luminosidade < 30%, exceto footer (#0C326F é a única exceção permitida).

[LAYOUT OBRIGATÓRIO — VERTICAL EM BLOCOS]
Estrutura da página (de cima para baixo, blocos empilhados):
  1. HEADER INSTITUCIONAL        faixa #1351B4, altura fixa, logo + nome + menu
  2. BREADCRUMB                  faixa #F8F8F8, texto #555 discreto
  3. TÍTULO + SUBTÍTULO          H1 32px bold #333 + subtítulo 16px #555
  4. FILTROS                     linha horizontal: selects + botão azul
  5. GRID DE KPIs                ≥ 3 cards em linha (desktop), empilha em mobile
  6. GRID DE GRÁFICOS            ≥ 2 colunas (desktop), empilha em mobile
  7. FOOTER INSTITUCIONAL        faixa #0C326F, texto branco discreto

LARGURA DO PAINEL (CRÍTICO):
- Desktop (≥ 1024px): container com largura 80vw, centralizado (margin auto)
- Mobile/tablet (< 1024px): container com largura 100vw, sem padding lateral exagerado
- Implementar via: .dsn-container { width: 80%; margin: 0 auto; }
                   @media (max-width: 1023px) { .dsn-container { width: 100%; } }
- NUNCA usar 100vw em desktop. NUNCA usar largura fixa em px.

[RASTREABILIDADE]
- Rastreia de: RNF-005, RNF-007, RF-007, RNF-009 (novo: legibilidade de gráficos)
- Rastreia para: TASK-V01..V16, TEST-V01..V12, DEL-VISUAL-v2

[REGRAS GLOBAIS — APLICAM-SE A TODAS AS FASES]
1. REGRA ZERO: antes de qualquer CSS, capturar a referência real (screenshot + CSS
   computado). Se não conseguir capturar → PARAR e pedir screenshots ao usuário.
2. REGRA CLARO: qualquer componente com fundo < 30% luminosidade é BUG — exceto footer.
3. REGRA LARGURA: 80% desktop / 100% mobile — testar em 1280, 1440, 1920 e 375.
4. REGRA LAYOUT: blocos verticais empilhados, conforme estrutura obrigatória.
5. REGRA GRÁFICOS: TODO gráfico (ES ou R) deve ter:
   - Título legível (o que o gráfico mostra)
   - Rótulo do eixo X
   - Rótulo do eixo Y
   - Valores visíveis (rótulos sobre barras/linhas OU tooltip claro)
   - Legenda quando houver múltiplas séries
   - Grid discreto (#F0F0F0), eixos finos (#CCC), fundo branco
6. REGRA TEXTO: linguagem amigável, sem jargão. Ex.:
   - "Menções" (não "doc_count")
   - "Alcance estimado" (não "reach_estimate")
   - "Variação em relação ao ano anterior" (não "YoY delta %")
7. Todos os valores visuais vêm de design-tokens.css. Zero hard-code.
8. Cada fase termina com screenshot antes/depois em /docs/08-visual/assets/.
9. Após cada fase: PARAR, reportar, aguardar "ok, avance".
10. Se qualquer critério falhar → NÃO avançar. Reportar como BUG-V<ID>.
11. Commits [TASK-V<ID>] no branch feature/visual-refactor-v2.

[ENTREGÁVEIS FINAIS]
- /docs/08-visual/00-auditoria-referencia.md
- /docs/08-visual/01-design-tokens.md
- /docs/08-visual/02-diff-atual-vs-referencia.md
- /docs/08-visual/03-plano-refatoracao-visual.md
- /docs/08-visual/04-relatorio-final.md
- /docs/08-visual/assets/*.png
- /wp-plugin/dsn-dashboard/assets/css/design-tokens.css
- /wp-plugin/dsn-dashboard/assets/css/dashboard.css
- /wp-plugin/dsn-dashboard/templates/page-dashboard.php (layout vertical)
- /scripts/visual/theme_dsn.R (ggplot2 claro com títulos/eixos/valores)
- /scripts/visual/kibana-theme.md (config clara do Kibana)
- /docker/kibana/config/kibana.yml + saved objects claros
- /docs/rastreabilidade.csv

[CRITÉRIOS DE CONCLUSÃO GLOBAIS]
- [ ] NENHUM bloco com fundo escuro (exceto footer #0C326F) — verificado por varredura de CSS
- [ ] Painel a 80% em ≥ 1024px e 100% em < 1024px — verificado por screenshot
- [ ] Layout em blocos verticais na ordem exigida — verificado por screenshot
- [ ] TODO gráfico tem título, eixos rotulados e valores visíveis
- [ ] Textos amigáveis (checklist de jargão revisado)
- [ ] Zero scroll vertical em 1280×720 e 1920×1080
- [ ] ES e R visualmente indistinguíveis para leigo
- [ ] axe (a11y) sem erros críticos
- [ ] Relatório final com screenshots lado a lado (referência vs. entregue)

[RELATÓRIO FINAL DA SESSÃO — formato ao fim de CADA fase]
- Fase executada: <V01..V16>
- Status: <APROVADO | BLOQUEADO | AGUARDANDO APROVAÇÃO>
- Artefatos gerados (caminhos)
- Screenshots antes/depois
- Comparação com os 5 pontos de correção do cliente (marcar ✅/❌)
- Riscos/bloqueios abertos
- Próxima fase sugerida + confirmação de que aguarda "ok, avance"

═══════════════════════════════════════════════════════════════════════
EXECUÇÃO EM CADEIA — RODE NA ORDEM. NÃO PULE. NÃO AGRUPE.
═══════════════════════════════════════════════════════════════════════

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V01 — AUDITORIA DA REFERÊNCIA + DIAGNÓSTICO DO ATUAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa:
1. Abrir URL de referência (Playwright/Chrome headless). Capturar full-page 1920×1080.
2. Extrair CSS computado de: header, breadcrumb, título, filtros, KPI card, wrapper de
   gráfico, eixos de gráfico, footer.
3. Capturar screenshot do dashboard ATUAL (2 páginas, slides principais).
4. Inspecionar CSS atual e localizar:
   - Qualquer fundo com luminosidade < 30%
   - Largura atual do container e padding
   - Ordem dos blocos no DOM
   - Configuração de tema do Kibana (fundo do iframe)
   - Tema ggplot2 usado nos gráficos R
5. Escrever /docs/08-visual/00-auditoria-referencia.md com:
   - Screenshot anotado da referência
   - Screenshot do atual com os 5 problemas do cliente apontados
   - Tabela: problema | causa raiz | arquivo/linha responsável
6. Escrever /docs/08-visual/02-diff-atual-vs-referencia.md com diff componente a componente.

Gate: PARAR. Reportar causa raiz de cada um dos 5 problemas. Aguardar "ok, avance".

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V02 — DESIGN TOKENS (TEMA CLARO ESTRITO)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa:
1. Criar /wp-plugin/dsn-dashboard/assets/css/design-tokens.css com as CSS variables
   da paleta obrigatória acima (valores VALIDADOS contra a referência na V01).
2. Adicionar token explícito `--dsn-theme: light;` e NENHUM token dark.
3. Criar regra global: `[data-dsn-theme="dark"], .dark { /* NÃO USAR */ }` como
   comentário-bloqueio, para deixar explícito que tema escuro é proibido.
4. Documentar em /docs/08-visual/01-design-tokens.md.
5. Criar helper: `.dsn-container { width: 80%; margin: 0 auto; }` +
   `@media (max-width: 1023px) { .dsn-container { width: 100%; } }`.

Gate: PARAR. Reportar tokens + regra de largura. Aguardar "ok, avance".

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V03 — LAYOUT VERTICAL EM BLOCOS (esqueleto da página)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: reescrever /wp-plugin/dsn-dashboard/templates/page-dashboard.php para
gerar a estrutura EXATA:
  <header class="dsn-header">           (faixa #1351B4)
  <nav class="dsn-breadcrumb">          (faixa #F8F8F8)
  <section class="dsn-title">           (H1 + subtítulo)
  <section class="dsn-filters">         (selects + botão)
  <section class="dsn-kpis">            (grid de cards)
  <section class="dsn-charts">          (grid de gráficos)
  <footer class="dsn-footer">           (faixa #0C326F)
Todos dentro de `.dsn-container` (80% desktop / 100% mobile).
Zero CSS escuro. Zero estilo inline.

Gate: PARAR. Screenshot do esqueleto vazio com as faixas coloridas. Aguardar "ok, avance".

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V04 — HEADER + BREADCRUMB
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: replicar header institucional (faixa #1351B4, altura 64–72px, logo, nome,
menu à direita) e breadcrumb (faixa #F8F8F8, texto #555, discreto).
Comparar lado a lado com referência.

Gate: PARAR. Screenshot lado a lado. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V05 — TÍTULO + SUBTÍTULO + FILTROS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: título H1 32px bold #333 + subtítulo 16px #555; filtros como linha
horizontal (selects 40px altura, borda 1px #CCC, radius 4px + botão azul sólido).
Textos amigáveis nos labels dos filtros (ex.: "Tema", "Plataforma", "Ano", "Estado").

Gate: PARAR. Screenshot lado a lado. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V06 — CARDS DE KPI (TEMA CLARO)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: cards de KPI:
- Fundo #FFFFFF, borda 1px #E6E6E6, radius 4px, padding 24px, sombra MUITO leve
- Valor em 40px bold #1351B4
- Label em 14px regular #555, texto amigável (ex.: "Total de menções")
- Variação % com seta ↑↓ e cor discreta (success/danger)
- PROIBIDO fundo escuro, gradiente ou cor forte
- Grid: ≥ 3 colunas em desktop, empilha em mobile

Gate: PARAR. Screenshot dos KPIs em 3 resoluções. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V07 — WRAPPER DE GRÁFICOS (casca clara)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: criar `.dsn-chart-card`:
- Fundo #FFFFFF, borda 1px #E6E6E6, radius 4px, padding 16px, sombra leve
- Título do gráfico em 18px bold #333 com barra vertical azul (4px) à esquerda
- Subtítulo opcional em 14px #555
- Área do gráfico com altura fixa via grid (sem scroll interno)
- Grid de gráficos: ≥ 2 colunas em desktop, empilha em mobile

Gate: PARAR. Screenshot do wrapper com placeholder cinza claro. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V08 — CARROSSEL (setas institucionais)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: refatorar setas e indicadores do carrossel:
- Setas circulares 40px, fundo #FFFFFF, borda 1px #1351B4, ícone #1351B4
- Hover: fundo #1351B4, ícone #FFFFFF
- Indicadores discretos (bolinhas pequenas ou linha fina), sem chamar atenção
- Manter Swiper.js funcional

Gate: PARAR. Screenshot + vídeo curto de navegação. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V09 — FOOTER INSTITUCIONAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: footer faixa #0C326F (única exceção de cor escura permitida), texto branco
discreto, links e créditos no padrão da referência.

Gate: PARAR. Screenshot. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V10 — KIBANA EM TEMA CLARO  ⚠️ CRÍTICA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: forçar Kibana a renderizar SEMPRE em tema claro:
1. kibana.yml: garantir `theme:light` (ou equivalente na versão instalada).
2. Query string nos iframes:
   `?embed=true&theme:light=true&hide-filter-bar=true&hide-time-picker=true&_g=(refreshInterval:(pause:!t,value:0),time:(from:...))`
3. Remover QUALQUER saved object com dark theme.
4. Testar em iframe embedado: fundo do iframe DEVE ser #FFFFFF.
5. Se versão do Kibana não suportar forçar tema: aplicar overlay CSS via
   same-origin (se possível) OU aceitar somente gráficos com fundo transparente.

Gate: PARAR. Screenshot do iframe Kibana embedado mostrando fundo BRANCO. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V11 — GRÁFICOS R: TÍTULOS, EIXOS E VALORES  ⚠️ CRÍTICA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: reescrever /scripts/visual/theme_dsn.R com:
- `theme_minimal(base_family = "Rawline")` + `theme(panel.background = element_rect(fill = "white"))`
- PROIBIDO `theme_gray()` (fundo cinza) ou qualquer fundo escuro
- TODO gráfico deve ter:
  * `labs(title = "...", x = "...", y = "...")`
  * `geom_text()` sobre barras OU `geom_label()` para exibir valores
  * Para linhas: `geom_text` nos pontos principais OU tooltip via plotly
  * Legenda clara quando múltiplas séries
- Cores das séries: paleta DSGov (primary + accent + success + warning)
- Aplicar em TODOS os gráficos R existentes
- Rótulos amigáveis ("Menções", "Ano", "Plataforma", "Estado")

Gate: PARAR. Screenshot de 3 gráficos R lado a lado com gráfico Kibana. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V12 — HOMOGENEIZAÇÃO ES ↔ R (tema claro unificado)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: garantir indistinguibilidade visual:
1. Mesma paleta, tipografia, espaçamento, estilo de eixos/grid/legenda.
2. Fundo do iframe: #FFFFFF em AMBOS.
3. Títulos de gráficos com mesmo estilo (barra azul + texto).
4. Teste cego: 3 pessoas de fora apontam qual é ES e qual é R.
   Se acertarem → refazer. Se errarem → aprovado.

Gate: PARAR. Screenshot comparativo + resultado do teste cego. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V13 — MOSAICO DOS SLIDES (KPIs + barras + linha)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: refatorar CADA slide para o padrão mosaico dentro do layout vertical:
- ≥ 3 KPIs (cards V06) no topo do slide
- ≥ 1 gráfico de barras estratificado (com valores visíveis)
- ≥ 1 gráfico de linha (série temporal 4 anos, mensal, com valores nos pontos-chave)
- Opcional: heatmap/donut quando coerente
- Todos os componentes do MESMO slide filtram a MESMA dimensão
- Cabe em 100vh SEM scroll em 1280×720 e 1920×1080
- CSS Grid 12 colunas

Gate: PARAR. Screenshot de 3 slides representativos. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V14 — LARGURA RESPONSIVA (80% / 100%)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa: validar e ajustar largura do painel:
- Desktop (≥ 1024px): `.dsn-container { width: 80%; max-width: 1600px; margin: 0 auto; }`
- Mobile/tablet (< 1024px): `.dsn-container { width: 100%; margin: 0; }`
- Testar em 375, 768, 1024, 1280, 1440, 1920
- ZERO scroll horizontal em qualquer resolução

Gate: PARAR. Screenshots em todas as resoluções. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V15 — AUDITORIA FINAL DE TEMA CLARO + TEXTOS AMIGÁVEIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa:
1. Varredura de CSS: buscar qualquer cor com luminosidade < 30%. Exceto footer
   #0C326F, reportar TODAS as ocorrências como BUG.
2. Inspecionar cada iframe embedado: confirmar fundo branco.
3. Revisar TODOS os textos visíveis: sem jargão técnico (doc_count, YoY, latency).
   Substituir por linguagem amigável. Criar /docs/08-visual/05-glossario-amigavel.md.
4. Verificar que TODO gráfico tem título, eixo X, eixo Y, valores visíveis.

Gate: PARAR. Relatório de auditoria + glossário. Aguardar aprovação.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FASE V16 — VALIDAÇÃO FINAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Tarefa:
1. axe (a11y) — sem erros críticos.
2. Testar em 375, 768, 1024, 1280, 1440, 1920 — sem scroll vertical nem horizontal.
3. Navegar por TODOS os slides — sem quebras.
4. Grep por valores hard-coded fora dos tokens (deve retornar zero).
5. Screenshot final lado a lado: referência PCDaS vs. dashboard entregue.
6. Checklist dos 5 pontos de correção do cliente — marcar ✅/❌ com evidência.
7. /docs/08-visual/04-relatorio-final.md com tudo acima.
8. Atualizar /docs/rastreabilidade.csv.

Gate FINAL: PARAR. Relatório completo. Aguardar validação do cliente.

═══════════════════════════════════════════════════════════════════════
FIM DA CADEIA. Ao concluir cada fase:
  - Reportar no formato "RELATÓRIO FINAL DA SESSÃO"
  - Marcar status (APROVADO | BLOQUEADO | AGUARDANDO)
  - Aguardar "ok, avance" antes da próxima fase
═══════════════════════════════════════════════════════════════════════