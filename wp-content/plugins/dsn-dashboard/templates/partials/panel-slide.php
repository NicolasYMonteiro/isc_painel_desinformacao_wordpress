<?php
/**
 * Conteúdo de um slide do painel institucional (título → filtros → KPIs → gráficos).
 *
 * @var array $slide {title, subtitle, kicker?, kpis, charts}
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

<section class="dsn-kpis" aria-label="Indicadores">
  <div class="dsn-kpis__head">
    <h2 class="dsn-kpis__heading">Indicadores principais</h2>
    <p class="dsn-kpis__lead">Resumo do período selecionado, com variação em relação ao ano anterior.</p>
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

<section class="dsn-charts" aria-label="Gráficos">
  <div class="dsn-charts__head">
    <h2 class="dsn-charts__heading">Gráficos</h2>
    <p class="dsn-charts__lead">Visualizações do painel — a casca está pronta; os dados entram nas próximas fases.</p>
  </div>
  <div class="dsn-charts__grid">
    <?php foreach ($charts as $chart) :
        $cid = esc_attr((string) ($chart['id'] ?? ''));
        $ctitle = esc_html((string) ($chart['title'] ?? 'Gráfico'));
        $csub = esc_html((string) ($chart['subtitle'] ?? ''));
        ?>
      <article class="dsn-chart-card" data-chart-id="<?php echo $cid; ?>">
        <header class="dsn-chart-card__header">
          <h3 class="dsn-chart-card__title"><?php echo $ctitle; ?></h3>
          <?php if ($csub !== '') : ?>
            <p class="dsn-chart-card__subtitle"><?php echo $csub; ?></p>
          <?php endif; ?>
        </header>
        <div class="dsn-chart-card__body" role="img" aria-label="Área reservada para o gráfico">
          <div class="dsn-chart-card__placeholder">
            <span class="dsn-chart-card__placeholder-text">Área do gráfico</span>
          </div>
        </div>
      </article>
    <?php endforeach; ?>
  </div>
</section>
