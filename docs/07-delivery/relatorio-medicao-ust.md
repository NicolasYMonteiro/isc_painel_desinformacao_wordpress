# Relatório de Medição UST — Evolução DSN-DASH

## Protótipo → Produção

| Campo | Valor |
|-------|-------|
| **Produto** | DSN-DASH — Painel de análise descritiva de propagação de desinformação |
| **Baseline** | Repositório protótipo (WordPress + Kibana/ES + Shiny; demo local, dados fictícios) |
| **Objeto** | Ajustes + melhorias + implantação até go-live |
| **Valor unitário da UST** | **R$ 100,00** |
| **Equivalência IFPUG** | 10 UST = 1 PF (1 UST = 0,10 PF) |
| **Fórmula** | UST = Horas estimadas × Fator de complexidade |
| **Subtotal** | Subtotal (R$) = UST × Valor Unitário (R$) |
| **Data** | 22/09/2026 |
| **Norma de referência** | IFPUG / ISO/IEC 20926 (equivalência paramétrica UST↔PF) |
| **Planilha** | [`relatorio-medicao-ust.xlsx`](relatorio-medicao-ust.xlsx) |

---

## 1. Decisões de escopo (cliente)

| Decisão | Impacto |
|---------|---------|
| Gráficos Kibana e R/Shiny **vêm prontos** (terceiros); equipe **não** trata dados | Excluídos ETL, seed e criação de dashboards analíticos; permanece integração no host |
| Painel **público** (acesso anônimo) | Excluída autenticação de usuários/embeds |
| Filtros **obrigatórios** e funcionais em **Elastic/Kibana e R/Shiny** | Item de filtros com complexidade Alta |
| Hospedagem **ainda indefinida** | Implantação estimada com contingência ±20% |

---

## 2. Inventário resumido do protótipo

| Área | Situação atual |
|------|----------------|
| **UI** | 2 páginas (`/por-tema/`, `/por-plataforma/`), layout institucional, KPIs, carrossel; filtros desabilitados; nav com `href="#"` |
| **Slides** | 3 no layout institucional (RF exige 4); 4 no layout legado |
| **Integrações** | Embeds Kibana via iframe; Shiny sobe como serviço, não embutido no institucional |
| **APIs do plugin** | Sem REST/AJAX próprios |
| **Dados** | Seed fictício (fora do escopo desta contratação) |
| **Admin plugin** | Ausente |
| **Produção** | Só Docker Compose local; sem HTTPS/cloud |
| **Testes** | Pytest + Playwright local; CI sem E2E |

Evidências principais: plugin `wp-content/plugins/dsn-dashboard/`, `docs/01-requirements/`, `docs/07-delivery/release-notes.md`, `docs/08-visual/03-plano-refatoracao-visual.md`.

---

## 3. Tabela de referência de complexidade

| Complexidade | Fator UST/hora | Exemplos |
|--------------|---------------:|----------|
| Baixa | 1,0 | Ajuste simples, texto, correção pontual |
| Média | 1,5 | Nova visão, endpoint simples, página de conteúdo |
| Alta | 2,0 | Integração com API/iframe externo, filtros cross-engine |
| Muito Alta | 3,0 | Arquitetura de implantação, refatoração estrutural de infra |

---

## 4. Tabela final de medição UST

| # | Item | Categoria | Complexidade | Horas | Fator | UST | Valor Unitário (R$) | Subtotal (R$) |
|---|------|-----------|--------------|------:|------:|----:|--------------------:|--------------:|
| 1 | Criação das páginas do painel (Por Tema / Por Plataforma), shell institucional (header, carrossel, KPIs, slides) e integração dos gráficos Kibana e Shiny fornecidos por terceiros (iframes, framing, URLs, tema claro) | Melhoria / Integração | Alta | 40 | 2,0 | 80 | 100,00 | 8.000,00 |
| 2 | Polimento de homogeneidade visual e chrome residual dos iframes | Ajuste / UI | Baixa | 8 | 1,0 | 8 | 100,00 | 800,00 |
| 3 | Correções de acessibilidade remanescentes (WCAG / axe) nas páginas do painel | Ajuste / Qualidade | Média | 10 | 1,5 | 15 | 100,00 | 1.500,00 |
| 4 | Habilitar filtros (Tema, Plataforma, Ano, Estado) com efeito real nos gráficos Kibana **e** Shiny | Melhoria / Funcional | Alta | 48 | 2,0 | 96 | 100,00 | 9.600,00 |
| 5 | Páginas institucionais mínimas (Sobre, Metodologia, Contato) substituindo links placeholder | Melhoria / Conteúdo | Média | 16 | 1,5 | 24 | 100,00 | 2.400,00 |
| 6 | Endurecimento mínimo para painel público (ES não exposto, CSP/`frame-ancestors`, HTTPS, secrets) | Implantação / Segurança | Alta | 20 | 2,0 | 40 | 100,00 | 4.000,00 |
| 7 | Implantação em produção (hospedagem a definir): DNS, reverse proxy, orquestração, smoke test | Implantação / Infra | Muito Alta | 40 | 3,0 | 120 | 100,00 | 12.000,00 |
| 8 | CI/CD básico com E2E Playwright em ambiente de staging | Implantação / Qualidade | Alta | 20 | 2,0 | 40 | 100,00 | 4.000,00 |
| 9 | Testes de aceite, go-live e handover técnico | Implantação / Go-live | Média | 20 | 1,5 | 30 | 100,00 | 3.000,00 |
| 10 | Documentação operacional / runbook (troca de URLs de gráficos, restart, checklist) | Ajuste / Docs | Baixa | 10 | 1,0 | 10 | 100,00 | 1.000,00 |
| 11 | Sustentação pós-produção — 3 meses (20 h/mês) — *opcional* | Sustentação | Média | 60 | 1,5 | 90 | 100,00 | 9.000,00 |

> **Cálculo:** UST = Horas × Fator · Subtotal (R$) = UST × Valor Unitário (R$). Na planilha XLSX esses campos usam fórmulas Excel.

### Justificativas técnicas (rastreabilidade)

| # | Justificativa |
|---|---------------|
| 1 | Entrega principal do produto: páginas WP do painel, shortcode/shell institucional e consumo via iframe dos gráficos Kibana/Shiny já prontos (sem criar as visualizações). |
| 2 | Ajustes pontuais de chrome Kibana/Shiny para percepção de produto único. |
| 3 | Suite axe existente; fechamento de gaps para ambiente público. |
| 4 | Filtros na UI estão `disabled`; Kibana usa `_g` fixo; Shiny não recebe parâmetros do host — integração cross-engine. |
| 5 | Navegação institucional com `href="#"` sem páginas WP correspondentes. |
| 6 | Demo sem segurança ES/Kibana adequada a exposição pública. |
| 7 | Release atual só cobre Compose local; hospedagem alvo ainda indefinida. |
| 8 | CI atual não executa Playwright; falta promoção staging → produção. |
| 9 | Pacote de aceite e go-live em stack multi-serviço. |
| 10 | Manual de demo existe; falta runbook de operação pós-go-live. |
| 11 | Pacote opcional de estabilização (bugs, textos, monitoramento). |

---

## 5. Totais

### 5.1 Escopo principal (itens 1–10)

| Métrica | Valor |
|---------|------:|
| **Total de horas** | **232 h** |
| **Total de UST** | **463 UST** |
| **PF equivalente** | **46,3 PF** |
| **Valor total a cobrar** | **R$ 46.300,00** |

### 5.2 Com sustentação opcional (itens 1–11)

| Métrica | Valor |
|---------|------:|
| Total de horas | 292 h |
| Total de UST | 553 UST |
| PF equivalente | 55,3 PF |
| Valor total | **R$ 55.300,00** |

### 5.3 Contingência de escopo (hospedagem indefinida)

| Faixa | Intervalo sobre R$ 46.300,00 |
|-------|-----------------------------|
| ±10% | R$ 41.670,00 – R$ 50.930,00 |
| **±20% (recomendada)** | **R$ 37.040,00 – R$ 55.560,00** |

**Valor âncora sugerido para proposta (+20%):** **R$ 55.560,00**  
*(463 UST × R$ 100,00 × 1,20)*

---

## 6. Premissas

1. Valor da UST = **R$ 100,00**.
2. Baseline = código e documentação do repositório atual; esforço mede o **delta** até produção.
3. Gráficos Kibana e Shiny são **entregues prontos** por terceiros (URLs/IDs + parâmetros documentados); o item 1 cobre apenas a **página-host e a integração**.
4. O fornecedor dos gráficos **expõe filtros** (Tema, Plataforma, Ano, Estado) consumíveis via URL, API de embed ou mecanismo equivalente.
5. Painel **público**; sem login de usuário final.
6. Elasticsearch **não** fica exposto à internet.
7. Hospedagem será definida posteriormente; o item 7 cobre implantação típica e pode ser reestimado.
8. Conteúdo editorial das páginas institucionais (item 5) é fornecido pelo cliente.
9. Catálogos de domínio (plataformas, temas, UFs, anos) permanecem estáveis.
10. Análises permanecem **descritivas** (sem ML).

---

## 7. Exclusões (não incluído neste valor)

- Ingestão, limpeza, seed, ETL ou qualquer tratamento de dados
- Criação/modelagem dos dashboards e gráficos Kibana ou R/Shiny *(responsabilidade de terceiros)*
- Autenticação, área logada ou controle de acesso por perfil
- Admin do plugin e observabilidade avançada *(fora deste escopo)*
- Custos de infraestrutura cloud (IaaS/PaaS), DNS e certificados SSL
- Licenças comerciais de terceiros (Elastic, ShinyProxy Enterprise etc.)
- Redesign completo fora do plano visual já iniciado
- Machine learning, NLP ou coleta automática em redes sociais
- Sustentação além dos 3 meses do item 11 (salvo renovação)
- Alterações de escopo após aprovação, sem aditivo UST

---

## 8. Fases de faturamento

| Fase | Escopo | Itens | UST | Valor (R$) | Marco de faturamento |
|------|--------|-------|----:|-----------:|----------------------|
| **Fase 1 — Ajustes e correções** | Página do painel + integração, polimento, a11y, runbook | 1, 2, 3, 10 | 113 | 11.300,00 | Painel navegável com gráficos de terceiros embutidos |
| **Fase 2 — Melhorias e novas funcionalidades** | Filtros e páginas institucionais | 4, 5 | 120 | 12.000,00 | Filtros operando em Kibana e Shiny |
| **Fase 3 — Implantação, testes e go-live** | Segurança, deploy, CI, aceite | 6, 7, 8, 9 | 230 | 23.000,00 | Ambiente em produção + go-live |
| **Fase 4 — Sustentação (opcional)** | 3 meses pós-produção | 11 | 90 | 9.000,00 | Mensal: 30 UST / R$ 3.000,00 |

**Sugestão de pagamento:** 30% na assinatura · 40% no aceite da Fase 2 · 30% no go-live da Fase 3 · Fase 4 à parte.

---

## 9. Resumo executivo

| | Escopo 1–10 | Com sustentação |
|--|-----------:|----------------:|
| Horas | 232 | 292 |
| UST | **463** | **553** |
| PF | 46,3 | 55,3 |
| Valor (R$ 100/UST) | **R$ 46.300,00** | **R$ 55.300,00** |
| Com contingência +20% | **R$ 55.560,00** | **R$ 66.360,00** |

---

*Documento gerado para uso em proposta comercial. Baseline: inventário do repositório `isc_painel_desinformacao_wordpress` (plugin `dsn-dashboard`, RF/RNF, release notes e backlog visual). Planilha com fórmulas: `relatorio-medicao-ust.xlsx`.*
