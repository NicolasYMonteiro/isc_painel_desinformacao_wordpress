<?php
/**
 * Slide interativo — mapas coropléticos cobertura × desinformação.
 *
 * @var array $slide
 */
if (!defined('ABSPATH')) {
    exit;
}

$slide = $slide ?? [];
$title = (string) ($slide['title'] ?? 'Cobertura vacinal e desinformação');
$subtitle = (string) ($slide['subtitle'] ?? '');
$kicker = (string) ($slide['kicker'] ?? 'WhatsApp · vacinação');
?>
<section class="dsn-title">
  <p class="dsn-title__kicker"><?php echo esc_html($kicker); ?></p>
  <h1 class="dsn-title__heading"><?php echo esc_html($title); ?></h1>
  <p class="dsn-title__sub"><?php echo esc_html($subtitle); ?></p>
</section>

<div class="dsn-vacmap" id="dsn-vacmap" data-dsn-vacmap="1" aria-label="Painel cobertura vacinal e desinformação">
  <div class="dsn-vacmap__filter-bar">
    <p class="dsn-vacmap__filter" aria-live="polite">
      <span class="dsn-vacmap__filter-icon" aria-hidden="true"></span>
      Estado selecionado: <strong class="dsn-vacmap__filter-label">Brasil (todos)</strong>
    </p>
    <button type="button" class="dsn-vacmap__clear" id="dsn-vacmap-clear" disabled>
      Limpar filtros
    </button>
  </div>

  <div class="dsn-vacmap__maps">
    <article class="dsn-vacmap__panel">
      <header class="dsn-vacmap__panel-head">
        <h2 class="dsn-vacmap__panel-title">Cobertura vacinal (%) por estado</h2>
        <p class="dsn-vacmap__panel-sub">Cobertura por UF · vacina/período do filtro · Brasil</p>
      </header>
      <div class="dsn-vacmap__map" id="dsn-vacmap-coverage" role="img" aria-label="Mapa coroplético de cobertura vacinal"></div>
      <div class="dsn-vacmap__legend" id="dsn-vacmap-legend-coverage" aria-hidden="true"></div>
    </article>
    <article class="dsn-vacmap__panel">
      <header class="dsn-vacmap__panel-head">
        <h2 class="dsn-vacmap__panel-title">Índice de desinformação por estado</h2>
        <p class="dsn-vacmap__panel-sub">Índice por UF · mensagens WhatsApp · 19 UFs com texto</p>
      </header>
      <div class="dsn-vacmap__map" id="dsn-vacmap-misinfo" role="img" aria-label="Mapa coroplético de desinformação"></div>
      <div class="dsn-vacmap__legend" id="dsn-vacmap-legend-misinfo" aria-hidden="true"></div>
    </article>
  </div>

  <div class="dsn-vacmap__controls">
    <label class="dsn-vacmap__field">
      <span class="dsn-vacmap__field-label">Vacina</span>
      <select class="dsn-vacmap__select" id="dsn-vacmap-vaccine"></select>
    </label>
    <label class="dsn-vacmap__field">
      <span class="dsn-vacmap__field-label">Período</span>
      <select class="dsn-vacmap__select" id="dsn-vacmap-period"></select>
    </label>
    <p class="dsn-vacmap__hint">Clique em um estado nos mapas para filtrar indicadores e mensagens.</p>
  </div>

  <div class="dsn-vacmap__bottom">
    <section class="dsn-vacmap__messages" aria-label="Mensagens de desinformação">
      <header class="dsn-vacmap__panel-head">
        <h2 class="dsn-vacmap__panel-title dsn-vacmap__messages-title">Mensagens de desinformação coletadas</h2>
        <p class="dsn-vacmap__panel-sub">Amostra por UF · 19 estados com mensagens · mai/2025–jul/2026</p>
      </header>
      <ul class="dsn-vacmap__msg-list" id="dsn-vacmap-messages"></ul>
      <p class="dsn-vacmap__empty" id="dsn-vacmap-messages-empty" hidden>Nenhuma mensagem disponível para este estado nesta versão dos dados.</p>
    </section>

    <section class="dsn-vacmap__kpis" aria-label="Indicadores do estado">
      <header class="dsn-vacmap__panel-head">
        <h2 class="dsn-vacmap__panel-title dsn-vacmap__kpi-title">Indicadores</h2>
        <p class="dsn-vacmap__panel-sub">KPIs do estado selecionado · cobertura × desinformação</p>
      </header>
      <article class="dsn-vacmap__kpi">
        <p class="dsn-vacmap__kpi-label">Percentual de vacinação</p>
        <p class="dsn-vacmap__kpi-value" id="dsn-vacmap-kpi-coverage">—</p>
        <p class="dsn-vacmap__kpi-note" id="dsn-vacmap-kpi-coverage-note"></p>
      </article>
      <article class="dsn-vacmap__kpi">
        <p class="dsn-vacmap__kpi-label">Proporção de mensagens de desinformação</p>
        <p class="dsn-vacmap__kpi-value" id="dsn-vacmap-kpi-misinfo">—</p>
        <p class="dsn-vacmap__kpi-note" id="dsn-vacmap-kpi-misinfo-note">do total nacional de mensagens extraídas</p>
      </article>
    </section>
  </div>

  <section class="dsn-vacmap__charts-block" aria-label="Análises agregadas nacionais">
    <header class="dsn-vacmap__charts-head">
      <h2 class="dsn-vacmap__charts-title">Análises agregadas — WhatsApp</h2>
      <p class="dsn-vacmap__charts-sub">Proporções nacionais · mai/2025–jul/2026 · independentes do filtro por UF</p>
      <ul class="dsn-vacmap__charts-legend" aria-hidden="true">
        <li><span class="dsn-vacmap__charts-swatch dsn-vacmap__charts-swatch--sim"></span> Com desinformação (%)</li>
        <li><span class="dsn-vacmap__charts-swatch dsn-vacmap__charts-swatch--nao"></span> Sem desinformação (%)</li>
      </ul>
    </header>

    <div class="dsn-vacmap__charts">
      <article class="dsn-vacmap__panel dsn-vacmap__chart-card">
        <header class="dsn-vacmap__panel-head">
          <h3 class="dsn-vacmap__panel-title">Assuntos × desinformação</h3>
          <p class="dsn-vacmap__panel-sub">Uma mensagem pode ter mais de um assunto</p>
        </header>
        <div class="dsn-vacmap__chart-wrap" data-chart-slot="topics">
          <canvas id="dsn-vacmap-chart-topics" aria-label="Gráfico de assuntos por presença de desinformação"></canvas>
        </div>
      </article>
      <article class="dsn-vacmap__panel dsn-vacmap__chart-card">
        <header class="dsn-vacmap__panel-head">
          <h3 class="dsn-vacmap__panel-title">Vacina mencionada</h3>
          <p class="dsn-vacmap__panel-sub">Tipo citado na mensagem</p>
        </header>
        <div class="dsn-vacmap__chart-wrap" data-chart-slot="vaccines">
          <canvas id="dsn-vacmap-chart-vaccines" aria-label="Gráfico de vacinas mencionadas"></canvas>
        </div>
      </article>
      <article class="dsn-vacmap__panel dsn-vacmap__chart-card">
        <header class="dsn-vacmap__panel-head">
          <h3 class="dsn-vacmap__panel-title">Classificação da mensagem</h3>
          <p class="dsn-vacmap__panel-sub">Verdadeiro · falso · tendencioso</p>
        </header>
        <div class="dsn-vacmap__chart-wrap" data-chart-slot="classification">
          <canvas id="dsn-vacmap-chart-classification" aria-label="Gráfico de classificação da mensagem"></canvas>
        </div>
      </article>
      <article class="dsn-vacmap__panel dsn-vacmap__chart-card">
        <header class="dsn-vacmap__panel-head">
          <h3 class="dsn-vacmap__panel-title">Posicionamento à vacinação</h3>
          <p class="dsn-vacmap__panel-sub">Anti · pró · neutro · tendencioso</p>
        </header>
        <div class="dsn-vacmap__chart-wrap" data-chart-slot="stance">
          <canvas id="dsn-vacmap-chart-stance" aria-label="Gráfico de posicionamento à vacinação"></canvas>
        </div>
      </article>
    </div>
  </section>

  <p class="dsn-vacmap__footnote">
    Dados de cobertura: planilha DATASUS (2020–2025; Covid por doses). Mensagens e agregados: documento de resultados WhatsApp (mai/2025–jul/2026); UFs sem bloco: AC, MA, MT, PA, RO, RR.
    Índice de desinformação = contagem de mensagens do estado ÷ total de mensagens extraídas.
    Gráficos de assuntos/vacinas: planilha Grafico_Desinformacao_Vacinal; classificação e posicionamento: Tabela 1 do MD.
  </p>
</div>
