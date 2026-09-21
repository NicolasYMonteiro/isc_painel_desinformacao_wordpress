<?php
/**
 * Template — página do painel com chrome institucional + shell do painel.
 *
 * Camadas:
 * 1) .dsn-site-*  — header GERAL do projeto (inspirado em PCDaS; full-bleed)
 * 2) .dsn-container — conteúdo 80%/100%
 * 3) .dsn-panel-header — header DO PAINEL (eixos Por Tema / Por Plataforma)
 *
 * Variáveis: $dsn_page, $dsn_title, $dsn_subtitle
 */
if (!defined('ABSPATH')) {
    exit;
}

$dsn_page = $dsn_page ?? 'tema';
$dsn_title = $dsn_title ?? 'Painel de desinformação';
$dsn_subtitle = $dsn_subtitle ?? 'Visão geral das menções por tema e plataforma.';
$home = home_url('/');
?>
<div class="dsn-dashboard dsn-dashboard--institutional"
     data-dsn-theme="light"
     data-dsn-layout="institutional"
     data-page="<?php echo esc_attr($dsn_page); ?>">

  <!-- ===== HEADER INSTITUCIONAL DO PROJETO (site) ===== -->
  <header class="dsn-site" role="banner">

    <div class="dsn-site-gov">
      <div class="dsn-site-gov__inner">
        <div class="dsn-site-gov__left">
          <span class="dsn-site-gov__brand" aria-label="Brasil">Brasil</span>
          <a class="dsn-site-gov__link" href="#">Acesso à informação</a>
        </div>
        <nav class="dsn-site-gov__right" aria-label="Serviços públicos">
          <a class="dsn-site-gov__link" href="#">Participe</a>
          <a class="dsn-site-gov__link" href="#">Serviços</a>
          <a class="dsn-site-gov__link" href="#">Legislação</a>
          <a class="dsn-site-gov__link" href="#">Canais</a>
        </nav>
      </div>
    </div>

    <div class="dsn-site-org">
      <div class="dsn-site-org__inner">
        <div class="dsn-site-org__left">
          <span class="dsn-site-org__logo">ISC</span>
          <a class="dsn-site-org__action" href="#">Fale conosco</a>
        </div>
        <p class="dsn-site-org__name">Instituto de Saúde Coletiva · Painel de Desinformação</p>
      </div>
    </div>

    <div class="dsn-site-strip" aria-hidden="true">
      <span class="dsn-site-strip__mark">DSN</span>
    </div>

    <div class="dsn-site-brand">
      <div class="dsn-site-brand__inner">
        <div class="dsn-site-brand__identity">
          <span class="dsn-site-brand__mark" aria-hidden="true">
            <svg viewBox="0 0 56 56" width="56" height="56" focusable="false">
              <circle cx="28" cy="28" r="26" class="dsn-site-brand__mark-ring"/>
              <circle cx="18" cy="22" r="5" class="dsn-site-brand__mark-node"/>
              <circle cx="38" cy="18" r="5" class="dsn-site-brand__mark-node"/>
              <circle cx="36" cy="36" r="5" class="dsn-site-brand__mark-node"/>
              <path class="dsn-site-brand__mark-link" d="M22 24l12-4M22 25l11 9M38 23l-1 8"/>
            </svg>
          </span>
          <div class="dsn-site-brand__text">
            <p class="dsn-site-brand__title">DSN-DASH</p>
            <p class="dsn-site-brand__subtitle">Dashboard de análise descritiva da propagação de desinformação</p>
          </div>
        </div>
        <p class="dsn-site-brand__badge" role="status">Dados fictícios — demonstração</p>
      </div>
    </div>

    <nav class="dsn-site-nav" aria-label="Navegação do projeto">
      <div class="dsn-site-nav__inner">
        <ul class="dsn-site-nav__list">
          <li><a class="dsn-site-nav__link" href="<?php echo esc_url($home); ?>">Início</a></li>
          <li><a class="dsn-site-nav__link" href="#">Sobre</a></li>
          <li><a class="dsn-site-nav__link" href="#">Metodologia</a></li>
          <li><a class="dsn-site-nav__link is-active" href="<?php echo esc_url(home_url('/por-tema/')); ?>" aria-current="page">Painéis</a></li>
          <li><a class="dsn-site-nav__link" href="#">Documentação</a></li>
          <li><a class="dsn-site-nav__link" href="#">Publicações</a></li>
          <li><a class="dsn-site-nav__link" href="#">Contato</a></li>
        </ul>
        <div class="dsn-site-nav__actions">
          <a class="dsn-site-nav__btn dsn-site-nav__btn--ghost" href="#">Entrar</a>
          <a class="dsn-site-nav__btn dsn-site-nav__btn--solid" href="#">Saiba mais</a>
        </div>
      </div>
    </nav>

  </header>

  <!-- ===== PAINEL (container 80/100) ===== -->
  <div class="dsn-container">

    <div class="dsn-panel-header" role="navigation" aria-label="Eixos do painel">
      <div class="dsn-panel-header__inner">
        <div class="dsn-panel-header__brand">
          <span class="dsn-panel-header__eyebrow">Painel</span>
          <span class="dsn-panel-header__name">DSN-DASH</span>
        </div>
        <nav class="dsn-panel-header__nav">
          <a class="dsn-panel-header__link<?php echo $dsn_page === 'tema' ? ' is-active' : ''; ?>"
             href="<?php echo esc_url(home_url('/por-tema/')); ?>"<?php echo $dsn_page === 'tema' ? ' aria-current="page"' : ''; ?>>Por Tema</a>
          <a class="dsn-panel-header__link<?php echo $dsn_page === 'plataforma' ? ' is-active' : ''; ?>"
             href="<?php echo esc_url(home_url('/por-plataforma/')); ?>"<?php echo $dsn_page === 'plataforma' ? ' aria-current="page"' : ''; ?>>Por Plataforma</a>
        </nav>
      </div>
    </div>

    <section class="dsn-title">
      <p class="dsn-title__kicker">Análise visual · dados fictícios</p>
      <h1 class="dsn-title__heading"><?php echo esc_html($dsn_title); ?></h1>
      <p class="dsn-title__sub"><?php echo esc_html($dsn_subtitle); ?></p>
      <div class="dsn-title__meta">
        <span class="dsn-title__meta-item"><strong>Organização</strong> DSN-DASH</span>
        <span class="dsn-title__meta-item"><strong>Período</strong> 2021–2024</span>
        <span class="dsn-title__meta-item"><strong>Eixo</strong> <?php echo $dsn_page === 'plataforma' ? 'Por plataforma' : 'Por tema'; ?></span>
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
          <select class="dsn-filters__select" name="tema" disabled aria-disabled="true">
            <option>Todos os temas</option>
            <option>Eleição</option>
            <option>Vacinas</option>
            <option>Saúde</option>
          </select>
        </label>
        <label class="dsn-filters__label">
          <span class="dsn-filters__label-text">Plataforma</span>
          <select class="dsn-filters__select" name="plataforma" disabled aria-disabled="true">
            <option>Todas as plataformas</option>
            <option>WhatsApp</option>
            <option>YouTube</option>
            <option>Facebook</option>
          </select>
        </label>
        <label class="dsn-filters__label">
          <span class="dsn-filters__label-text">Ano</span>
          <select class="dsn-filters__select" name="ano" disabled aria-disabled="true">
            <option>2021–2024</option>
            <option>2024</option>
            <option>2023</option>
            <option>2022</option>
            <option>2021</option>
          </select>
        </label>
        <label class="dsn-filters__label">
          <span class="dsn-filters__label-text">Estado</span>
          <select class="dsn-filters__select" name="estado" disabled aria-disabled="true">
            <option>Todos os estados</option>
            <option>SP</option>
            <option>RJ</option>
            <option>MG</option>
            <option>BA</option>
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
      $dsn_kpis = $dsn_kpis ?? [];
      if ($dsn_kpis !== []) {
          echo DSN_KPI::render_grid($dsn_kpis);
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
        <?php
        $dsn_charts = $dsn_charts ?? [];
        foreach ($dsn_charts as $chart) :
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

    <footer class="dsn-footer" role="contentinfo">
      <p class="dsn-footer__text">DSN-DASH — dados fictícios para demonstração · layout institucional v2</p>
    </footer>

  </div>
</div>
