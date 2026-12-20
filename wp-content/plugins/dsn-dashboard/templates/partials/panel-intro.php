<?php
/**
 * Nota explicativa do painel — exibida na landing acima do carrossel.
 */
if (!defined('ABSPATH')) {
    exit;
}
?>
<aside class="lp-panel-intro" aria-labelledby="lp-panel-intro-title">
  <p class="lp-panel-intro__kicker">Como usar o painel</p>
  <h2 class="lp-panel-intro__title" id="lp-panel-intro-title">Leitura das visões e origem dos dashboards</h2>
  <p class="lp-panel-intro__lead">
    O painel reúne cinco visões em carrossel: monitoramento no YouTube, classificação e menções no Instagram, circulação de mensagens e vacinas no WhatsApp, circulação de mensagens e vacinas no Telegram, e cobertura vacinal cruzada com desinformação por estado. A coleta e a curadoria dos dados estão descritas na seção <a class="lp-panel-intro__link" href="#metodologia">Metodologia</a>.
  </p>

  <ul class="lp-panel-intro__list">
    <li>
      <strong>Origem dos dashboards.</strong>
      As quatro primeiras visões são embeds públicos do Kibana (Elastic) do projeto: YouTube, Instagram e WhatsApp no host ISC; Telegram em host dedicado (<span lang="en">telegram.metodosdigitais.org</span>), com as mesmas credenciais institucionais. A quinta visão — mapas de cobertura × desinformação — é renderizada neste site (Leaflet): cobertura vacinal a partir de dados DATASUS; mensagens de WhatsApp por UF (19 estados com texto no recorte atual; algumas UFs ainda sem bloco).
    </li>
    <li>
      <strong>Navegação do carrossel.</strong>
      Use as setas Visão anterior / Próxima visão, os pontos de paginação ou o teclado. O indicador “Visão N de M” mostra a posição atual.
    </li>
    <li>
      <strong>Interação nos gráficos.</strong>
      Nos embeds Kibana, filtros e intervalo de tempo ficam dentro do próprio Elastic. Nos mapas, escolha Vacina e Período, clique em um estado para filtrar indicadores e mensagens, e use Limpar filtros para voltar à visão nacional.
    </li>
    <li>
      <strong>Limites de interpretação.</strong>
      A triagem por palavras-chave e menções não constitui verificação de fatos. Os dados são observacionais e os períodos variam por plataforma — consulte a Metodologia para o recorte temporal de cada fonte.
    </li>
  </ul>

  <p class="lp-panel-intro__note">
    Nota · Dashboards Kibana podem exibir controles e legendas próprios do Elastic. No slide de mapas, estados sem mensagens importadas aparecem sem lista correspondente nesta versão dos dados.
  </p>
</aside>
