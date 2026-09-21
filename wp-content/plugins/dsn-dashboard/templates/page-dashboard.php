<?php
/**
 * Template parcial — layout institucional vertical (TASK-V03).
 * Estrutura: header → title → filters → kpis → charts → footer
 * (breadcrumb removido por feedback do cliente)
 * Todos os blocos dentro de `.dsn-container` (80% / 100%).
 *
 * Variáveis esperadas (escopo include):
 * @var string $dsn_page           'tema'|'plataforma'
 * @var string $dsn_title
 * @var string $dsn_subtitle
 *
 * Zero estilo inline. Cores só via design-tokens + dashboard.css.
 */
if (!defined('ABSPATH')) {
    exit;
}

$dsn_page = $dsn_page ?? 'tema';
$dsn_title = $dsn_title ?? 'Painel de desinformação';
$dsn_subtitle = $dsn_subtitle ?? 'Visão geral das menções por tema e plataforma.';
?>
<div class="dsn-dashboard dsn-dashboard--institutional"
     data-dsn-theme="light"
     data-dsn-layout="institutional"
     data-page="<?php echo esc_attr($dsn_page); ?>">

  <div class="dsn-container">

    <header class="dsn-header" role="banner">
      <div class="dsn-header__inner">
        <a class="dsn-header__brand" href="<?php echo esc_url(home_url('/por-tema/')); ?>">
          <span class="dsn-header__logo" aria-hidden="true">
            <svg class="dsn-header__logo-svg" viewBox="0 0 32 32" width="32" height="32" focusable="false">
              <rect class="dsn-header__logo-bg" width="32" height="32" rx="4"/>
              <path class="dsn-header__logo-mark" d="M8 22V10h4.2c2.4 0 3.9 1.2 3.9 3.1 0 1.3-.7 2.3-1.9 2.8L18 22h-3.2l-3.4-5.4H11V22H8zm3-8.2h1c1.1 0 1.7-.5 1.7-1.3S13.1 11 12 11H11v2.8z"/>
            </svg>
          </span>
          <span class="dsn-header__brand-text">
            <span class="dsn-header__name">DSN-DASH</span>
            <span class="dsn-header__tagline">Painel de desinformação</span>
          </span>
        </a>
        <nav class="dsn-header__nav" aria-label="Eixos do painel">
          <a class="dsn-header__link<?php echo $dsn_page === 'tema' ? ' is-active' : ''; ?>"
             href="<?php echo esc_url(home_url('/por-tema/')); ?>"<?php echo $dsn_page === 'tema' ? ' aria-current="page"' : ''; ?>>Por Tema</a>
          <a class="dsn-header__link<?php echo $dsn_page === 'plataforma' ? ' is-active' : ''; ?>"
             href="<?php echo esc_url(home_url('/por-plataforma/')); ?>"<?php echo $dsn_page === 'plataforma' ? ' aria-current="page"' : ''; ?>>Por Plataforma</a>
        </nav>
      </div>
    </header>

    <section class="dsn-title">
      <h1 class="dsn-title__heading"><?php echo esc_html($dsn_title); ?></h1>
      <p class="dsn-title__sub"><?php echo esc_html($dsn_subtitle); ?></p>
    </section>

    <section class="dsn-filters" aria-label="Filtros">
      <div class="dsn-filters__row">
        <label class="dsn-filters__label">
          <span class="dsn-filters__label-text">Tema</span>
          <select class="dsn-filters__select" disabled>
            <option>Todos os temas</option>
          </select>
        </label>
        <label class="dsn-filters__label">
          <span class="dsn-filters__label-text">Plataforma</span>
          <select class="dsn-filters__select" disabled>
            <option>Todas as plataformas</option>
          </select>
        </label>
        <label class="dsn-filters__label">
          <span class="dsn-filters__label-text">Ano</span>
          <select class="dsn-filters__select" disabled>
            <option>2021–2024</option>
          </select>
        </label>
        <button type="button" class="dsn-filters__submit" disabled>Aplicar filtros</button>
      </div>
      <p class="dsn-filters__hint">Filtros serão ativados nas próximas fases.</p>
    </section>

    <section class="dsn-kpis" aria-label="Indicadores">
      <div class="dsn-kpis__grid">
        <div class="dsn-kpis__placeholder">KPI 1</div>
        <div class="dsn-kpis__placeholder">KPI 2</div>
        <div class="dsn-kpis__placeholder">KPI 3</div>
      </div>
    </section>

    <section class="dsn-charts" aria-label="Gráficos">
      <div class="dsn-charts__grid">
        <div class="dsn-charts__placeholder">Gráfico 1</div>
        <div class="dsn-charts__placeholder">Gráfico 2</div>
        <div class="dsn-charts__placeholder">Gráfico 3</div>
        <div class="dsn-charts__placeholder">Gráfico 4</div>
        <div class="dsn-charts__placeholder">Gráfico 5</div>
      </div>
    </section>

    <footer class="dsn-footer" role="contentinfo">
      <p class="dsn-footer__text">DSN-DASH — dados fictícios para demonstração · layout institucional v2</p>
    </footer>

  </div>
</div>
