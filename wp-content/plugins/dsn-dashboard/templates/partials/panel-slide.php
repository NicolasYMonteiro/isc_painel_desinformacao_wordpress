<?php
/**
 * Slide institucional — título + embed Kibana (filtros/KPIs ficam no Elastic).
 *
 * @var array $slide {title, subtitle, kicker?, pattern?, slice?, charts, embed?}
 * @var string $dsn_page
 */
if (!defined('ABSPATH')) {
    exit;
}

$slide = $slide ?? [];
$slide_layout = (string) ($slide['layout'] ?? '');
if ($slide_layout === 'vac-desinfo') {
    include DSN_DASH_PATH . 'templates/partials/panel-slide-vac-desinfo.php';
    return;
}
$title = (string) ($slide['title'] ?? '');
$subtitle = (string) ($slide['subtitle'] ?? '');
$kicker = (string) ($slide['kicker'] ?? 'Análise visual · dados fictícios');
$charts = $slide['charts'] ?? [];
$pattern = strtoupper((string) ($slide['pattern'] ?? 'C'));
$slice = $slide['slice'] ?? ['dimension' => 'global', 'value' => 'all'];
$embed = $slide['embed'] ?? null;
$embeds = $slide['embeds'] ?? [];
if ($embeds === [] && is_array($embed) && !empty($embed['src'])) {
    $embeds = [$embed];
}
$stack = count($embeds) > 1;
$pattern_mod = 'dsn-mosaic-inst--pattern-' . strtolower($pattern) . ($stack ? ' dsn-mosaic-inst--grid' : '');
?>
<section class="dsn-title">
  <p class="dsn-title__kicker"><?php echo esc_html($kicker); ?></p>
  <h1 class="dsn-title__heading"><?php echo esc_html($title); ?></h1>
  <p class="dsn-title__sub"><?php echo esc_html($subtitle); ?></p>
</section>

<div class="dsn-mosaic-inst <?php echo esc_attr($pattern_mod); ?>"
     data-mosaic-pattern="<?php echo esc_attr($pattern); ?>"
     data-slice-dimension="<?php echo esc_attr((string) ($slice['dimension'] ?? '')); ?>"
     data-slice-value="<?php echo esc_attr((string) ($slice['value'] ?? '')); ?>"
     data-has-bars="1"
     data-has-line="1">

  <section class="dsn-charts mosaic-cell mosaic-cell--charts" aria-label="Gráficos do mosaico">
    <?php if (!$stack && $charts !== []) : ?>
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
    <?php endif; ?>

    <?php if ($stack) : ?>
      <div class="dsn-embed-grid">
        <?php foreach ($embeds as $embed_item) :
            if (!is_array($embed_item) || empty($embed_item['src'])) {
                continue;
            }
            $embed_title = (string) ($embed_item['title'] ?? 'Visualizações');
            $cell_mod = trim((string) ($embed_item['cell_class'] ?? ''));
            ?>
        <article class="dsn-embed-grid__cell<?php echo $cell_mod !== '' ? ' ' . esc_attr($cell_mod) : ''; ?>" data-chart-id="<?php echo esc_attr((string) ($embed_item['dashboard'] ?? 'mosaic-embed')); ?>">
          <h3 class="dsn-embed-grid__title"><?php echo esc_html($embed_title); ?></h3>
          <div class="dsn-embed-grid__frame">
            <iframe
              class="dsn-embed-iframe"
              title="<?php echo esc_attr($embed_title); ?>"
              src="<?php echo esc_url((string) $embed_item['src']); ?>"
              loading="eager"
              referrerpolicy="no-referrer-when-downgrade"
              allow="fullscreen"
            ></iframe>
          </div>
        </article>
        <?php endforeach; ?>
      </div>
    <?php elseif ($embeds !== []) :
        $embed_item = $embeds[0];
        $natural_h = (int) ($embed_item['natural_h'] ?? 700);
        $embed_title = (string) ($embed_item['title'] ?? 'Visualizações');
        $allow_scroll = !empty($embed_item['scroll']);
        $frame_mod = $allow_scroll ? ' dsn-embed-frame--scroll' : '';
        ?>
      <article class="dsn-chart-card dsn-chart-card--mosaic dsn-chart-card--bare<?php echo $allow_scroll ? ' dsn-chart-card--scroll' : ''; ?>" data-chart-id="<?php echo esc_attr((string) ($embed_item['dashboard'] ?? 'mosaic-embed')); ?>">
        <div class="dsn-chart-card__body">
          <div class="embed-wrapper dsn-embed-frame dsn-embed-frame--mosaic<?php echo esc_attr($frame_mod); ?>"
               data-natural-h="<?php echo (int) $natural_h; ?>"
               data-scroll="<?php echo $allow_scroll ? '1' : '0'; ?>"
               style="--dsn-embed-natural-h: <?php echo (int) $natural_h; ?>px">
            <div class="dsn-state dsn-state--loading" hidden>Carregando visualização…</div>
            <div class="dsn-state dsn-state--error" hidden>Visualização temporariamente indisponível</div>
            <iframe
              class="dsn-embed-iframe"
              title="<?php echo esc_attr($embed_title); ?>"
              data-src="<?php echo esc_url((string) $embed_item['src']); ?>"
              src="about:blank"
              loading="eager"
              scrolling="<?php echo $allow_scroll ? 'yes' : 'no'; ?>"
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
