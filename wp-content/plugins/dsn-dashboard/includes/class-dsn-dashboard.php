<?php
if (!defined('ABSPATH')) {
    exit;
}

final class DSN_Dashboard
{
    private static ?self $instance = null;

    public static function instance(): self
    {
        if (self::$instance === null) {
            self::$instance = new self();
        }
        return self::$instance;
    }

    public function init(): void
    {
        DSN_Shortcode::register();
        DSN_Pages::register();
        DSN_Landing::register();
        add_action('wp_enqueue_scripts', [$this, 'assets']);
        add_filter('body_class', [$this, 'body_class']);
        add_filter('language_attributes', [$this, 'html_class']);
    }

    public function assets(): void
    {
        $landing = $this->is_landing_page();
        if (!$this->is_dashboard_page() && !$landing) {
            return;
        }

        /* V02 — tokens claros (canônicos) */
        wp_enqueue_style(
            'dsn-design-tokens',
            DSN_DASH_URL . 'assets/css/design-tokens.css',
            [],
            DSN_DASH_VERSION
        );

        if ($landing || $this->is_institutional_layout()) {
            wp_enqueue_style(
                'swiper',
                'https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.css',
                [],
                '11'
            );
            wp_enqueue_style(
                'dsn-dashboard-institutional',
                DSN_DASH_URL . 'assets/css/dashboard.css',
                ['swiper', 'dsn-design-tokens'],
                DSN_DASH_VERSION
            );
            wp_enqueue_script(
                'swiper',
                'https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.js',
                [],
                '11',
                true
            );
            wp_enqueue_script(
                'dsn-dashboard',
                DSN_DASH_URL . 'assets/js/dsn-dashboard.js',
                ['swiper'],
                DSN_DASH_VERSION,
                true
            );
            wp_localize_script('dsn-dashboard', 'dsnDash', [
                'kibanaUrl' => self::public_kibana_url(),
                'shinyUrl' => getenv('DSN_SHINY_URL') ?: '',
                'transitionMs' => 280,
            ]);
            $this->enqueue_vac_desinfo_assets();
            if ($landing) {
                wp_enqueue_style(
                    'dsn-landing-font',
                    'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;900&display=swap',
                    [],
                    null
                );
                wp_enqueue_style(
                    'dsn-landing',
                    DSN_DASH_URL . 'assets/css/landing.css',
                    ['dsn-dashboard-institutional', 'dsn-landing-font'],
                    DSN_DASH_VERSION
                );
                wp_enqueue_script(
                    'dsn-landing',
                    DSN_DASH_URL . 'assets/js/landing.js',
                    ['dsn-dashboard'],
                    DSN_DASH_VERSION,
                    true
                );
            }
            return;
        }

        wp_enqueue_style(
            'swiper',
            'https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.css',
            [],
            '11'
        );
        wp_enqueue_style(
            'dsn-dashboard',
            DSN_DASH_URL . 'assets/css/dsn-dashboard.css',
            ['swiper', 'dsn-design-tokens'],
            DSN_DASH_VERSION
        );

        wp_enqueue_script(
            'swiper',
            'https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.js',
            [],
            '11',
            true
        );
        wp_enqueue_script(
            'dsn-dashboard',
            DSN_DASH_URL . 'assets/js/dsn-dashboard.js',
            ['swiper'],
            DSN_DASH_VERSION,
            true
        );

        wp_localize_script('dsn-dashboard', 'dsnDash', [
            'kibanaUrl' => self::public_kibana_url(),
            'shinyUrl' => getenv('DSN_SHINY_URL') ?: '',
            'transitionMs' => 280,
        ]);
    }

    /**
     * Assets do slide mapas cobertura × desinformação (Leaflet + dados estáticos).
     * Enfileirado no layout institucional (páginas de painel e landing com carrossel).
     */
    private function enqueue_vac_desinfo_assets(): void
    {
        wp_enqueue_style(
            'leaflet',
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
            [],
            '1.9.4'
        );
        wp_enqueue_style(
            'dsn-vac-desinfo-maps',
            DSN_DASH_URL . 'assets/css/vac-desinfo-maps.css',
            ['leaflet', 'dsn-design-tokens'],
            DSN_DASH_VERSION
        );
        wp_enqueue_script(
            'leaflet',
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
            [],
            '1.9.4',
            true
        );
        wp_enqueue_script(
            'chartjs',
            'https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js',
            [],
            '4.4.7',
            true
        );
        wp_enqueue_script(
            'dsn-vac-desinfo-maps',
            DSN_DASH_URL . 'assets/js/dsn-vac-desinfo-maps.js',
            ['leaflet', 'chartjs', 'dsn-dashboard'],
            DSN_DASH_VERSION,
            true
        );
        wp_localize_script('dsn-vac-desinfo-maps', 'dsnVacDesinfo', [
            'dataUrl' => DSN_DASH_URL . 'data/vac-desinfo.json',
            'geoUrl' => DSN_DASH_URL . 'assets/geo/brazil-states.geojson',
            'colorScale' => [
                'colors' => ['#ffffcc', '#ffeda0', '#fed976', '#feb24c', '#fd8d3c', '#fc4e2a', '#e31a1c', '#b10026'],
                'label_low' => 'Baixa',
                'label_high' => 'Alta',
            ],
        ]);
    }

    /** Base do Kibana público remoto (sem Docker :5601 / proxy :5602). */
    private static function public_kibana_url(): string
    {
        if (defined('DSN_KIBANA_PUBLIC_URL') && is_string(DSN_KIBANA_PUBLIC_URL) && DSN_KIBANA_PUBLIC_URL !== '') {
            return rtrim(DSN_KIBANA_PUBLIC_URL, '/');
        }
        $env = getenv('DSN_KIBANA_PUBLIC_URL');
        if (is_string($env) && $env !== '') {
            return rtrim($env, '/');
        }
        $legacy = getenv('DSN_KIBANA_URL');
        if (is_string($legacy) && $legacy !== '' && strpos($legacy, 'localhost') === false) {
            return rtrim($legacy, '/');
        }
        return 'https://isc.metodosdigitais.org';
    }

    public function body_class(array $classes): array
    {
        if ($this->is_landing_page()) {
            $classes[] = 'dsn-landing-page';
        }
        if (!$this->is_dashboard_page()) {
            return $classes;
        }
        if ($this->is_institutional_layout()) {
            $classes[] = 'dsn-institutional';
        } else {
            $classes[] = 'dsn-no-scroll';
        }
        return $classes;
    }

    /** BUG-001: trava overflow também no <html> (somente layout legado fullscreen). */
    public function html_class(string $output): string
    {
        if (!$this->is_dashboard_page() || $this->is_institutional_layout()) {
            return $output;
        }
        if (str_contains($output, 'dsn-html-lock')) {
            return $output;
        }
        if (preg_match('/\bclass=("|\')([^"\']*)\1/', $output, $m)) {
            $quote = $m[1];
            $classes = trim($m[2] . ' dsn-html-lock');
            return preg_replace(
                '/\bclass=("|\')([^"\']*)\1/',
                'class=' . $quote . $classes . $quote,
                $output,
                1
            ) ?? $output;
        }
        return trim($output . ' class="dsn-html-lock"');
    }

    /** Layout institucional é o default do shortcode desde V03. */
    private function is_institutional_layout(): bool
    {
        if (!$this->is_dashboard_page()) {
            return false;
        }
        $post = get_post();
        if (!$post) {
            return false;
        }
        // layout="legacy" no shortcode → shell dark/mosaico
        return !preg_match(
            '/\[dsn_dashboard[^\]]*layout\s*=\s*[\'"]legacy[\'"]/',
            $post->post_content
        );
    }

    private function is_dashboard_page(): bool
    {
        if (!is_singular()) {
            return false;
        }
        $post = get_post();
        return $post && has_shortcode($post->post_content, 'dsn_dashboard');
    }

    private function is_landing_page(): bool
    {
        return DSN_Landing::is_current();
    }
}
