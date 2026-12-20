<?php
if (!defined('ABSPATH')) {
    exit;
}

final class DSN_Shortcode
{
    /**
     * Janela padrão legado (tema/mosaico) — min→max união aproximada dos índices.
     * Plataformas usam KIBANA_G_BY_PLATFORM.
     */
    private const KIBANA_G = "(filters:!(),refreshInterval:(pause:!t,value:0),time:(from:'2005-04-24T00:00:00.000Z',to:'2026-10-31T23:59:59.999Z'))";

    /** Fallback global (time picker visível) quando a plataforma não é conhecida. */
    private const KIBANA_G_PUBLIC = "(refreshInterval:(pause:!t,value:60000),time:(from:'2005-04-24T00:00:00.000Z',to:'2026-10-31T23:59:59.999Z'))";

    /**
     * `_g` por plataforma — min/max dos dados (gerado em 2026-11-12 via scripts/nm_vis_identity.py).
     * YouTube: upload_date · Instagram: taken_at_iso · WhatsApp: timestamp
     */
    private const KIBANA_G_BY_PLATFORM = [
        'youtube' => "(refreshInterval:(pause:!t,value:60000),time:(from:'2005-04-24T00:00:00.000Z',to:'2026-05-03T23:59:59.999Z'))",
        'instagram' => "(refreshInterval:(pause:!t,value:60000),time:(from:'2011-08-30T00:00:00.000Z',to:'2026-09-11T23:59:59.999Z'))",
        'whatsapp' => "(refreshInterval:(pause:!t,value:60000),time:(from:'2025-05-23T00:00:00.000Z',to:'2026-10-31T23:59:59.999Z'))",
        // Telegram: índice chat_index no host dedicado (sem space /s/public).
        'telegram' => "(refreshInterval:(pause:!t,value:0),time:(from:'2020-01-01T00:00:00.000Z',to:now))",
    ];

    public static function register(): void
    {
        add_shortcode('dsn_dashboard', [self::class, 'render']);
    }

    public static function render($atts = []): string
    {
        $atts = shortcode_atts(
            [
                'page' => 'tema',
                'slide' => '1',
                'height' => '70vh',
                'layout' => 'institutional', // V03+: PCDaS; layout="legacy" = mosaico dark
                'chrome' => 'full', // full = páginas /por-tema e /por-plataforma; embed = slot da landing
            ],
            $atts,
            'dsn_dashboard'
        );

        $page = in_array($atts['page'], ['tema', 'plataforma'], true) ? $atts['page'] : 'tema';
        $chrome = ($atts['chrome'] ?? 'full') === 'embed' ? 'embed' : 'full';

        if (($atts['layout'] ?? 'institutional') !== 'legacy') {
            return self::render_institutional($page, $chrome);
        }

        return self::render_legacy($atts, $page);
    }

    /** Layout vertical institucional (TASK-V03 esqueleto). */
    private static function render_institutional(string $page, string $chrome = 'full'): string
    {
        $dsn_page = $page === 'plataforma' ? 'plataforma' : 'tema';
        $dsn_slides = self::institutional_slides($dsn_page);
        $first = $dsn_slides[0] ?? [];
        $dsn_title = (string) ($first['title'] ?? 'Painel de desinformação');
        $dsn_subtitle = (string) ($first['subtitle'] ?? '');
        $dsn_embed = $chrome === 'embed';

        ob_start();
        include DSN_DASH_PATH . 'templates/page-dashboard.php';
        return (string) ob_get_clean();
    }

    /**
     * Slides institucionais (V13 mosaico): ≥3 KPI + Kibana multi-painel (barra + linha) na mesma fatia.
     *
     * @return array<int, array<string, mixed>>
     */
    private static function institutional_slides(string $page): array
    {
        // Eixo plataforma / slot da landing: carrossel com as cópias [NM]
        // publicadas no space /s/public (anônimo). Opt-in local: DSN_USE_NM_LOCAL_EMBEDS.
        if ($page === 'plataforma') {
            return self::nm_platform_slides();
        }
        return [self::public_landing_slide()];
    }

    /**
     * Dev local: embute o space nm---space-de-testes via proxy :5602.
     * Produção (default): usa as cópias [NM] já no space /s/public.
     */
    private static function prefer_nm_local_embeds(): bool
    {
        if (defined('DSN_USE_NM_LOCAL_EMBEDS') && DSN_USE_NM_LOCAL_EMBEDS) {
            return true;
        }
        $env = getenv('DSN_USE_NM_LOCAL_EMBEDS');
        return is_string($env) && in_array(strtolower($env), ['1', 'true', 'yes'], true);
    }

    /**
     * Base HTTPS do Kibana público (space /s/public). Sem proxy local :5602.
     */
    private static function public_kibana_base(): string
    {
        if (defined('DSN_KIBANA_PUBLIC_URL') && is_string(DSN_KIBANA_PUBLIC_URL) && DSN_KIBANA_PUBLIC_URL !== '') {
            return rtrim(DSN_KIBANA_PUBLIC_URL, '/');
        }
        $env = getenv('DSN_KIBANA_PUBLIC_URL');
        if (is_string($env) && $env !== '') {
            return rtrim($env, '/');
        }
        return 'https://isc.metodosdigitais.org';
    }

    /**
     * Slide 1 do carrossel Por Tema — dashboard público da landing (short URL xb6pL).
     * Acesso anônimo no Kibana remoto / space public (sem proxy local).
     *
     * @return array<string, mixed>
     */
    private static function public_landing_slide(): array
    {
        $dashboard_id = '24331f4b-fd96-4f9f-a870-83e800d82826';
        $embed = [
            'src' => self::public_space_embed($dashboard_id),
            'title' => 'Painel ISC — Landing',
            'dashboard' => $dashboard_id,
            'natural_h' => 920,
            'scroll' => true,
        ];

        return [
            'title' => 'Painel ISC — Landing',
            'subtitle' => 'Dashboard público do Elastic (space public) usado na landing do projeto.',
            'kicker' => 'Kibana public · landing',
            'pattern' => 'C',
            'slice' => ['dimension' => 'global', 'value' => 'landing_isc'],
            'charts' => [],
            'embeds' => [$embed],
            'embed' => $embed,
        ];
    }

    /**
     * Quatro visões do space Kibana /s/public (anônimo no host público).
     * Três dashboards inteiros + uma grade com painéis expandidos.
     *
     * @return array<int, array<string, mixed>>
     */
    private static function public_kibana_slides(): array
    {
        $charts = [];

        $full = [
            [
                'title' => 'YouTube ISC',
                'subtitle' => 'Painel completo do Elastic no space public (YouTube).',
                'id' => 'e1b79c57-0a0e-4b0c-891e-c1a9778cabcb',
            ],
            [
                'title' => 'Instagram ISC',
                'subtitle' => 'Painel completo do Elastic no space public (Instagram).',
                'id' => '759a82de-bab5-4fae-b0d8-e350112b1787',
            ],
            [
                'title' => 'WhatsApp ISC',
                'subtitle' => 'Painel completo do Elastic no space public (WhatsApp).',
                'id' => '3c74f05d-9932-4e8c-80e6-d417c6125c34',
            ],
        ];

        $slides = [];
        foreach ($full as $item) {
            $embed = [
                'src' => self::public_space_embed($item['id']),
                'title' => $item['title'],
                'dashboard' => $item['id'],
                'natural_h' => 920,
                'scroll' => true,
            ];
            $slides[] = [
                'title' => $item['title'],
                'subtitle' => $item['subtitle'],
                'kicker' => 'Kibana public · dashboard completo',
                'pattern' => 'C',
                'slice' => ['dimension' => 'platform', 'value' => $item['title']],
                'charts' => $charts,
                'embeds' => [$embed],
                'embed' => $embed,
            ];
        }

        $expanded = [
            [
                'dashboard' => 'e1b79c57-0a0e-4b0c-891e-c1a9778cabcb',
                'panel' => '6d03e145-ba03-4201-a906-edce5dc9856c',
                'title' => 'YouTube — Total de vídeos',
                'cell_class' => '',
            ],
            [
                'dashboard' => 'e1b79c57-0a0e-4b0c-891e-c1a9778cabcb',
                'panel' => '7b8c8717-3430-476c-b0a8-95000e273e28',
                'title' => 'YouTube — Série / barras (painel expandido)',
            ],
            [
                'dashboard' => '759a82de-bab5-4fae-b0d8-e350112b1787',
                'panel' => 'f483adc1-314c-4360-b506-57dd333a03e9',
                'title' => 'Instagram — Série / barras (painel expandido)',
            ],
            [
                'dashboard' => '3c74f05d-9932-4e8c-80e6-d417c6125c34',
                'panel' => 'acd9b4e1-01e0-4590-9aab-902e394d74fd',
                'title' => 'WhatsApp — Série / barras (painel expandido)',
                'cell_class' => 'dsn-embed-grid__cell--wide',
            ],
        ];
        $expanded_embeds = [];
        foreach ($expanded as $item) {
            $expanded_embeds[] = [
                'src' => self::public_space_embed($item['dashboard'], $item['panel']),
                'title' => $item['title'],
                'dashboard' => $item['panel'],
                'natural_h' => 560,
                'cell_class' => (string) ($item['cell_class'] ?? ''),
            ];
        }
        $slides[] = [
            'title' => 'Destaques por painel',
            'subtitle' => 'Gráficos isolados via iframe do dashboard com painel expandido (expandedPanelId).',
            'kicker' => 'Kibana public · painéis expandidos',
            'pattern' => 'C',
            'slice' => ['dimension' => 'global', 'value' => 'public_panels'],
            'charts' => $charts,
            'embeds' => $expanded_embeds,
            'embed' => $expanded_embeds[0],
        ];

        return $slides;
    }

    /**
     * Dashboards remotos de teste, no mesmo bloco da visão geral por tema.
     *
     * @return array<int, array{src:string,title:string,dashboard:string,natural_h:int,cell_class?:string}>
     */
    private static function remote_test_embeds(): array
    {
        $defs = [
            [
                'id' => '0fa15a47-401f-41b3-83a7-c4d887dd8373',
                'title' => 'Top 10 grupos que mais enviam mensagens',
                'cell_class' => 'dsn-embed-grid__cell--wide dsn-embed-grid__cell--tall',
            ],
            [
                'id' => '3901c124-6f26-449e-ac88-641b3a96dc65',
                'title' => 'Youtube - Links de redes sociais postados em nas descrições ao longo do tempo',
            ],
            [
                'id' => 'cd422176-a520-4900-a31c-a4b99c4949c0',
                'title' => 'Youtube - Links para outras plataformas nos vídeos',
            ],
            [
                'id' => '21f03ee6-2a3a-4237-b87b-440ed6edd306',
                'title' => 'Instagram - Total de vídes coletados ao longo do tempo',
                'cell_class' => 'dsn-embed-grid__cell--wide',
            ],
        ];
        $embeds = [];
        foreach ($defs as $def) {
            $embeds[] = [
                'src' => self::remote_test_embed($def['id']),
                'title' => $def['title'],
                'dashboard' => $def['id'],
                'natural_h' => 600,
                'cell_class' => (string) ($def['cell_class'] ?? ''),
            ];
        }
        return $embeds;
    }

    /** Iframe de teste do dashboard remoto (Kibana público HTTPS). */
    private static function remote_test_embed(string $id): string
    {
        // auth_provider_hint antes do # → login anônimo sem "Continue as Guest" (docs Elastic).
        return self::public_kibana_base() . '/app/dashboards?auth_provider_hint=anonymous1#/view/' . rawurlencode($id)
            . '?embed=true&show-time-filter=true'
            . '&_g=' . self::KIBANA_G_PUBLIC;
    }

    /**
     * Embed do space public (dashboard inteiro ou um painel expandido).
     * auth_provider_hint=anonymous1 (antes do hash) dispara o provider anônimo automaticamente.
     */
    private static function kibana_g_for_platform(?string $platform = null): string
    {
        if ($platform !== null && isset(self::KIBANA_G_BY_PLATFORM[$platform])) {
            return self::KIBANA_G_BY_PLATFORM[$platform];
        }
        return self::KIBANA_G_PUBLIC;
    }

    private static function public_space_embed(
        string $dashboard_id,
        ?string $expanded_panel_id = null,
        ?string $platform = null
    ): string {
        $url = self::public_kibana_base() . '/s/public/app/dashboards?auth_provider_hint=anonymous1#/view/' . rawurlencode($dashboard_id)
            . '?embed=true&show-time-filter=true'
            . '&_g=' . self::kibana_g_for_platform($platform);
        if ($expanded_panel_id !== null && $expanded_panel_id !== '') {
            $url .= "&_a=(expandedPanelId:'" . $expanded_panel_id . "')";
        }
        return $url;
    }

    /**
     * Base HTTPS do Kibana Telegram (cluster dedicado; space default).
     */
    private static function telegram_kibana_base(): string
    {
        if (defined('DSN_KIBANA_TELEGRAM_URL') && is_string(DSN_KIBANA_TELEGRAM_URL) && DSN_KIBANA_TELEGRAM_URL !== '') {
            return rtrim(DSN_KIBANA_TELEGRAM_URL, '/');
        }
        $env = getenv('DSN_KIBANA_TELEGRAM_URL');
        if (is_string($env) && $env !== '') {
            return rtrim($env, '/');
        }
        return 'https://telegram.metodosdigitais.org';
    }

    /**
     * Embed anônimo no host Telegram (sem /s/public — space inexistente lá).
     * Mesmo padrão dos embeds ISC: auth_provider_hint antes do #; embed=true depois do #/view.
     */
    private static function telegram_embed(string $dashboard_id, ?string $platform = 'telegram'): string
    {
        return self::telegram_kibana_base()
            . '/app/dashboards?auth_provider_hint=anonymous1#/view/' . rawurlencode($dashboard_id)
            . '?embed=true&show-time-filter=true'
            . '&_g=' . self::kibana_g_for_platform($platform);
    }

    /**
     * Base do proxy local que injeta o login do .env (scripts/kibana-embed-proxy.mjs).
     * Evita a tela de login do Kibana nos iframes do space NM.
     */
    private static function kibana_embed_proxy_base(): string
    {
        if (defined('DSN_KIBANA_EMBED_PROXY_URL') && is_string(DSN_KIBANA_EMBED_PROXY_URL) && DSN_KIBANA_EMBED_PROXY_URL !== '') {
            return rtrim(DSN_KIBANA_EMBED_PROXY_URL, '/');
        }
        $env = getenv('DSN_KIBANA_EMBED_PROXY_URL');
        if (is_string($env) && $env !== '') {
            return rtrim($env, '/');
        }
        return 'http://localhost:5602';
    }

    /**
     * Embed do space pessoal de testes (cópias [NM]).
     * Usa o proxy local (login basic do .env) para não exibir a tela de login no iframe.
     */
    private static function nm_test_space_embed(string $dashboard_id, ?string $platform = null): string
    {
        return self::kibana_embed_proxy_base()
            . '/s/nm---space-de-testes/app/dashboards#/view/' . rawurlencode($dashboard_id)
            . '?embed=true&show-time-filter=true'
            . '&_g=' . self::kibana_g_for_platform($platform);
    }

    /**
     * Carrossel Por Plataforma — versões [NM] (slim + qualidade).
     * Produção: IDs no space /s/public. Local opt-in: space nm---space-de-testes via :5602.
     *
     * @return array<int, array<string, mixed>>
     */
    private static function nm_platform_slides(): array
    {
        $defs = [
            [
                'platform' => 'youtube',
                'public_id' => 'a2aa67ea-42eb-435a-9a7b-43e56da24df3',
                'nm_id' => 'fce8bb7f-7ee5-40ec-ba2c-85da02390e1e',
                'title' => 'Monitoramento de desinformação no YouTube',
                'subtitle' => 'Vacinas citadas, volume e links em vídeos no Brasil, entre abr/2005 e mai/2026.',
                'kicker' => 'YouTube',
            ],
            [
                'platform' => 'instagram',
                'public_id' => '7cf8cbd7-ea66-40de-82a3-459ac7f02eb2',
                'nm_id' => '54783f04-9d09-4d12-9ae9-4c445877f991',
                'title' => 'Classificação e menções no Instagram',
                'subtitle' => 'Posts Instagram no Brasil, entre ago/2011 e set/2026. Triagem por palavras-chave (não é verificação de fatos).',
                'kicker' => 'Instagram',
            ],
            [
                'platform' => 'whatsapp',
                'public_id' => '16b5932a-e11a-468c-a9ee-6c2f92818312',
                'nm_id' => 'd512d611-ca25-4b4c-8fa5-bb3d73c8ea24',
                'title' => 'Circulação de mensagens e vacinas no WhatsApp',
                'subtitle' => 'Vacinas citadas e volume de mensagens no Brasil, entre mai/2025 e out/2026.',
                'kicker' => 'WhatsApp',
            ],
            [
                'platform' => 'telegram',
                'embed_mode' => 'telegram',
                'public_id' => 'nm-dash-telegram-vacinas-volume',
                'nm_id' => 'nm-dash-telegram-vacinas-volume',
                'title' => 'Circulação de mensagens e vacinas no Telegram',
                'subtitle' => 'Vacinas citadas, volume de mensagens e vídeos mais partilhados no Brasil, de jan/2020 até o período atual.',
                'kicker' => 'Telegram',
            ],
        ];

        $use_local = self::prefer_nm_local_embeds();
        $slides = [];
        foreach ($defs as $item) {
            $id = $use_local ? $item['nm_id'] : $item['public_id'];
            $platform = (string) $item['platform'];
            $embed_mode = (string) ($item['embed_mode'] ?? '');
            if ($embed_mode === 'telegram') {
                // Host dedicado; sem space /s/public nem cópia NM local.
                $src = self::telegram_embed($item['public_id'], $platform);
                $id = $item['public_id'];
            } elseif ($use_local) {
                $src = self::nm_test_space_embed($id, $platform);
            } else {
                $src = self::public_space_embed($id, null, $platform);
            }
            $embed = [
                'src' => $src,
                'title' => $item['title'],
                'dashboard' => $id,
                'natural_h' => 920,
                'scroll' => true,
            ];
            $slides[] = [
                'title' => $item['title'],
                'subtitle' => $item['subtitle'],
                'kicker' => $item['kicker'],
                'pattern' => 'C',
                'slice' => ['dimension' => 'platform', 'value' => $item['title']],
                'charts' => [],
                'embeds' => [$embed],
                'embed' => $embed,
            ];
        }

        $slides[] = self::vac_desinfo_slide();
        return $slides;
    }

    /**
     * Último slide do carrossel plataforma: mapas cobertura × desinformação (HTML/Leaflet).
     *
     * @return array<string, mixed>
     */
    private static function vac_desinfo_slide(): array
    {
        return [
            'title' => 'Cobertura vacinal e desinformação por estado',
            'subtitle' => 'Cobertura e índice por UF no Brasil · WhatsApp · cobertura padrão Influenza 2024 · mensagens em 19 UFs (mai/2025–jul/2026).',
            'kicker' => 'WhatsApp · cobertura × desinformação',
            'layout' => 'vac-desinfo',
            'pattern' => 'M',
            'slice' => ['dimension' => 'geo', 'value' => 'vac_desinfo'],
            'charts' => [],
            'embeds' => [],
        ];
    }

    /** Altura natural do dashboard Kibana por padrão de mosaico (grid×∼20px). */
    private static function mosaic_natural_height(string $pattern): int
    {
        return match (strtoupper($pattern)) {
            'A' => 610,
            'B' => 690,
            'C' => 740,
            'D' => 520,
            default => 700,
        };
    }

    /**
     * Slots analíticos do mosaico (host): documenta barra + linha na mesma fatia (RNF-003 = 1 iframe Kibana).
     *
     * @param array<string, mixed> $def
     * @return array<int, array{id:string,title:string,subtitle:string,kind:string}>
     */
    private static function institutional_mosaic_charts(array $def): array
    {
        $dim = (string) ($def['slice']['dimension'] ?? 'global');
        if ($dim === 'platform') {
            return [
                [
                    'id' => 'slot-bars',
                    'kind' => 'bars',
                    'title' => 'Menções por tema',
                    'subtitle' => 'Barras estratificadas na fatia do canal',
                ],
                [
                    'id' => 'slot-line',
                    'kind' => 'line',
                    'title' => 'Evolução mensal',
                    'subtitle' => 'Série temporal 2021–2024',
                ],
                [
                    'id' => 'slot-extra',
                    'kind' => 'extra',
                    'title' => 'Temas × ano',
                    'subtitle' => 'Densidade complementar no mosaico',
                ],
            ];
        }
        if ($dim === 'theme') {
            return [
                [
                    'id' => 'slot-line',
                    'kind' => 'line',
                    'title' => 'Evolução mensal',
                    'subtitle' => 'Série temporal 2021–2024 no tema',
                ],
                [
                    'id' => 'slot-bars',
                    'kind' => 'bars',
                    'title' => 'Menções por plataforma',
                    'subtitle' => 'Barras estratificadas na fatia do tema',
                ],
                [
                    'id' => 'slot-extra',
                    'kind' => 'extra',
                    'title' => 'Estados em destaque',
                    'subtitle' => 'Concentração geográfica no mosaico',
                ],
            ];
        }
        return [
            [
                'id' => 'slot-bars',
                'kind' => 'bars',
                'title' => 'Volume estratificado',
                'subtitle' => 'Barras por tema ou plataforma',
            ],
            [
                'id' => 'slot-line',
                'kind' => 'line',
                'title' => 'Evolução mensal',
                'subtitle' => 'Série temporal 2021–2024',
            ],
            [
                'id' => 'slot-extra',
                'kind' => 'extra',
                'title' => 'Participação relativa',
                'subtitle' => 'Share no mosaico Kibana',
            ],
        ];
    }

    /**
     * Labels amigáveis para o layout institucional (V06 / glossário).
     *
     * @param array<int, array<string, mixed>> $kpis
     * @return array<int, array<string, mixed>>
     */
    private static function friendly_kpis(array $kpis): array
    {
        $map = [
            'kpi-events' => 'Total de menções',
            'kpi-engagement' => 'Alcance estimado',
            'kpi-themes' => 'Temas em destaque',
            'kpi-share' => 'Participação no total',
            'kpi-leader' => 'Participação da plataforma líder',
        ];
        $out = [];
        foreach ($kpis as $kpi) {
            $id = (string) ($kpi['id'] ?? '');
            if (isset($map[$id])) {
                $kpi['label'] = $map[$id];
            }
            $kpi['period_label'] = 'em relação ao ano anterior';
            $out[] = $kpi;
        }
        return $out;
    }

    /** Shell legado (mosaico dark / Swiper) — mantido para regressão até V13. */
    private static function render_legacy(array $atts, string $page): string
    {
        $initial = max(1, min(4, (int) $atts['slide']));
        $height = esc_attr($atts['height']);

        $slides = self::slides_for($page);
        $kibana = self::public_kibana_base();
        $shiny = rtrim((string) (getenv('DSN_SHINY_URL') ?: ''), '/');

        ob_start();
        ?>
        <div class="dsn-dashboard" data-page="<?php echo esc_attr($page); ?>" data-initial-slide="<?php echo (int) $initial; ?>">
            <div class="dsn-shell-header">
                <span class="dsn-badge-fake" role="status">Dados fictícios — demonstração</span>
            </div>

            <div class="swiper dsn-swiper" style="--dsn-embed-height: <?php echo $height; ?>">
                <div class="swiper-wrapper">
                    <?php foreach ($slides as $i => $slide) :
                        $idx = $i + 1;
                        $eager = $idx === $initial;
                        $layout = $slide['layout'] ?? 'single';
                        ?>
                        <div class="swiper-slide dsn-slide<?php echo $layout === 'mosaic' ? ' dsn-slide--mosaic' : ''; ?>"
                             data-slide-index="<?php echo (int) $idx; ?>"
                             data-embed-type="<?php echo esc_attr($slide['type'] ?? 'kibana'); ?>"
                             data-layout="<?php echo esc_attr($layout); ?>"
                             data-state="<?php echo esc_attr($slide['state'] ?? 'loading'); ?>">
                            <?php if ($layout === 'mosaic') : ?>
                                <?php
                                echo DSN_Mosaic::render(
                                    $slide['mosaic'],
                                    $kibana,
                                    $eager
                                );
                                ?>
                                <p class="dsn-slide-indicator dsn-slide-indicator--mosaic" aria-live="polite">
                                    <span class="dsn-slide-pos"><?php echo (int) $idx; ?></span> / 4
                                </p>
                            <?php else :
                                $type = $slide['type'];
                                $src = $type === 'kibana'
                                    ? $kibana . $slide['path']
                                    : $shiny . $slide['path'];
                                $state = $slide['state'] ?? 'loading';
                                $title = esc_attr($slide['title']);
                                $src_attr = esc_attr($src);
                                ?>
                                <p class="dsn-slide-caption"><?php echo esc_html($slide['caption']); ?></p>
                                <p class="dsn-slide-indicator" aria-live="polite">
                                    <span class="dsn-slide-pos"><?php echo (int) $idx; ?></span> / 4
                                </p>
                                <div class="dsn-embed-frame embed-wrapper">
                                    <?php if ($state === 'empty') : ?>
                                        <div class="dsn-state dsn-state--empty" role="status">Dado indisponível neste slide</div>
                                    <?php else : ?>
                                        <div class="dsn-state dsn-state--loading" hidden>Carregando visualização…</div>
                                        <div class="dsn-state dsn-state--error" hidden>Visualização temporariamente indisponível</div>
                                        <iframe
                                            class="dsn-embed-iframe"
                                            title="<?php echo $title; ?>"
                                            src="<?php echo $src_attr; ?>"
                                            loading="<?php echo $eager ? 'eager' : 'lazy'; ?>"
                                            referrerpolicy="no-referrer-when-downgrade"
                                            allow="fullscreen"
                                        ></iframe>
                                    <?php endif; ?>
                                </div>
                            <?php endif; ?>
                        </div>
                    <?php endforeach; ?>
                </div>
                <button type="button" class="swiper-button-prev dsn-ctrl" aria-label="Slide anterior"></button>
                <button type="button" class="swiper-button-next dsn-ctrl" aria-label="Próximo slide"></button>
                <div class="swiper-pagination dsn-pagination" aria-label="Posição do carrossel"></div>
            </div>
        </div>
        <?php
        return (string) ob_get_clean();
    }

    private static function kibana_embed_path(string $dashboard_id): string
    {
        return '/app/dashboards#/view/' . $dashboard_id
            . '?embed=true&theme:light=true&hide-filter-bar=true&hide-time-picker=true'
            . '&_g=' . self::KIBANA_G;
    }

    /**
     * @return array<int, array<string, mixed>>
     */
    private static function slides_for(string $page): array
    {
        if ($page === 'plataforma') {
            return [
                self::slide_plataforma_global_c(),
                self::slide_platform_mosaic_b(
                    'WhatsApp',
                    'whatsapp',
                    'WhatsApp · 2021–2024',
                    'O que circula no WhatsApp: tendencia, temas x ano e top temas?',
                    'kpis-whatsapp.json'
                ),
                self::slide_platform_mosaic_b(
                    'YouTube',
                    'youtube',
                    'YouTube · 2021–2024',
                    'O que circula no YouTube: tendencia, temas x ano e top temas?',
                    'kpis-youtube.json'
                ),
                self::slide_platform_mosaic_b(
                    'Facebook',
                    'facebook',
                    'Facebook · 2021–2024',
                    'O que circula no Facebook: tendencia, temas x ano e top temas?',
                    'kpis-facebook.json'
                ),
            ];
        }

        return [
            self::slide_global_mosaic_c(),
            self::slide_theme_mosaic_a(
                'eleicao',
                'Eleicao · 2021–2024',
                'Como a desinformacao sobre eleicao evolui no tempo e onde se concentra (plataforma/UF)?',
                'kpis-eleicao.json'
            ),
            self::slide_theme_mosaic_a(
                'vacinas',
                'Vacinas · 2021–2024',
                'Como a desinformacao sobre vacinas evolui no tempo e onde se concentra (plataforma/UF)?',
                'kpis-vacinas.json'
            ),
            self::slide_geo_mosaic_d(),
        ];
    }

    /** @return array<string, mixed> */
    private static function slide_global_mosaic_c(): array
    {
        $json = DSN_KPI::load_json('data/kpis-global-tema.json');
        $kpis = $json['kpis'] ?? self::fallback_kpis();
        return [
            'layout' => 'mosaic',
            'pattern' => 'C',
            'type' => 'mosaic',
            'state' => 'loading',
            'mosaic' => [
                'title' => 'Plataformas x Temas · 2021–2024',
                'question' => 'Como volume e engajamento se distribuem entre temas e plataformas (2021–2024)?',
                'pattern' => 'C',
                'slice' => ['dimension' => 'global', 'value' => 'all'],
                'kpis' => $kpis,
                'charts' => [
                    'dashboard' => [
                        'title' => 'Kibana — plataformas x temas (mosaico)',
                        'path' => DSN_Mosaic::embed_path('dsn-mosaic-t1'),
                    ],
                ],
            ],
        ];
    }

    /** @return array<string, mixed> */
    private static function slide_theme_mosaic_a(
        string $theme,
        string $title,
        string $question,
        string $kpi_file
    ): array {
        $json = DSN_KPI::load_json('data/' . $kpi_file);
        $kpis = $json['kpis'] ?? self::fallback_kpis();
        $slug = $theme;
        return [
            'layout' => 'mosaic',
            'pattern' => 'A',
            'type' => 'mosaic',
            'state' => 'loading',
            'mosaic' => [
                'title' => $title,
                'question' => $question,
                'pattern' => 'A',
                'slice' => ['dimension' => 'theme', 'value' => $theme],
                'kpis' => $kpis,
                'charts' => [
                    'dashboard' => [
                        'title' => "Kibana — {$theme} mosaico",
                        'path' => DSN_Mosaic::embed_path("dsn-mosaic-{$slug}"),
                    ],
                ],
            ],
        ];
    }

    /** @return array<string, mixed> */
    private static function slide_geo_mosaic_d(): array
    {
        $json = DSN_KPI::load_json('data/kpis-geo.json');
        $kpis = $json['kpis'] ?? self::fallback_kpis();
        return [
            'layout' => 'mosaic',
            'pattern' => 'D',
            'type' => 'mosaic',
            'state' => isset($_GET['dsn_empty']) ? 'empty' : 'loading',
            'mosaic' => [
                'title' => 'Distribuicao geografica · 2021–2024',
                'question' => 'Quais UFs e macrorregioes concentram eventos e como evoluem?',
                'pattern' => 'D',
                'slice' => ['dimension' => 'geo', 'value' => 'uf_region'],
                'kpis' => $kpis,
                'charts' => [
                    'dashboard' => [
                        'title' => 'Kibana — distribuicao geografica (mosaico)',
                        'path' => DSN_Mosaic::embed_path('dsn-mosaic-t4'),
                    ],
                ],
            ],
        ];
    }

    /** @return array<string, mixed> */
    private static function slide_plataforma_global_c(): array
    {
        $json = DSN_KPI::load_json('data/kpis-global-plataforma.json');
        $kpis = $json['kpis'] ?? self::fallback_kpis();
        return [
            'layout' => 'mosaic',
            'pattern' => 'C',
            'type' => 'mosaic',
            'state' => 'loading',
            'mosaic' => [
                'title' => 'Volume por plataforma · 2021–2024',
                'question' => 'Qual o share e a evolucao do volume total por plataforma?',
                'pattern' => 'C',
                'slice' => ['dimension' => 'global', 'value' => 'platform_angle'],
                'kpis' => $kpis,
                'charts' => [
                    'dashboard' => [
                        'title' => 'Kibana — volume por plataforma (mosaico)',
                        'path' => DSN_Mosaic::embed_path('dsn-mosaic-p1'),
                    ],
                ],
            ],
        ];
    }

    /** @return array<string, mixed> */
    private static function slide_platform_mosaic_b(
        string $platform,
        string $slug,
        string $title,
        string $question,
        string $kpi_file
    ): array {
        $json = DSN_KPI::load_json('data/' . $kpi_file);
        $kpis = $json['kpis'] ?? self::fallback_kpis();
        return [
            'layout' => 'mosaic',
            'pattern' => 'B',
            'type' => 'mosaic',
            'state' => 'loading',
            'mosaic' => [
                'title' => $title,
                'question' => $question,
                'pattern' => 'B',
                'slice' => ['dimension' => 'platform', 'value' => $platform],
                'kpis' => $kpis,
                'charts' => [
                    'dashboard' => [
                        'title' => "Kibana — {$platform} mosaico",
                        'path' => DSN_Mosaic::embed_path("dsn-mosaic-{$slug}"),
                    ],
                ],
            ],
        ];
    }

    /** @return array<int, array<string, mixed>> */
    private static function fallback_kpis(): array
    {
        return [
            [
                'id' => 'kpi-events',
                'label' => 'Eventos 2024',
                'value' => 0,
                'format' => 'int',
                'delta_pct' => null,
                'period_label' => 'vs 2023',
            ],
            [
                'id' => 'kpi-engagement',
                'label' => 'Engajamento soma 2024',
                'value' => 0,
                'format' => 'int',
                'delta_pct' => null,
                'period_label' => 'vs 2023',
            ],
            [
                'id' => 'kpi-share',
                'label' => 'Share',
                'value' => 0,
                'format' => 'pct',
                'delta_pct' => null,
                'period_label' => 'referencia',
            ],
            [
                'id' => 'kpi-leader',
                'label' => 'Destaque',
                'value' => '—',
                'format' => 'text',
                'delta_pct' => null,
                'period_label' => 'em 2024',
            ],
        ];
    }
}
