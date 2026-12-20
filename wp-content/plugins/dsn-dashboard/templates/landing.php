<?php
/**
 * Landing Desktop - 4 (Figma 79:26). O slot #painel incorpora o dashboard já produzido.
 *
 * @var string $lp_img
 */
if (!defined('ABSPATH')) {
    exit;
}

$lp_img = DSN_DASH_URL . 'assets/img/landing/';
$lp_asset = static function (string $file) use ($lp_img): string {
    return $lp_img . $file . '?ver=' . rawurlencode((string) DSN_DASH_VERSION);
};
$chevron = '<svg class="lp-acc__chevron" viewBox="0 0 23 7" width="23" height="7" aria-hidden="true" focusable="false"><path d="M1 1.2 L11.5 6 L22 1.2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
$chevron_more = '<img class="lp-more__icon" src="' . esc_url($lp_asset('chevron-right.svg')) . '" alt="" width="43" height="39" aria-hidden="true">';
?>
<div class="lp">
  <div class="lp-bg" aria-hidden="true"></div>

  <header class="lp-header">
    <div class="lp-header__inner">
      <a class="lp-logo-link" href="#apresentacao">
        <img class="lp-logo" src="<?php echo esc_url($lp_asset('logo-wide.png')); ?>" alt="Ecossistemas Multiplataforma e Ataques à Integridade da Informação" width="330" height="84" decoding="async">
      </a>
      <nav class="lp-nav" aria-label="Seções da página">
        <a class="lp-nav__link" href="#apresentacao">APRESENTAÇÃO</a>
        <a class="lp-nav__link" href="#metodologia">METODOLOGIA</a>
        <a class="lp-nav__link" href="#painel">PAINEL</a>
        <a class="lp-nav__link" href="#disseminacao">DISSEMINAÇÃO</a>
        <a class="lp-nav__link" href="#publicacoes">PUBLICAÇÕES CIENTÍFICAS</a>
      </nav>
      <div class="lp-pill" role="group" aria-label="Instituições parceiras">
        <a class="lp-pill__link" href="https://ufba.br" target="_blank" rel="noopener noreferrer">
          <img src="<?php echo esc_url($lp_asset('org-ufba.png')); ?>" alt="UFBA" width="26" height="26">
        </a>
        <a class="lp-pill__link" href="https://isc.ufba.br" target="_blank" rel="noopener noreferrer">
          <img src="<?php echo esc_url($lp_asset('org-isc.png')); ?>" alt="ISC-UFBA" width="27" height="26">
        </a>
        <a class="lp-pill__link" href="https://pecsufba.org" target="_blank" rel="noopener noreferrer">
          <img src="<?php echo esc_url($lp_asset('org-pecs.png')); ?>" alt="PECS" width="27" height="26">
        </a>
        <a class="lp-pill__link" href="https://labhdufba.github.io/pt/" target="_blank" rel="noopener noreferrer">
          <img src="<?php echo esc_url($lp_asset('org-labhd.png')); ?>" alt="LABHD UFBA" width="26" height="26">
        </a>
      </div>
    </div>
  </header>

  <main>
    <section class="lp-hero" id="apresentacao">
      <div class="lp-hero__inner">
        <h1>Ecossistemas multiplataforma e ataques à integridade da informação em saúde: <span>Impactos, padrões de disseminação e estratégias de mitigação</span></h1>
        <div class="lp-hero__copy">
          <p>O projeto <strong>Ecossistemas multiplataforma e ataques à integridade da informação em saúde: Impactos, padrões de disseminação e estratégias de mitigação</strong> investiga como conteúdos falsos sobre vacinação, especialmente infantil, circulam nas redes e impactam a saúde pública. A pesquisa é desenvolvida pelo PECS/ISC/UFBA, com parceria do LABHDUFBA e financiamento do CNPq.</p>
          <p>Como principal entrega do projeto, o <strong>Painel de Monitoramento</strong> reúne dados coletados no YouTube, Telegram, Instagram e WhatsApp.</p>
          <a class="lp-btn lp-btn--hero" href="#mais-sobre">SAIBA MAIS SOBRE O PROJETO</a>
        </div>
        <img class="lp-hero__art" src="<?php echo esc_url($lp_asset('hero-syringe.png')); ?>" alt="" width="529" height="353" decoding="async">
      </div>
    </section>

    <section class="lp-method" id="metodologia">
      <div class="lp-method__band">
        <div class="lp-method__inner">
          <h2>Como foi<br>feita a coleta<br>dos dados?</h2>
          <div class="lp-method__text">
            <p>A coleta de dados é realizada por meio de uma <strong>metodologia computacional, contínua e não interventiva,</strong> desenvolvida pelo LABHDUFBA.</p>
            <p>O processo combina automação em tempo real, mapeamento de redes e validação qualitativa, respeitando diretrizes éticas e de anonimização.</p>
          </div>
        </div>
      </div>

      <div class="lp-acc">
        <div class="lp-acc__item">
          <button type="button" class="lp-acc__btn" id="lp-acc-btn-1" aria-expanded="false" aria-controls="lp-acc-panel-1">
            <span>1. Mapeamento e Seleção de Fontes</span>
            <?php echo $chevron; ?>
          </button>
          <div class="lp-acc__panel" id="lp-acc-panel-1" role="region" aria-labelledby="lp-acc-btn-1" hidden>
            <ul>
              <li><strong>Técnica "Bola de neve digital":</strong> Identificação de redes, canais e grupos a partir do monitoramento de links compartilhados entre diferentes plataformas.</li>
              <li><strong>Listas de Termos e Atores-Chave:</strong> Utilização de palavras-chave temáticas (como vacina, COVID-19 e teorias conspiratórias) e monitoramento direto de produtores frequentes de conteúdo desinformativo.</li>
              <li><strong>Filtros de Relevância:</strong> Seleção baseada em engajamento, popularidade, frequência de postagens e tamanho da audiência (ex.: perfis abertos no Instagram com mais de 20 mil seguidores e alcance relevante).</li>
            </ul>
          </div>
        </div>

        <div class="lp-acc__item">
          <button type="button" class="lp-acc__btn" id="lp-acc-btn-2" aria-expanded="false" aria-controls="lp-acc-panel-2">
            <span>2. Extração e Armazenamento</span>
            <?php echo $chevron; ?>
          </button>
          <div class="lp-acc__panel" id="lp-acc-panel-2" role="region" aria-labelledby="lp-acc-btn-2" hidden>
            <ul>
              <li><strong>Coleta Automatizada em Tempo Real:</strong> Captura contínua que preserva o material original (áudios, textos, imagens, vídeos) e seus metadados (datas, métricas de engajamento, legendas e geolocalização), impedindo a perda de dados caso o conteúdo seja apagado posteriormente.</li>
              <li><strong>Postura Não Interventiva (<em>Lurking</em>):</strong> A coleta ocorre de forma puramente observacional, sem qualquer interação, envio de mensagens ou interferência da equipe de pesquisa nos grupos e canais.</li>
            </ul>
          </div>
        </div>

        <div class="lp-acc__item">
          <button type="button" class="lp-acc__btn" id="lp-acc-btn-3" aria-expanded="false" aria-controls="lp-acc-panel-3">
            <span>3. Filtragem e Curadoria para o Painel</span>
            <?php echo $chevron; ?>
          </button>
          <div class="lp-acc__panel" id="lp-acc-panel-3" role="region" aria-labelledby="lp-acc-btn-3" hidden>
            <ul>
              <li><strong>Verificação de Pertinência:</strong> Avaliação contínua para descartar grupos inativos ("mortos") ou conteúdos fora do escopo da pesquisa.</li>
              <li><strong>Anonimização Ética:</strong> Restrição a espaços de acesso público e substituição de identidades reais por identificadores únicos (IDs) para garantir o anonimato dos usuários.</li>
              <li><strong>Classificação Qualitativa:</strong> Triagem dos materiais coletados para selecionar e expor no painel os conteúdos que representam de forma mais precisa os padrões de desinformação sobre vacinas.</li>
            </ul>
          </div>
        </div>

        <div class="lp-acc__item">
          <button type="button" class="lp-acc__btn" id="lp-acc-btn-4" aria-expanded="false" aria-controls="lp-acc-panel-4">
            <span>4. Recorte Temporal e Plataformas Monitoradas</span>
            <?php echo $chevron; ?>
          </button>
          <div class="lp-acc__panel" id="lp-acc-panel-4" role="region" aria-labelledby="lp-acc-btn-4" hidden>
            <ul>
              <li>
                <strong>Telegram</strong>
                <ul>
                  <li><strong>Início da coleta:</strong> Desde 2022 (em tempo real).</li>
                  <li><strong>Objeto:</strong> Canais e grupos públicos (mensagens, mídias e metadados).</li>
                </ul>
              </li>
              <li>
                <strong>YouTube</strong>
                <ul>
                  <li><strong>Início da infraestrutura de coleta contínua:</strong> Desde janeiro de 2026</li>
                  <li><strong>Recorte:</strong> Vídeos publicados entre 1º de janeiro de 2020 e 31 de julho de 2026</li>
                  <li><strong>Objeto:</strong> Títulos, descrições, métricas de engajamento (visualizações, curtidas) e dados do canal.</li>
                </ul>
              </li>
              <li>
                <strong>WhatsApp</strong>
                <ul>
                  <li><strong>Início da coleta:</strong> Desde maio de 2025 <em>(em tempo real)</em>.</li>
                  <li><strong>Objeto:</strong> Grupos abertos e comunidades identificados via links públicos.</li>
                </ul>
              </li>
              <li>
                <strong>Instagram</strong>
                <ul>
                  <li><strong>Início da coleta:</strong> Desde novembro de 2025 <em>(diária e contínua)</em>.</li>
                  <li><strong>Objeto:</strong> Perfis abertos, legendas, áudios, métricas de engajamento e dados dos autores.</li>
                </ul>
              </li>
            </ul>
          </div>
        </div>

        <div class="lp-acc__item">
          <button type="button" class="lp-acc__btn" aria-expanded="false">
            <span>5. Critérios para a seleção dos dados incluídos no Painel</span>
            <?php echo $chevron; ?>
          </button>
        </div>

        <div class="lp-acc__item">
          <button type="button" class="lp-acc__btn" aria-expanded="false">
            <span>6. Metodologias Qualitativas</span>
            <?php echo $chevron; ?>
          </button>
        </div>
      </div>
    </section>

    <section class="lp-panel" id="painel" aria-label="Painel">
      <div class="lp-wrap">
        <?php include DSN_DASH_PATH . 'templates/partials/panel-intro.php'; ?>
      </div>
      <?php echo DSN_Shortcode::render(['page' => 'plataforma', 'chrome' => 'embed']); ?>
    </section>

    <section class="lp-block" id="disseminacao">
      <div class="lp-wrap">
        <h2 class="lp-h2">NOTÍCIAS</h2>
        <div class="lp-cards">
          <article class="lp-news">
            <a href="https://pecsufba.org/pecs-na-midia-jornal-a-tarde-destaca-pesquisa-sobre-desinformacao-e-vacinas/" target="_blank" rel="noopener noreferrer">
              <img src="<?php echo esc_url($lp_asset('news-1.png')); ?>" alt="" width="700" height="370" decoding="async">
              <h3>PECS na mídia: Jornal A TARDE destaca pesquisa sobre desinformação e vacinas</h3>
            </a>
          </article>
          <article class="lp-news">
            <a href="https://pecsufba.org/1o-seminario-desinformacao-sobre-vacinas-expoe-desafios-para-recuperar-confianca-nas-campanhas-de-imunizacao/" target="_blank" rel="noopener noreferrer">
              <img src="<?php echo esc_url($lp_asset('news-2.png')); ?>" alt="" width="700" height="370" decoding="async">
              <h3>1º Seminário Desinformação sobre Vacinas expõe desafios para recuperar confiança nas campanhas de imunização</h3>
            </a>
          </article>
          <article class="lp-news">
            <a href="https://pecsufba.org/conteudo-sobre-vacinas-que-antes-era-encontrado-na-deepweb-hoje-e-acessivel-nas-plataformas-diz-pesquisadora/" target="_blank" rel="noopener noreferrer">
              <img src="<?php echo esc_url($lp_asset('news-3.png')); ?>" alt="" width="700" height="370" decoding="async">
              <h3>Conteúdo sobre vacinas que antes era encontrado na ‘deepweb’, hoje é acessível nas plataformas, diz pesquisadora</h3>
            </a>
          </article>
          <span class="lp-more" aria-hidden="true"><?php echo $chevron_more; ?></span>
        </div>

        <h2 class="lp-h2 lp-h2--next">PROJETO DE COMUNICAÇÃO</h2>
        <div class="lp-cards lp-cards--posters">
          <a class="lp-poster-link" href="https://www.instagram.com/p/DagQ9dVmPHn/" target="_blank" rel="noopener noreferrer">
            <img class="lp-poster" src="<?php echo esc_url($lp_asset('comm-1.png')); ?>" alt="Peça 1 do projeto de comunicação" width="714" height="966" decoding="async">
          </a>
          <a class="lp-poster-link" href="https://www.instagram.com/p/DayUc0ymGY7/" target="_blank" rel="noopener noreferrer">
            <img class="lp-poster" src="<?php echo esc_url($lp_asset('comm-2.png')); ?>" alt="Peça 2 do projeto de comunicação" width="714" height="966" decoding="async">
          </a>
          <a class="lp-poster-link" href="https://www.instagram.com/p/DcmEws4mKAF/" target="_blank" rel="noopener noreferrer">
            <img class="lp-poster" src="<?php echo esc_url($lp_asset('comm-3.png')); ?>" alt="Peça 3 do projeto de comunicação" width="712" height="966" decoding="async">
          </a>
          <span class="lp-more" aria-hidden="true"><?php echo $chevron_more; ?></span>
        </div>
      </div>
    </section>

    <section class="lp-block" id="publicacoes">
      <div class="lp-wrap">
        <h2 class="lp-h2">PUBLICAÇÕES</h2>
        <ul class="lp-pubs">
          <li class="lp-pub">
            <div>
              <p class="lp-pub__title">Título completo e oficial do artigo/PB aqui</p>
              <span class="lp-pub__badge">Artigo Científico</span>
            </div>
            <button type="button" class="lp-btn" disabled>ACESSE AQUI</button>
          </li>
          <li class="lp-pub">
            <div>
              <p class="lp-pub__title">Título completo e oficial do artigo/PB aqui</p>
              <span class="lp-pub__badge">Policy Briefs</span>
            </div>
            <button type="button" class="lp-btn" disabled>ACESSE AQUI</button>
          </li>
          <li class="lp-pub">
            <div>
              <p class="lp-pub__title">Título completo e oficial do artigo/PB aqui</p>
              <span class="lp-pub__badge">Policy Briefs</span>
            </div>
            <button type="button" class="lp-btn" disabled>ACESSE AQUI</button>
          </li>
        </ul>
        <p class="lp-pages" aria-label="Páginas das publicações">
          <span class="is-current" aria-current="page">01</span>
          <span class="lp-pages__bar" aria-hidden="true">|</span>
          <span>02</span>
          <span class="lp-pages__bar" aria-hidden="true">|</span>
          <span>03</span>
          <span class="lp-pages__bar" aria-hidden="true">|</span>
          <span>04</span>
        </p>
      </div>
    </section>

    <section class="lp-about" id="mais-sobre">
      <div class="lp-about__inner">
        <h2>MAIS SOBRE O PROJETO</h2>
        <div class="lp-about__text">
          <p>O projeto Ecossistemas multiplataforma e ataques à integridade da informação em saúde: Impactos, padrões de disseminação e estratégias de mitigação investiga como informações falsas, distorcidas ou imprecisas sobre saúde circulam, ganham legitimidade e impactam negativamente políticas públicas, especialmente campanhas de vacinação infantil, no contexto dos ecossistemas digitais multiplataforma.</p>
          <p>A pesquisa adota uma abordagem interdisciplinar e metodologicamente mista, combinando análise de redes complexas, mineração de textos, técnicas de Machine Learning e modelagem de agentes, além de análise linguística multimodal (texto, imagem, vídeo e áudio). Busca-se identificar padrões de disseminação da desinformação, construir ferramentas de monitoramento, como dashboards interativos, e desenvolver estratégias inovadoras de comunicação em saúde.</p>
          <p>A proposta inclui ainda ações voltadas à educação científica, produção de materiais educativos digitais e fortalecimento da atuação de profissionais de saúde, jornalistas, gestores e movimentos sociais no enfrentamento da infodemia. A iniciativa contribui com o SUS ao apoiar decisões baseadas em evidências, fortalecer o vínculo com a população e subsidiar ações de vigilância epidemiológica e comunicação pública em saúde.</p>
          <p>Como um dos principais produtos dessa investigação, o Painel de Monitoramento da Desinformação sobre Vacinas reúne e disponibiliza dados coletados no YouTube, Telegram, Instagram e WhatsApp. A ferramenta foi projetada para divulgar os achados da pesquisa, apoiar gestores e profissionais de saúde e capacitar a população no reconhecimento de conteúdos enganosos, transformando evidências científicas em uma estratégia ativa de enfrentamento à infodemia.</p>
        </div>

        <h2 id="equipe">EQUIPE</h2>
        <p class="lp-about__team">
          <strong>Coordenação:</strong> Maria da Glória Teixeira
          <strong>Participantes:</strong> Leonardo Fernandes Nascimento; Marcele Carneiro Paim; Bruno Leonardo Calmon de Siqueira Olivatto; Alan Delazeri Mocellim; Alexandre Barbosa Fraga; Leticia Maria Costa da Nobrega Cesarino; Bruno José Rodrigues Durães; Geoffrey Rockwell; Dmitri Cerboncini Fernandes; Eric Brasil Nepomuceno; Joyce Louback Lourenco; Mariana Giorgetti Valente; Rosana Silva Moore Wedderburn; Louise Lima Karczeski; Jonatã França Bittencourt; Jorge Henrique Silvestre Barbosa; Alisson Magalhães Soares; Ricardo Sodré Andrade; Tarssio Brito Barreto; Arthur da Silva Lopes; Lucas Iago Moura da Silva; Jéfte Batista de Oliveira; Juciane Pereira de Jesus; e Silvia Rocha Walz.
        </p>
      </div>
    </section>

    <section class="lp-contact" id="contato">
      <div class="lp-contact__inner">
        <h2>ENTRE EM CONTATO</h2>
        <p>Quer reportar problemas, precisa de ajuda ou tem sugestões?</p>
        <a class="lp-btn lp-btn--contact" href="mailto:pecs@ufba.br">FALE CONOSCO</a>
      </div>
    </section>

    <footer class="lp-footer">
      <div class="lp-footer__top">
        <img class="lp-footer__brand" src="<?php echo esc_url($lp_asset('footer-brand.png')); ?>" alt="Ecossistemas Multiplataforma e Ataques à Integridade da Informação" width="523" height="133" decoding="async">
        <div class="lp-footer__social">
          <h2>REDES SOCIAIS</h2>
          <p>
            <a href="https://www.instagram.com/pecsoficial/" target="_blank" rel="noopener noreferrer">
              <img class="lp-ig" src="<?php echo esc_url($lp_asset('instagram.svg')); ?>" alt="" width="24" height="24">
              <span>pecsoficial</span>
            </a>
          </p>
          <p>
            <a href="https://www.instagram.com/labhdufba/" target="_blank" rel="noopener noreferrer">
              <img class="lp-ig" src="<?php echo esc_url($lp_asset('instagram.svg')); ?>" alt="" width="24" height="24">
              <span>labhdufba</span>
            </a>
          </p>
        </div>
      </div>
      <img class="lp-footer__sign" src="<?php echo esc_url($lp_asset('footer-signatures.png')); ?>" alt="UFBA, ISC-UFBA, PECS, LABHD UFBA, CNPq, SUS, Ministério da Saúde, Ministério da Ciência, Tecnologia e Inovação e Governo do Brasil" width="1281" height="86" decoding="async">
    </footer>
  </main>
</div>
