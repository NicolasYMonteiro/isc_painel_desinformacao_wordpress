<?php
/**
 * Template parcial — layout institucional vertical (TASK-V03).
 * Estrutura canônica: header → breadcrumb → title → filters → kpis → charts → footer
 * Todos os blocos dentro de `.dsn-container` (80% / 100%).
 *
 * Variáveis esperadas (escopo include):
 * @var string $dsn_page           'tema'|'plataforma'
 * @var string $dsn_title
 * @var string $dsn_subtitle
 * @var string $dsn_breadcrumb
 *
 * Zero estilo inline. Cores só via design-tokens + dashboard.css.
 */
if (!defined('ABSPATH')) {
    exit;
}

$dsn_page = $dsn_page ?? 'tema';
$dsn_title = $dsn_title ?? 'Painel de desinformação';
$dsn_subtitle = $dsn_subtitle ?? 'Visão geral das menções por tema e plataforma.';
$dsn_breadcrumb = $dsn_breadcrumb ?? 'Início / Por Tema / Visão geral';
?>
<div class="dsn-dashboard dsn-dashboard--institutional"
     data-dsn-theme="light"
     data-dsn-layout="institutional"
     data-page="<?php echo esc_attr($dsn_page); ?>">

  <div class="dsn-container">

    <header class="dsn-header" role="banner">
      <div class="dsn-header__inner">
        <p class="dsn-header__brand">DSN-DASH</p>
        <nav class="dsn-header__nav" aria-label="Eixos do painel">
          <a class="dsn-header__link<?php echo $dsn_page === 'tema' ? ' is-active' : ''; ?>"
             href="<?php echo esc_url(home_url('/por-tema/')); ?>">Por Tema</a>
          <a class="dsn-header__link<?php echo $dsn_page === 'plataforma' ? ' is-active' : ''; ?>"
             href="<?php echo esc_url(home_url('/por-plataforma/')); ?>">Por Plataforma</a>
        </nav>
      </div>
    </header>

    <nav class="dsn-breadcrumb" aria-label="Você está em">
      <p class="dsn-breadcrumb__text"><?php echo esc_html($dsn_breadcrumb); ?></p>
    </nav>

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
        <div class="dsn-charts__placeholder">Gráfico A</div>
        <div class="dsn-charts__placeholder">Gráfico B</div>
      </div>
    </section>

    <footer class="dsn-footer" role="contentinfo">
      <p class="dsn-footer__text">DSN-DASH — dados fictícios para demonstração · layout institucional v2</p>
    </footer>

  </div>
</div>
