# Relatório — Landing PECS Desktop - 4

| Campo | Valor |
|-------|-------|
| Data | 2026-11-12 |
| Fonte | Figma `3GV8NlBgquweJd4eH4qX7U` / node `79:26` |
| Escopo | Chrome da landing WordPress (`[dsn_landing]`) |
| Fora de escopo | Mosaico, Kibana, rotas `/por-tema/` e `/por-plataforma/` |

---

## Relatório das atividades

### 1. Auditoria D3 → D4
- Comparação do markup/CSS vigentes (Desktop - 3) com o frame Desktop - 4.
- Diff principal: header verde + nav branca; hero com copy curta + CTA + seringa 3D; nova seção **MAIS SOBRE O PROJETO**; equipe estruturada; assets novos; links reais em notícias/comunicação/instituições.

### 2. Pipeline de assets
Copiados de `assets/assets novos/` para `wp-content/plugins/dsn-dashboard/assets/img/landing/`:

| Origem | Destino |
|--------|---------|
| Ativo 4 2.png | logo-wide.png |
| Ativo 4 1.png | footer-brand.png |
| assinatura completa 1.png | footer-signatures.png |
| Ícone 3D de vacina… | hero-syringe.png |
| Rectangle 21–23 | news-1…3.png |
| Rectangle 12, 14, 13 | comm-1…3.png |

Baixados do Figma (sem URL temporária em runtime): `org-ufba/isc/pecs/labhd.png`, `chevron-right.svg`, `instagram.svg`, textura D4 → `textura-1.png`.

Fundos pretos de logo/hero/assinatura tratados com canal alpha para sobrepor o verde/cinza da página.

### 3. Markup / CSS / JS
- [`landing.php`](../../wp-content/plugins/dsn-dashboard/templates/landing.php) — estrutura D4, links, CTA, `#mais-sobre`, pílula institucional.
- [`landing.css`](../../wp-content/plugins/dsn-dashboard/assets/css/landing.css) — tokens e layout D4.
- [`landing.js`](../../wp-content/plugins/dsn-dashboard/assets/js/landing.js) — acordeão + scroll suave de âncoras do header/CTA.

### 4. Validação
Checklist estático (PASS):

- Seções e cópia D4 presentes; sem `hero-network` / `social-pill`.
- Assets obrigatórios não vazios.
- CSS: header `#269126`, faixa metodologia `rgba(38,145,38,0.81)`, `.lp-about`, footer `#4cac33→#005c00`.
- Slot `#painel` permanece `chrome=embed` (sem placeholder cinza).

**Limitação de teste ao vivo:** `http://localhost:8080` não estava acessível nesta sessão (stack Docker/WP offline). Aceite visual em viewport 1440 px deve ser confirmado ao subir a demo.

### 5. Documentação
- Requisitos: [`docs/01-requirements/requisitos-landing-desktop-4.md`](../01-requirements/requisitos-landing-desktop-4.md)
- Este relatório.

---

## Limitações e recomendações

1. **Publicações** — títulos e botões “ACESSE AQUI” continuam placeholder (como no Figma); botões desabilitados até haver URLs reais.
2. **Acordeão 5 e 6** — só cabeçalho no frame; sem painel de conteúdo.
3. **FALE CONOSCO** — aponta para `mailto:pecs@ufba.br` (não há URL no Figma); confirmar e-mail oficial com o PECS.
4. **Sem frame mobile** — aceito em 1440 px; em viewports menores a ordem se mantém, sem redesign.
5. **Textura** — o export D4 coincidiu em tamanho com a textura D3; o tratamento invert+multiply permanece. Se o visual de fundo divergir no browser, reexportar `textura 1/2` do Figma em alta e substituir `textura-1.png`.
6. **QA vivo** — após `docker compose up` + bootstrap, abrir a home/`[dsn_landing]` em 1440 px e comparar seção a seção com o screenshot do nó `79:26`.
7. **Deploy** — republicar o plugin no InfinityFree (ou ambiente alvo) para refletir o D4 em produção.

---

## Arquivos alterados / adicionados

- `wp-content/plugins/dsn-dashboard/templates/landing.php`
- `wp-content/plugins/dsn-dashboard/assets/css/landing.css`
- `wp-content/plugins/dsn-dashboard/assets/js/landing.js`
- `wp-content/plugins/dsn-dashboard/assets/img/landing/*` (substituições + org-*, chevron, instagram, hero-syringe)
- `docs/01-requirements/requisitos-landing-desktop-4.md`
- `docs/07-delivery/relatorio-landing-desktop-4.md`
