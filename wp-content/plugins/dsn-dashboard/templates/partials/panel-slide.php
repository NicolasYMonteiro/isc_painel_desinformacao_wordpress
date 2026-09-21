<?php
/**
 * Slide institucional V13 — mosaico Grid 12 (≥3 KPI + embed Kibana barra/linha, mesma fatia).
 *
 * @var array $slide {title, subtitle, kicker?, pattern?, slice?, kpis, charts, embed?}
 * @var string $dsn_page
 */
if (!defined('ABSPATH')) {
    exit;
}

$slide = $slide ?? [];
$title = (string) ($slide['title'] ?? '');
$subtitle = (string) ($slide['subtitle'] ?? '');
$kicker = (string) ($slide['kicker'] ?? 'Análise visual · dados fictícios');
$kpis = $slide['kpis'] ?? [];
$charts = $slide['charts'] ?? [];
$pattern = strtoupper((string) ($slide['pattern'] ?? 'C'));
$slice = $slide['slice'] ?? ['dimension' => 'global', 'value' => 'all'];
$embed = $slide['embed'] ?? null;
$pattern_mod = 'dsn-mosaic-inst--pattern-' . strtolower($pattern);
?>
<section class="dsn-title">
  <p class="dsn-title__kicker"><?php echo esc_html($kicker); ?></p>
  <h1 class="dsn-title__heading"><?php echo esc_html($title); ?></h1>
  <p class="dsn-title__sub"><?php echo esc_html($subtitle); ?></p>
  <div class="dsn-title__meta">
    <span class="dsn-title__meta-item"><strong>Organização</strong> DSN-DASH</span>
    <span class="dsn-title__meta-item"><strong>Período</strong> 2021–2024</span>
    <span class="dsn-title__meta-item"><strong>Eixo</strong> <?php echo ($dsn_page ?? '') === 'plataforma' ? 'Por plataforma' : 'Por tema'; ?></span>
  </div>
</section>

<section class="dsn-filters" aria-label="Filtros">
  <div class="dsn-filters__head">
    <h2 class="dsn-filters__heading">Filtros</h2>
    <p class="dsn-filters__lead">Refine a visão por tema, plataforma, ano e estado.</p>
  </div>
  <div class="dsn-filters__row">
    <label class="dsn-filters__label">
      <span class="dsn-filters__label-text">Tema</span>
      <select class="dsn-filters__select" disabled aria-disabled="true">
        <option>Todos os temas</option>
        <option>Eleição</option>
        <option>Vacinas</option>
        <option>Saúde</option>
      </select>
    </label>
    <label class="dsn-filters__label">
      <span class="dsn-filters__label-text">Plataforma</span>
      <select class="dsn-filters__select" disabled aria-disabled="true">
        <option>Todas as plataformas</option>
        <option>WhatsApp</option>
        <option>YouTube</option>
        <option>Facebook</option>
      </select>
    </label>
    <label class="dsn-filters__label">
      <span class="dsn-filters__label-text">Ano</span>
      <select class="dsn-filters__select" disabled aria-disabled="true">
        <option>2021–2024</option>
        <option>2024</option>
        <option>2023</option>
      </select>
    </label>
    <label class="dsn-filters__label">
      <span class="dsn-filters__label-text">Estado</span>
      <select class="dsn-filters__select" disabled aria-disabled="true">
        <option>Todos os estados</option>
        <option>SP</option>
        <option>RJ</option>
        <option>MG</option>
      </select>
    </label>
    <div class="dsn-filters__actions">
      <button type="button" class="dsn-filters__submit" disabled>Aplicar filtros</button>
    </div>
  </div>
  <p class="dsn-filters__hint">Os filtros serão ligados aos dados nas próximas fases.</p>
</section>

<div class="dsn-mosaic-inst <?php echo esc_attr($pattern_mod); ?>"
     data-mosaic-pattern="<?php echo esc_attr($pattern); ?>"
     data-slice-dimension="<?php echo esc_attr((string) ($slice['dimension'] ?? '')); ?>"
     data-slice-value="<?php echo esc_attr((string) ($slice['value'] ?? '')); ?>"
     data-has-bars="1"
     data-has-line="1">

  <section class="dsn-kpis mosaic-cell mosaic-cell--kpis" aria-label="Indicadores">
    <div class="dsn-kpis__head">
      <h2 class="dsn-kpis__heading">Indicadores principais</h2>
      <p class="dsn-kpis__lead">Resumo da mesma fatia dos gráficos abaixo.</p>
    </div>
    <?php
    if ($kpis !== []) {
        echo DSN_KPI::render_grid($kpis);
    } else {
        echo '<div class="dsn-kpis__grid">';
        echo '<div class="dsn-kpis__placeholder">Indicador indisponível</div>';
        echo '<div class="dsn-kpis__placeholder">Indicador indisponível</div>';
        echo '<div class="dsn-kpis__placeholder">Indicador indisponível</div>';
        echo '</div>';
    }
    ?>
  </section>

  <section class="dsn-charts mosaic-cell mosaic-cell--charts" aria-label="Gráficos do mosaico">
    <div class="dsn-charts__head">
      <h2 class="dsn-charts__heading">Mosaico analítico</h2>
      <p class="dsn-charts__lead">Barras estratificadas e série temporal mensal (2021–2024) na mesma fatia.</p>
    </div>

    <ul class="dsn-charts__slots" aria-label="Componentes do mosaico">
      <?php foreach ($charts as $chart) :
          $kind = esc_attr((string) ($chart['kind'] ?? 'chart'));
          $ctitle = esc_html((string) ($chart['title'] ?? 'Gráfico'));
          $csub = esc_html((string) ($chart['subtitle'] ?? ''));
          ?>
        <li class="dsn-charts__slot dsn-charts__slot--<?php echo $kind; ?>" data-chart-kind="<?php echo $kind; ?>">
          <span class="dsn-charts__slot-title"><?php echo $ctitle; ?></span>
          <?php if ($csub !== '') : ?>
            <span class="dsn-charts__slot-sub"><?php echo $csub; ?></span>
          <?php endif; ?>
        </li>
      <?php endforeach; ?>
    </ul>

    <?php if (is_array($embed) && !empty($embed['src'])) :
        $natural_h = (int) ($embed['natural_h'] ?? 700);
        ?>
      <article class="dsn-chart-card dsn-chart-card--mosaic" data-chart-id="mosaic-embed">
        <header class="dsn-chart-card__header">
          <h3 class="dsn-chart-card__title"><?php echo esc_html((string) ($embed['title'] ?? 'Visualizações')); ?></h3>
          <p class="dsn-chart-card__subtitle">Painéis Kibana · tema claro · fatia única</p>
        </header>
        <div class="dsn-chart-card__body">
          <div class="embed-wrapper dsn-embed-frame dsn-embed-frame--mosaic"
               data-natural-h="<?php echo (int) $natural_h; ?>"
               style="--dsn-embed-natural-h: <?php echo (int) $natural_h; ?>px">
            <div class="dsn-state dsn-state--loading" hidden>Carregando visualização…</div>
            <div class="dsn-state dsn-state--error" hidden>Visualização temporariamente indisponível</div>
            <iframe
              class="dsn-embed-iframe"
              title="<?php echo esc_attr((string) ($embed['title'] ?? 'Mosaico Kibana')); ?>"
              src="<?php echo esc_url((string) $embed['src']); ?>"
              loading="lazy"
              scrolling="no"
              referrerpolicy="no-referrer-when-downgrade"
              allow="fullscreen"
            ></iframe>
          </div>
        </div>
      </article>
    <?php else : ?>
      <div class="dsn-charts__grid">
        <article class="dsn-chart-card">
          <div class="dsn-chart-card__body" role="img" aria-label="Área reservada para o gráfico">
            <div class="dsn-chart-card__placeholder">
              <span class="dsn-chart-card__placeholder-text">Área do gráfico</span>
            </div>
          </div>
        </article>
      </div>
    <?php endif; ?>
  </section>
</div>
