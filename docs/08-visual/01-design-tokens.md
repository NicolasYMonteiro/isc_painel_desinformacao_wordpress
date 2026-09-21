# V02 — Design tokens (tema claro estrito)

| Campo | Valor |
|-------|-------|
| Fase | **V02** |
| Branch | `feature/visual-refactor-v2` |
| Data | 2026-09-21 |
| Arquivo | `wp-content/plugins/dsn-dashboard/assets/css/design-tokens.css` |
| Base | Brief institucional + auditoria V01 (PCDaS) |
| Status gate | **AGUARDANDO APROVAÇÃO** |

---

## Princípios

1. **`--dsn-theme: light` apenas** — não existe token ou seletor dark ativo.
2. **Zero hard-code** de cor nos componentes futuros: só `var(--dsn-*)`.
3. Fundo com luminosidade &lt; 30% = **BUG**, exceto footer (`--dsn-primary-dark` / `#0C326F`).
4. Valores alinhados ao brief; validados contra referência V01 (página clara + footer navy).

---

## Paleta (`:root` / `[data-dsn-theme="light"]`)

| Token | Valor | Uso |
|-------|-------|-----|
| `--dsn-theme` | `light` | Identidade; proíbe dark |
| `--dsn-primary` | `#1351B4` | Texto de marca, links, botões |
| `--dsn-primary-dark` | `#0C326F` | **Só** footer e hover de botão |
| `--dsn-accent` | `#FFCD07` | Destaques pontuais (nunca fundo de bloco grande) |
| `--dsn-bg` | `#FFFFFF` | Fundo principal de todos os blocos |
| `--dsn-bg-alt` | `#F8F8F8` | Faixas alternadas (ex.: breadcrumb) |
| `--dsn-border` | `#E6E6E6` | Bordas |
| `--dsn-text` | `#333333` | Texto principal |
| `--dsn-text-soft` | `#555555` | Texto secundário |
| `--dsn-success` | `#168821` | Δ positivo / OK |
| `--dsn-warning` | `#FF8C00` | Alerta |
| `--dsn-danger` | `#E52207` | Δ negativo / erro |

### Tipografia

| Token | Valor |
|-------|-------|
| `--dsn-font-family` | `"Rawline", "Raleway", "Open Sans", system-ui, sans-serif` |
| `--dsn-font-size-h1` | `32px` |
| `--dsn-font-size-sub` | `16px` |

### Gráficos (alvo host + Kibana/Shiny)

| Token | Valor |
|-------|-------|
| `--dsn-chart-bg` | `#FFFFFF` |
| `--dsn-chart-grid` | `#F0F0F0` |
| `--dsn-chart-axis` | `#CCCCCC` |
| `--dsn-chart-ink` | `#333333` |

---

## Aliases de migração (legado → claro)

Para não quebrar seletores antigos durante a refatoração:

| Legado | Agora aponta para |
|-------|-------------------|
| `--dsn-color-bg` | `var(--dsn-bg)` |
| `--dsn-color-surface` | `var(--dsn-bg)` |
| `--dsn-color-accent` | `var(--dsn-primary)` |
| `--dsn-color-text` | `var(--dsn-text)` |
| `--dsn-color-kpi-up` | `var(--dsn-success)` |
| `--dsn-color-kpi-down` | `var(--dsn-danger)` |

> **Nota V02:** `dsn-dashboard.css` ainda redefine cores escuras depois deste arquivo até as fases de aplicação (V03+). Os tokens claros já existem e são a **fonte canônica**.

---

## Bloqueio de tema escuro

No CSS, há comentário-bloqueio explícito:

```css
/* [data-dsn-theme="dark"], .dark, .theme-dark, .dsn-theme-dark { // NÃO USAR } */
```

Nenhum seletor dark recebe regras.

---

## Regra de largura — `.dsn-container`

```css
.dsn-container {
  width: 80%;           /* --dsn-container-width-desktop */
  margin-left: auto;
  margin-right: auto;
}

@media (max-width: 1023px) {
  .dsn-container {
    width: 100%;        /* --dsn-container-width-mobile */
  }
}
```

| Viewport | Largura alvo |
|----------|--------------|
| ≥ 1024px | **80%**, centralizado |
| &lt; 1024px | **100%** |
| Proibido | `100vw` em desktop; largura fixa em `px` no container |

Validação visual da aplicação do container fica para fases de layout (não nesta V02).

---

## Mapa vs V01 (referência)

| Brief DSN | PCDaS (V01) | Decerença aceita |
|-----------|-------------|------------------|
| primary `#1351B4` | navy/rosa marca | DSN usa azul institucional do brief |
| bg `#FFFFFF` | branco | alinhado |
| bg-alt `#F8F8F8` | faixa breadcrumb clara | alinhado |
| text `#333333` | `rgb(29,37,68)` | brief manda `#333` |
| footer `#0C326F` | footer `rgb(29,37,68)` | brief: primary-dark |

---

## Enfileiramento

`design-tokens.css` é registrado **antes** de `dsn-dashboard.css` em `class-dsn-dashboard.php` (dependência `dsn-design-tokens`).

---

## Gate V02

**Status: AGUARDANDO APROVAÇÃO**

Próxima fase sugerida: plano de refatoração / aplicação dos tokens no shell (conforme cadeia V03+ do brief).

Responda **"ok, avance"** para continuar.
