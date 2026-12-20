# Ajuste do painel na landing — Requisitos de implementação

| Campo | Valor |
|-------|-------|
| Projeto | DSN-DASH |
| Artefato | REQ-PAINEL-LANDING-AJ |
| Origem | Prints de 2026-09-30 (gráficos com faixa vazia; linha cinza vertical na metodologia) e pedido de cor e de fonte |
| Relação | Complementa [requisitos-landing-desktop-3.md](requisitos-landing-desktop-3.md). Onde os dois discordam, vale este arquivo |
| Data | 2026-09-30 |
| Estado | Aprovado para implementação por fases |

Cada fase tem objetivo, limite, escopo, critério de conclusão e padrão ouro. Uma fase só começa depois que a anterior cumpre o próprio padrão ouro.

---

## Decisões fechadas

1. **A paleta do painel passa a ser a da landing.** Azul `#1351B4` e navy `#0C326F` saem do chrome do dashboard e das séries dos gráficos. Entram os verdes já medidos no Desktop - 3: `#4DA34D`, `#269126`, `#005C00`. O vermelho `#AB1919` continua só nos títulos e botões editoriais da landing. Não vira cor de série.
2. **O gráfico cresce para ocupar o card.** A faixa branca sob o último gráfico do print não é margem de respiro. Some porque a área plotada aumenta na horizontal e na vertical, não porque o card encolhe em volta de um gráfico do mesmo tamanho.
3. **A linha cinza vertical não faz parte do desenho.** some. O losango claro do fundo permanece.
4. **O texto aberto do acordeão deixa de ser 12 px.** O corpo explicativo, quando o bloco expande, fica em **16 px**. Os títulos dos seis itens continuam em 20 px. Esta decisão substitui, só nesse corpo, o 12 px do Desktop - 3.
5. **Copy, rotas e estrutura da landing não se reabrem** (exceto a supersessão editorial abaixo). Ausência de links inventados, altura dinâmica do slot e as páginas `/por-tema/` e `/por-plataforma/` seguem valendo. A troca de cor do painel vale nas duas rotas e no slot, porque é o mesmo dashboard.

6. **Supersessão editorial (Proposta Landing Page).** A copy da Apresentação, da intro de Metodologia, dos corpos do acordeão **1–4** e da Equipe passa a seguir [`Proposta Landing Page.md`](../../Proposta%20Landing%20Page.md), sobrescrevendo o Anexo A do Desktop - 3 nesses trechos. Os tópicos **5–6** do acordeão e as publicações científicas continuam sem corpo/títulos inventados até haver texto oficial.

---

## O que este arquivo revoga no requisito da landing

Só isto, e nada mais:

- “Não aplicar a paleta verde da landing dentro do dashboard.”
- “Não redesenhar embeds” **na parte de cor da série e de preenchimento do card.** Número de slides, eixos, títulos dos gráficos e dados não entram nessa revogação.
- O corpo do acordeão em 12 px.
- A regra “Não escrever corpo para os tópicos 2 a 6” **somente para os tópicos 2–4**, quando o texto vem da Proposta Landing Page. Tópicos 5–6 continuam sem corpo inventado.
- A cópia literal do Anexo A **somente** em Apresentação, intro de Metodologia, acordeão 1–4 e Equipe (substituídas pela Proposta).

---

## Fora de todas as fases

- Inventar corpo para os tópicos 5 e 6 do acordeão.
- Inventar títulos/URLs de publicações, contato ou redes.
- Mudar a ordem das seções, o menu, as fotos, os cards de comunicação ou o rodapé.
- Trocar quantos gráficos existem, quais fatias eles mostram, ou o texto dos eixos e títulos.
- Pintar série de dado de `#AB1919`.
- Cortar rótulo, eixo ou legenda para “caber”.
- Travar de novo a altura do slot em 1197 px.
- Apagar o padrão de losangos do fundo. O que sai é a emenda, não a textura.

---

## Paleta que o painel passa a usar

| Papel no painel | Valor | Deixa de ser |
|-----------------|--------|----------------|
| Barra Por Tema / Por Plataforma, barra do título do card, seta ativa do carrossel | `#269126` | `#1351B4` |
| Hover desses controles | `#005C00` | `#0C326F` |
| Série principal (barras) | `#269126` | azul do print |
| Série de linha | `#005C00` | verde-água do print |
| Escala do mapa de calor | do claro `#E7F6E4` ao `#005C00` | escala azul |
| Fundo do card e da página do painel | branco | — |
| Perigo e variação negativa | `#E52207`, como já está | — |

`#4DA34D` permanece a faixa “Como foi feita a coleta dos dados?”. Não substitui a barra do painel.

---

## AJ-1 — Linha cinza vertical

### Objetivo

Eliminar a linha vertical que aparece à direita do acordeão em tela larga.

### Limite

Não remover o fundo de losangos. Não acrescentar faixa, borda ou coluna no lugar da linha. Não alterar o acordeão nesta fase.

### Escopo

A linha do print coincide com a emenda de `texture-band.png` em `.lp-bg`, repetida a cada 1440 px. Em viewport maior que 1440 px essa emenda cai ao lado da coluna central. O fundo precisa repetir sem costura visível, ou cobrir a viewport sem uma junta vertical.

### Critério de conclusão

Em 1440 px, 1600 px e 1920 px, a seção de metodologia não mostra uma reta vertical contínua que não pertença ao desenho do losango.

### Padrão ouro

O trecho do print (faixa verde, seis itens fechados, fundo claro) permanece igual, sem a linha à direita dos cartões.

---

## AJ-2 — Fonte do detalhe da coleta

### Objetivo

Aumentar a leitura do texto que aparece quando um bloco da coleta é expandido.

### Limite

Não mudar o título de 20 px dos seis itens. Não mudar os 24 px da faixa verde. Não alterar o wording do tópico 1. Não criar parágrafos para os tópicos 2 a 6.

### Escopo

O painel aberto (`.lp-acc__panel`), hoje em 12 px. O alvo é 16 px, peso regular, cor preta, entrelinha folgada o bastante para a lista não colar (em torno de 1,45). Vale para qualquer corpo que esse painel vier a mostrar.

### Critério de conclusão

Com o tópico 1 aberto, os três bullets medem 16 px. Os títulos “1. Mapeamento…” a “6. Metodologias Qualitativas” continuam em 20 px. O texto é o mesmo do anexo A.

### Padrão ouro

O bloco aberto continua o cartão branco de borda `#269126`. Só o corpo cresce em relação ao Desktop - 3. Título do item e chevron não mudam de tamanho.

---

## AJ-3 — Cor do chrome do painel

### Objetivo

A barra do painel e os controles do carrossel deixam o azul e usam o verde da landing.

### Limite

Não recolorir hero, menu, notícias, publicações, equipe ou rodapé: eles já estão na paleta. Não trocar a cor das séries nesta fase. Não mudar rótulos “Por Tema” e “Por Plataforma”.

### Escopo

Barra de eixos, estado ativo, setas do carrossel e a barra vertical do título do card, no slot da landing e nas rotas `/por-tema/` e `/por-plataforma/`. Valores da tabela de paleta.

### Critério de conclusão

Não resta `#1351B4` nem `#0C326F` nesse chrome. A seta do print, hoje azul, fica verde `#269126` com ícone claro. Hover usa `#005C00`.

### Padrão ouro

O painel, encaixado na landing, não introduz uma segunda identidade azul. O verde do chrome é o mesmo `#269126` do menu e dos títulos de seção.

---

## AJ-4 — Cor das séries

### Objetivo

Barras, linha e mapa de calor deixam o azul e passam à escala verde da landing.

### Limite

Não usar `#AB1919` como cor de dado. Não apagar rótulos numéricos, eixos, títulos dos painéis nem as abas internas do embed. Não mudar o dado plotado. Manter contraste suficiente para a linha não se confundir com a barra: linha `#005C00`, barra `#269126`.

### Escopo

Séries do embed Kibana e dos gráficos Shiny do mesmo dashboard, nos dois eixos (tema e plataforma) e em todos os slides. A escala do mapa de calor vai de `#E7F6E4` a `#005C00`.

### Critério de conclusão

No slide do print (“Mosaico — WhatsApp”), a linha não é mais verde-água, as barras não são mais azuis e o mapa de calor não é mais azul. O mesmo vale para um slide de Por Tema. Nenhum gráfico do carrossel permanece na paleta azul antiga.

### Padrão ouro

Quem olha o card reconhece as mesmas cores verdes da página em volta. Títulos, números e grades continuam legíveis em fundo branco.

---

## AJ-5 — Gráficos preenchem o card

### Objetivo

A área plotada ocupa o container do dashboard por completo, na horizontal e na vertical.

### Limite

Não eliminar a faixa vazia só diminuindo o card e deixando o desenho do gráfico no tamanho atual. Não cortar eixo, rótulo ou legenda. Não sobrepor as setas “Visão N de N” aos gráficos. Não remover um dos gráficos do mosaico para sobrar espaço.

### Escopo

O card do print: linha e mapa de calor na parte de cima, barras embaixo, e a faixa branca larga entre o eixo “Menções” e a borda inferior do card. Essa faixa passa a ser área de gráfico. A largura útil das barras e da linha acompanha a largura interna do card, descontada só a margem que o próprio card já usa nas laterais.

### Critério de conclusão

No mesmo tipo de tela do print, a distância entre o fim da área plotada (eixo ou última marca) e a borda interna de baixo do card não passa de 24 px, fora rótulo de eixo. A mesma regra vale para as laterais. Título do card e abas continuam visíveis. O carrossel segue operável e a seção continua crescendo com o conteúdo, sem corte.

### Padrão ouro

O card do print sem o vazio branco sob as barras. Os três gráficos (linha, mapa de calor, barras) repartem a altura do card. Nada de faixa morta no meio nem embaixo.

---

## AJ-6 — Aceite integrado

### Objetivo

Confirmar os quatro ajustes ao mesmo tempo, na landing e num slide de cada eixo.

### Limite

Não reabrir copy, links ou a altura dinâmica do slot. Não tratar “quase verde” ou “quase sem linha” como pronto.

### Escopo

Percorrer a home em 1440 px e em 1920 px: metodologia (acordeão aberto e fechado), slot do painel com troca Por Tema / Por Plataforma e avanço do carrossel, e as rotas `/por-tema/` e `/por-plataforma/` só para ver se o chrome e as séries acompanharam a cor.

### Critério de conclusão

AJ-1 a AJ-5 continuam verdadeiros na mesma página. A landing fora do painel não mudou de texto nem de seção.

### Padrão ouro

Tela larga sem a reta cinza. Acordeão aberto a 16 px. Painel e gráficos na paleta verde da landing. Card de gráfico preenchido, sem a faixa vazia do print.
