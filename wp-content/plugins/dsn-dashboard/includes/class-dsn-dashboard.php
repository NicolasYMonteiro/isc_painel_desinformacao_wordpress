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
        add_action('wp_enqueue_scripts', [$this, 'assets']);
        add_filter('body_class', [$this, 'body_class']);
        add_filter('language_attributes', [$this, 'html_class']);
    }

    public function assets(): void
    {
        if (!$this->is_dashboard_page()) {
            return;
        }

        /* V02 — tokens claros (canônicos) */
        wp_enqueue_style(
            'dsn-design-tokens',
            DSN_DASH_URL . 'assets/css/design-tokens.css',
            [],
            DSN_DASH_VERSION
        );

        if ($this->is_institutional_layout()) {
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
                'kibanaUrl' => getenv('DSN_KIBANA_URL') ?: 'http://localhost:5601',
                'shinyUrl' => getenv('DSN_SHINY_URL') ?: 'http://localhost:3838',
                'transitionMs' => 280,
            ]);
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
            'kibanaUrl' => getenv('DSN_KIBANA_URL') ?: 'http://localhost:5601',
            'shinyUrl' => getenv('DSN_SHINY_URL') ?: 'http://localhost:3838',
            'transitionMs' => 280,
        ]);
    }

    public function body_class(array $classes): array
    {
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
}
