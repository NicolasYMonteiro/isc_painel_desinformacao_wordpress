# Landing Desktop - 3 — Requisitos de implementação

| Campo | Valor |
|-------|-------|
| Projeto | DSN-DASH |
| Artefato | REQ-LANDING-D3 |
| Fonte da verdade | Figma `LANDING-PAGE_PAINEL`, fileKey `mze5Z8ISccBLRUZIUVGkqT`, frame visível **Desktop - 3** (`85:2`), 1440 × 6416 |
| URL | https://www.figma.com/design/mze5Z8ISccBLRUZIUVGkqT/LANDING-PAGE_PAINEL?node-id=0-1 |
| Data | 2026-09-30 |
| Estado | Aprovado para implementação por fases |

Este documento descreve **o que** a landing deve refletir. Cada fase tem objetivo, limite, escopo, critério de conclusão e padrão ouro. Uma fase só começa depois que a anterior cumpre o próprio padrão ouro.

---

## Decisões fechadas

Estas decisões não se reabrem dentro das fases.

1. **A página reflete o Desktop - 3 por completo.** Frames ocultos não entram: Desktop - 1 (`1:2`) e Desktop - 2 (`24:153`). Camadas `hidden` dentro do Desktop - 3 também não entram (os grupos “Nav Items” duplicados).
2. **O bloco do painel cresce.** A altura é dinâmica. O retângulo cinza de 1440 × 1197 (`85:36`, `#636363`) e a palavra “PAINEL” em 96 px são só marcação de espaço no Figma. Não vão para a página. O bloco acompanha a altura do dashboard e do carrossel já produzidos.
3. **Textos e informações visíveis são literais.** Não se reescreve, resume, traduz nem “melhora” copy. O que não está escrito no Desktop - 3 não é inventado.
4. **O miolo do slot é o produto atual.** Entram a barra de eixos (Por Tema / Por Plataforma) e o carrossel do plugin (slides, KPIs, gráficos, controles). Não entram o header institucional DSN-DASH (gov, ISC, marca, menu Sobre/Metodologia) nem o footer azul do plugin.
5. **A landing rola na vertical.** Isso vale só para esta página e substitui, nela, o RNF-002 e o RF-003 (host sem scroll). O carrossel de dentro do slot continua lateral. As rotas `/por-tema/` e `/por-plataforma/` não são redesenhadas por este requisito.

---

## Fora de todas as fases

- Redesenhar mosaico, embeds Kibana/Shiny, número de slides, seed, filtros ou tokens internos do painel.
- Aplicar a paleta verde da landing dentro do dashboard.
- Travar o slot em 1197 px, em `100vh` ou em `overflow: hidden` que corte gráfico.
- Criar frame mobile que o Figma não tem. O aceite visual é em **1440 px de largura**. Abaixo disso a ordem do conteúdo se mantém e não surge layout novo.
- Busca do Desktop - 1.
- URLs, manchetes, artigos, corpos de acordeão ou cards que não existam no arquivo.
- Editar o arquivo Figma.

---

## Padrão ouro transversal

Comparar a landing renderizada, em viewport de 1440 px, com o frame Desktop - 3, seção por seção.

Passa quando:

- a ordem das seções é a deste documento;
- cada string do [anexo de cópia](#anexo-a--cópia-literal) aparece igual, inclusive pontuação e capitalização;
- nenhuma string fora do anexo aparece no chrome da landing;
- o slot não contém o retângulo `#636363` nem o rótulo “PAINEL”;
- o slot contém o dashboard e o carrossel atuais e a seção fica mais alta se o slide precisar;
- a página rola até o rodapé;
- cor, fonte e asset não listados na [tabela de tokens confirmados](#tokens-confirmados) não são aproximados: o valor é lido do nó indicado antes de pintar.

---

## Tokens confirmados

Valores já lidos do arquivo. Usar estes. Não substituir pela paleta azul do plugin (`#1351B4`, Rawline) na landing.

| Uso | Valor | Nó |
|-----|--------|-----|
| Menu e borda/título do acordeão | `#269126`, Inter Black | `85:71`, `109:8` |
| Título do hero | `#ab1919`, Inter Bold, 36 px | `85:15` |
| Corpo do hero | `#005c00`, Inter Bold, 18 px | `85:15` |
| Barra do header | `#f5f5f5` | `87:159` |
| Título da faixa de metodologia | `#f5f5f5`, Inter Black, 64 px | `85:16` |
| Corpo da faixa de metodologia | `#f5f5f5`, Inter Medium, 24 px; trecho em Inter Black | `85:24` |
| Superfície do acordeão | branco, raio 8 px, borda 1 px `#269126` | `109:5` |
| Título do item do acordeão | `#269126`, Inter Black, 20 px | `105:4` |
| Corpo aberto do tópico 1 | preto, Inter Regular, 12 px | `109:15` |
| Rótulo e retângulo do slot | não publicar | `85:37`, `85:36` |

Fills lidos no render do Desktop - 3 (a leitura direta do nó ficou bloqueada pelo limite do plano Figma; o valor abaixo é o pixel do frame):

| Superfície | Valor | Nó |
|------------|--------|-----|
| Faixa verde de metodologia | `#4DA34D` | `85:13` |
| Faixa verde de equipe | `#269126` | `85:9` |
| Faixa do rodapé | degradê `#41A02B` → `#319021` → `#217F16` → `#106D0A` → `#086505` | `85:10` |
| Pílula de ícones do header | `#005C00` | `87:158` |
| Títulos de seção | `#269126` | `85:17` |
| Botões “ACESSE AQUI” e “FALE CONOSCO” | `#AB1919`, rótulo `#F5F5F5` | `85:44`, `85:47` |
| Manchetes das notícias e pergunta de contato | `#AB1919` | `85:68` |
| Título de publicação | `#4B3E30` | `85:54` |

Fonte da landing: **Inter** (Regular, Medium, Bold, Black). O painel, dentro do slot, mantém a fonte que já usa.

---

## Ordem obrigatória das seções

1. Cabeçalho
2. Apresentação
3. Metodologia (faixa + acordeão)
4. Painel (dashboard + carrossel, altura dinâmica)
5. Notícias
6. Projeto de comunicação
7. Publicações científicas
8. Equipe
9. Entre em contato
10. Rodapé (redes + assinaturas)

O item de menu **DISSEMINAÇÃO** leva à seção Notícias. Os outros itens levam à seção de mesmo nome. **PAINEL** leva ao slot, não a `/por-tema/`.

---

## LP-1 — Travar cópia, tokens e assets

### Objetivo

Congelar o que a implementação pode usar: textos do anexo A, cores já confirmadas, fills que ainda faltam e os arquivos de imagem do Desktop - 3.

### Limite

Não montar a página. Não aproximar cor. Não redrawar logo, textura, ilustração, fotos, cards de comunicação nem a faixa de assinaturas. Não exportar camadas ocultas.

### Escopo

- Completar a tabela de fills com o hex lido de cada nó pendente.
- Exportar, a partir do Desktop - 3, os rasters usados na arte: logo (`85:3`), texturas (`131:33`, `131:34`), ilustração do hero (`85:78` e elipses `92:167`–`92:170`), fotos das três notícias, três cards de comunicação, marca do rodapé (`85:77`) e faixa de assinaturas (`85:76`).
- Guardar os assets no repositório da landing, com nome estável e sem URL temporária do Figma.

### Critério de conclusão

A tabela de tokens não tem linha “a confirmar”. Cada asset do escopo existe em arquivo local e corresponde ao nó de origem.

### Padrão ouro

Um revisor abre o Desktop - 3 e o arquivo de asset lado a lado. O asset é o mesmo desenho do nó, não uma recriação. Nenhum texto do anexo A foi alterado nesta fase.

---

## LP-2 — Casca da página

### Objetivo

Criar a superfície WordPress da landing, com a ordem das dez seções, fundo de textura e rolagem vertical.

### Limite

Seções ainda podem estar vazias, exceto o fundo. Não inserir o dashboard. Não estilizar com `--dsn-primary` / Rawline. Não fixar `overflow: hidden` na página. Não transformar `/por-tema/` nem `/por-plataforma/` nesta landing.

### Escopo

- Página inicial (ou template dedicado) que renderiza as dez seções na ordem obrigatória, com âncoras estáveis.
- Fundo com `textura 1` na metade superior e `textura 2` na metade inferior, como no frame.
- Largura de referência 1440 px. Faixas verdes e o slot do painel são full-bleed. O miolo de texto segue as margens do frame (conteúdo útil começando perto de x = 150).

### Critério de conclusão

Em 1440 px, a página mostra as dez regiões em ordem, rola até o fim e usa as texturas exportadas. O plugin do painel permanece intacto nas rotas atuais.

### Padrão ouro

A sequência visual bate com o Desktop - 3 de cima a baixo. Não há barra gov, marca DSN-DASH nem footer azul do plugin nesta página.

---

## LP-3 — Cabeçalho

### Objetivo

Reproduzir o header do Desktop - 3: logo, menu e pílula de ícones.

### Limite

Não recolocar a busca. Não usar o header `.dsn-site`. Não nomear os quatro ícones da pílula com redes que o arquivo não nomeia. Sem URL no arquivo, o ícone não ganha link inventado.

### Escopo

- Barra `#f5f5f5`, altura próxima de 150 px.
- Logo exportado à esquerda (`85:3`).
- Menu central, Inter Black 14 px `#269126`: APRESENTAÇÃO, METODOLOGIA, PAINEL, DISSEMINAÇÃO, PUBLICAÇÕES CIENTÍFICAS. Cada item é âncora da seção definida acima.
- Pílula à direita com os quatro ícones do frame (`85:4` a `85:7` dentro de `87:158`), usando o asset ou a composição do arquivo.

### Critério de conclusão

Os cinco rótulos são exatamente os do anexo A. O clique em cada um desloca a página até a seção correspondente. O header do plugin não aparece.

### Padrão ouro

Em 1440 px, o header alinhado ao topo do Desktop - 3: mesma barra, mesmo logo, mesmos cinco rótulos, mesma pílula à direita. Nenhum campo “Digite aqui a sua busca”.

---

## LP-4 — Apresentação

### Objetivo

Reproduzir o hero: título, dois parágrafos e a ilustração da rede.

### Limite

Não resumir o texto. Não trocar a ilustração por ícone ou SVG novo. Não adicionar botão, busca ou subtítulo que não esteja no frame.

### Escopo

- Título e os dois parágrafos do anexo A, com as cores e os pesos da tabela de tokens.
- Composição da rede à direita, com os assets da LP-1, na relação de tamanho do frame (círculo grande, nós, imagem central).

### Critério de conclusão

O texto do hero é idêntico ao anexo A, caractere a caractere. Título vermelho `#ab1919`, corpo verde `#005c00`.

### Padrão ouro

O bloco, sobre a textura, corresponde ao trecho do Desktop - 3 entre o header e a faixa verde: coluna de texto à esquerda, rede à direita, sem elementos extras.

---

## LP-5 — Metodologia

### Objetivo

Reproduzir a faixa “Como foi feita a coleta dos dados?” e o acordeão de seis itens.

### Limite

Não escrever corpo para os tópicos 2 a 6. O único corpo autorizado é o do tópico 1, no anexo A. Não copiar esse corpo para os outros tópicos. Não trazer o texto expandido duplicado do Desktop - 2.

### Escopo

- Faixa full-bleed com a cor lida de `85:13` na LP-1.
- Título em três linhas, Inter Black 64 px, `#f5f5f5`.
- Parágrafos da faixa em Inter Medium 24 px, `#f5f5f5`, com o trecho em Inter Black indicado no anexo A.
- Seis botões fechados, 800 px de largura de referência, gap 13 px, borda `#269126`, raio 8 px, títulos numerados do anexo A, chevron para baixo.
- Ao abrir o tópico 1, mostrar os três bullets do anexo A (12 px, preto) e o chevron para cima, como no símbolo aberto `109:10`.
- Tópicos 2 a 6 alternam o chevron e não exibem parágrafo ausente no arquivo.

### Critério de conclusão

Os seis títulos fechados batem com o anexo A. Só o tópico 1 revela texto, e esse texto é o dos três bullets. A faixa usa o hex registrado na LP-1, não um verde estimado.

### Padrão ouro

Estado fechado idêntico ao acordeão do Desktop - 3. Estado aberto do tópico 1 idêntico ao componente aberto do arquivo. Nenhum bullet extra.

---

## LP-6 — Painel e carrossel no slot

### Objetivo

Ocupar o lugar do retângulo cinza com o dashboard e o carrossel já produzidos, em altura dinâmica.

### Limite

Não publicar o rótulo “PAINEL” nem o fundo `#636363`. Não cortar slide, KPI ou gráfico para caber em 1197 px. Não redesenhar o miolo do painel para a paleta verde. Não envolver o slot com `.dsn-site` nem com `.dsn-footer`. Não mudar o comportamento das rotas `/por-tema/` e `/por-plataforma/`.

### Escopo

- Modo de incorporação do que o plugin já renderiza: barra Por Tema / Por Plataforma e o carrossel (slides, indicadores, setas, embeds).
- A seção cresce com o conteúdo do slide ativo. Altura automática, sem máximo que comprima o gráfico.
- Troca Por Tema / Por Plataforma continua disponível dentro do slot, com os mesmos slides de hoje.
- A âncora PAINEL do header aponta para esta seção.

### Critério de conclusão

Na landing, o slot mostra o painel operacional. Um slide alto aumenta a seção e empurra Notícias para baixo, sem scroll interno obrigatório e sem corte. O header e o footer do plugin não aparecem nessa página. Nas rotas antigas, o painel segue como está.

### Padrão ouro

O Desktop - 3 marca só a posição: o painel vem depois do acordeão e antes de Notícias, em largura total. A altura de produção é a do carrossel real, não a do retângulo de 1197 px. O que se vê dentro é o dashboard atual, reconhecível, com carrossel operável.

---

## LP-7 — Disseminação: notícias e comunicação

### Objetivo

Reproduzir as seções NOTÍCIAS e PROJETO DE COMUNICAÇÃO.

### Limite

Não criar quarta matéria nem quarto card. Não inventar link. Não reconstruir em HTML o miolo dos posters de comunicação: eles entram como imagem exportada. Não reutilizar o CSS do carrossel do painel (setas azuis, “Visão N de 4”).

### Escopo

- Título NOTÍCIAS e as três manchetes do anexo A, na cor lida de `85:68`.
- Três fotos exportadas, na ordem do frame, com a seta lateral desenhada.
- Título PROJETO DE COMUNICAÇÃO e os três cards-imagem, com a seta lateral desenhada.
- Se a seta não tiver destino no arquivo, ela permanece visual e não abre conteúdo inventado.

### Critério de conclusão

As três manchetes são literais. Existem três cards de notícia e três de comunicação, somente os exportados. O carrossel do painel, mais acima, não muda de estilo por causa destas setas.

### Padrão ouro

O trecho entre o fim do slot e PUBLICAÇÕES CIENTÍFICAS corresponde ao Desktop - 3: duas fileiras de três peças, títulos de seção verdes, seta à direita de cada fileira, sem item extra.

---

## LP-8 — Publicações científicas

### Objetivo

Reproduzir a lista desenhada e a paginação `01 | 02 | 03 | 04`.

### Limite

Não substituir o placeholder “Título completo e oficial do artigo/PB aqui” por título real que não esteja no arquivo. Não preencher as páginas 02, 03 e 04. Não inventar URL para “ACESSE AQUI”.

### Escopo

- Título PUBLICAÇÕES CIENTÍFICAS.
- Três linhas visíveis, nesta ordem de selos: Artigo Científico, Policy Briefs, Policy Briefs.
- Cada linha tem o título placeholder do anexo A e o botão ACESSE AQUI, na cor lida de `85:44`.
- Paginação com `01` em destaque e `02`, `03`, `04` visíveis, como no frame. Só a página 01 tem linhas.

### Critério de conclusão

A página 01 mostra exatamente três linhas, com esses selos e esse título repetido. As páginas 02–04 não listam artigo inventado.

### Padrão ouro

A lista e a paginação batem com o trecho do Desktop - 3 imediatamente acima da faixa EQUIPE, inclusive o placeholder.

---

## LP-9 — Equipe, contato e rodapé

### Objetivo

Reproduzir as três faixas finais.

### Limite

Não reordenar nomes, não omitir participante e não incluir pessoa ausente do parágrafo. Não desenhar formulário. Não apontar “FALE CONOSCO”, `pecsoficial` ou `labhdufba` para URL que o arquivo não contém. Não trocar a faixa de assinaturas por logos soltos de outra origem.

### Escopo

- Faixa EQUIPE, cor lida de `85:9`, título e parágrafo único do anexo A.
- Faixa ENTRE EM CONTATO, com a pergunta e o botão FALE CONOSCO na cor lida de `85:47`.
- Rodapé, cor lida de `85:10`: marca exportada, título REDES SOCIAIS, ícones e os rótulos `pecsoficial` e `labhdufba`, mais a imagem de assinaturas (`85:76`).

### Critério de conclusão

O parágrafo da equipe é o do anexo A, completo. O contato tem uma frase e um botão, sem campos. O rodapé mostra os dois rótulos de rede e a faixa de assinaturas exportada.

### Padrão ouro

Do título EQUIPE até o fim da arte, a landing corresponde ao Desktop - 3. A página termina nessa faixa, sem o footer DSN-DASH.

---

## LP-10 — Aceite integrado

### Objetivo

Fechar a landing como uma página só, contra o Desktop - 3 e contra o painel real.

### Limite

Não abrir exceção visual “quase igual”. Não corrigir copy do Figma nesta fase. Não voltar a fixar a altura do slot.

### Escopo

- Percorrer a página em 1440 px: menu, hero, acordeão (tópico 1 aberto e um tópico sem corpo), slot com troca de eixo e avanço do carrossel, notícias, comunicação, publicações, equipe, contato e rodapé.
- Conferir que a rolagem da página continua depois que o carrossel fica mais alto que o viewport.
- Registrar o que divergir do padrão ouro de cada fase. Divergência de copy ou de asset reprova a fase dona daquele bloco.

### Critério de conclusão

Todas as fases LP-1 a LP-9 continuam cumprindo o próprio padrão ouro ao mesmo tempo, na mesma página.

### Padrão ouro

Um revisor, com o Desktop - 3 ao lado, reconhece a mesma página. A única diferença estrutural admitida é a altura do bloco do painel, ocupada pelo dashboard e pelo carrossel produzidos, em vez do retângulo cinza com a palavra PAINEL.

---

## Anexo A — Cópia literal

Única copy autorizada na landing. Fora do slot do painel, texto que não está aqui não se publica.

### Menu

APRESENTAÇÃO · METODOLOGIA · PAINEL · DISSEMINAÇÃO · PUBLICAÇÕES CIENTÍFICAS

### Apresentação

**Título**

Ecossistemas multiplataforma e ataques à integridade da informação em saúde: Impactos, padrões de disseminação e estratégias de mitigação

**Parágrafo 1**

O projeto investiga como conteúdos falsos e imprecisos circulam nas redes digitais e impactam negativamente a cobertura vacinal e especialmente a vacinação infantil. Desenvolvida pelo Programa Integrado de Economia, Tecnologia e Inovação em Saúde (PECS/ISC/UFBA) em parceria com o Laboratório de Humanidades Digitais (LABHDUFBA) e financiada pelo CNPq, a iniciativa combina análise de redes complexas, mineração de textos, Machine Learning e análise linguística multimodal para subsidiar ações do SUS e fortalecer a comunicação pública em saúde.

**Parágrafo 2**

Como um dos principais produtos dessa investigação, o Painel de Monitoramento da Desinformação sobre Vacinas reúne e disponibiliza dados coletados no YouTube, Telegram, Instagram e WhatsApp. A ferramenta foi projetada para divulgar os achados da pesquisa, apoiar gestores e profissionais de saúde e capacitar a população no reconhecimento de conteúdos enganosos, transformando evidências científicas em uma estratégia ativa de enfrentamento à infodemia.

### Metodologia — faixa

**Título**

Como foi feita a coleta dos dados?

**Corpo** (o trecho entre asteriscos é Inter Black; os asteriscos não se publicam)

A coleta de dados é realizada por meio de uma *metodologia computacional, contínua e não interventiva,* desenvolvida pelo LABHDUFBA.

O processo combina automação em tempo real, mapeamento de redes e validação qualitativa, respeitando diretrizes éticas e de anonimização.

### Acordeão — títulos

1. Mapeamento e Seleção de Fontes
2. Extração e Armazenamento
3. Filtragem e Curadoria para o Painel
4. Recorte Temporal e Plataformas Monitoradas
5. Critérios para a seleção dos dados incluídos no Painel
6. Metodologias Qualitativas

### Acordeão — corpo somente do tópico 1

- Técnica "Bola de neve digital": Identificação de redes, canais e grupos a partir do monitoramento de links compartilhados entre diferentes plataformas.
- Listas de Termos e Atores-Chave: Utilização de palavras-chave temáticas (como vacina, COVID-19 e teorias conspiratórias) e monitoramento direto de produtores frequentes de conteúdo desinformativo.
- Filtros de Relevância: Seleção baseada em engajamento, popularidade, frequência de postagens e tamanho da audiência (ex.: perfis abertos no Instagram com mais de 20 mil seguidores e alcance relevante).

### Notícias

**Título da seção:** NOTÍCIAS

1. PECS na mídia: Jornal A TARDE destaca pesquisa sobre desinformação e vacinas
2. 1º Seminário Desinformação sobre Vacinas expõe desafios para recuperar confiança nas campanhas de imunização
3. Conteúdo sobre vacinas que antes era encontrado na 'deepweb', hoje é acessível nas plataformas, diz pesquisadora

### Comunicação

**Título da seção:** PROJETO DE COMUNICAÇÃO

Conteúdo visual: três imagens do frame. Sem título HTML adicional.

### Publicações

**Título da seção:** PUBLICAÇÕES CIENTÍFICAS

| Ordem | Selo | Título | Ação |
|-------|------|--------|------|
| 1 | Artigo Científico | Título completo e oficial do artigo/PB aqui | ACESSE AQUI |
| 2 | Policy Briefs | Título completo e oficial do artigo/PB aqui | ACESSE AQUI |
| 3 | Policy Briefs | Título completo e oficial do artigo/PB aqui | ACESSE AQUI |

Paginação visível: `01 | 02 | 03 | 04`

### Equipe

**Título:** EQUIPE

Coordenação: Maria da Glória Teixeira Participantes: Leonardo Fernandes Nascimento; Marcele Carneiro Paim; Bruno Leonardo Calmon de Siqueira Olivatto; Alan Delazeri Mocellim; Alexandre Barbosa Fraga; Leticia Maria Costa da Nobrega Cesarino; Bruno José Rodrigues Durães; Geoffrey Rockwell; Dmitri Cerboncini Fernandes; Eric Brasil Nepomuceno; Joyce Louback Lourenco; Mariana Giorgetti Valente; Rosana Silva Moore Wedderburn; Louise Lima Karczeski; Jonatã França Bittencourt; Jorge Henrique Silvestre Barbosa; Alisson Magalhães Soares; Ricardo Sodré Andrade; Tarssio Brito Barreto; Arthur da Silva Lopes; Lucas Iago Moura da Silva; Jéfte Batista de Oliveira; Juciane Pereira de Jesus; e Silvia Rocha Walz.

### Contato

**Título:** ENTRE EM CONTATO

Quer reportar problemas, precisa de ajuda ou tem sugestões?

**Botão:** FALE CONOSCO

### Rodapé

**Título:** REDES SOCIAIS

**Rótulos:** pecsoficial · labhdufba

Marca e assinaturas institucionais: imagens exportadas, sem reescrita.
