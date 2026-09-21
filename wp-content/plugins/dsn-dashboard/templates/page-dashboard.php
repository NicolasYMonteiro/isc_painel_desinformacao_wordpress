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
     data-page="<?php echo esc_attr($dsn_page); ?>"
     data-initial-slide="1">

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

    <?php
    $dsn_slides = $dsn_slides ?? [];
    $slide_total = max(1, count($dsn_slides));
    ?>
    <div class="swiper dsn-swiper dsn-swiper--institutional" aria-label="Visões do painel">
      <div class="swiper-wrapper">
        <?php foreach ($dsn_slides as $i => $slide) : ?>
          <div class="swiper-slide dsn-slide dsn-slide--institutional"
               data-layout="institutional"
               data-state="loading"
               data-mosaic-pattern="<?php echo esc_attr((string) ($slide['pattern'] ?? 'C')); ?>"
               data-slice-dimension="<?php echo esc_attr((string) (($slide['slice']['dimension'] ?? 'global'))); ?>"
               data-slide-index="<?php echo (int) ($i + 1); ?>">
            <?php include DSN_DASH_PATH . 'templates/partials/panel-slide.php'; ?>
          </div>
        <?php endforeach; ?>
      </div>
      <button type="button" class="swiper-button-prev dsn-carousel-btn" aria-label="Visão anterior"></button>
      <button type="button" class="swiper-button-next dsn-carousel-btn" aria-label="Próxima visão"></button>
      <div class="swiper-pagination dsn-carousel-pagination" aria-label="Posição do carrossel"></div>
      <p class="dsn-carousel-status" aria-live="polite">
        Visão <span class="dsn-carousel-status__pos">1</span> de <?php echo (int) $slide_total; ?>
      </p>
    </div>

    </div>

    <footer class="dsn-footer" role="contentinfo">
      <div class="dsn-footer__inner">
        <div class="dsn-footer__brand">
          <p class="dsn-footer__title">DSN-DASH</p>
          <p class="dsn-footer__tagline">Dashboard de análise descritiva da propagação de desinformação</p>
          <p class="dsn-footer__badge">Dados fictícios — apenas demonstração</p>
        </div>
        <nav class="dsn-footer__nav" aria-label="Links do rodapé">
          <p class="dsn-footer__nav-title">Projeto</p>
          <ul class="dsn-footer__list">
            <li><a class="dsn-footer__link" href="#">Sobre</a></li>
            <li><a class="dsn-footer__link" href="#">Metodologia</a></li>
            <li><a class="dsn-footer__link" href="<?php echo esc_url(home_url('/por-tema/')); ?>">Painéis</a></li>
            <li><a class="dsn-footer__link" href="#">Documentação</a></li>
          </ul>
        </nav>
        <nav class="dsn-footer__nav" aria-label="Contato e créditos">
          <p class="dsn-footer__nav-title">Contato</p>
          <ul class="dsn-footer__list">
            <li><a class="dsn-footer__link" href="#">Fale conosco</a></li>
            <li><a class="dsn-footer__link" href="#">Publicações</a></li>
            <li><a class="dsn-footer__link" href="#">Acesso à informação</a></li>
          </ul>
        </nav>
        <div class="dsn-footer__credits">
          <p class="dsn-footer__nav-title">Créditos</p>
          <p class="dsn-footer__credit-text">Instituto de Saúde Coletiva · layout institucional v2</p>
          <p class="dsn-footer__credit-text">Inspirado no padrão visual PCDaS / governo digital</p>
        </div>
      </div>
      <div class="dsn-footer__bar">
        <p class="dsn-footer__bar-text">© DSN-DASH — uso exclusivo para demonstração local</p>
      </div>
    </footer>

</div>
