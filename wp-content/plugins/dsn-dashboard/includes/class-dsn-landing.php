<?php
if (!defined('ABSPATH')) {
    exit;
}

final class DSN_Landing
{
    public static function register(): void
    {
        add_shortcode('dsn_landing', [self::class, 'shortcode']);
        add_filter('template_include', [self::class, 'template']);
        // Cedo: impede page cache (W3TC) e define headers anti-cache do HTML.
        add_action('plugins_loaded', [self::class, 'maybe_define_donotcache'], 1);
        add_action('send_headers', [self::class, 'nocache_landing'], 0);
        // InfinityFree (?i=1) e busts de deploy criam URLs “paralelas” com cache distinto.
        add_action('template_redirect', [self::class, 'canonical_strip_junk_query'], 0);
        add_action('template_redirect', [self::class, 'nocache_landing'], 1);
        add_filter('wp_headers', [self::class, 'filter_headers']);
        add_filter('w3tc_can_cache', [self::class, 'w3tc_can_cache'], 10, 2);
    }

    /**
     * Remove query params de anti-bot/cache-bust do host para uma URL canônica única.
     * Ex.: /?i=1 → /  (evita diferença de atualização entre variantes).
     */
    public static function canonical_strip_junk_query(): void
    {
        if (is_admin() || wp_doing_ajax() || (defined('REST_REQUEST') && REST_REQUEST)) {
            return;
        }
        if (empty($_GET) || !is_array($_GET)) {
            return;
        }

        $junk = ['i', 'nocache', 'dsn_bust', 'v', 'att'];
        $had_junk = false;
        $keep = [];
        foreach ($_GET as $key => $value) {
            $k = strtolower((string) $key);
            if (in_array($k, $junk, true)) {
                $had_junk = true;
                continue;
            }
            $keep[$key] = $value;
        }
        if (!$had_junk) {
            return;
        }

        $uri = $_SERVER['REQUEST_URI'] ?? '/';
        $path = (string) (parse_url(is_string($uri) ? $uri : '/', PHP_URL_PATH) ?: '/');
        $target = home_url($path === '' ? '/' : $path);
        if ($keep !== []) {
            $target = add_query_arg($keep, $target);
        }
        wp_safe_redirect($target, 301);
        exit;
    }

    /**
     * Em páginas do painel/landing, sinaliza ao W3TC e afins para não cachear HTML.
     */
    public static function maybe_define_donotcache(): void
    {
        // Sem query ainda; reforçado em template_redirect via is_current / is_dashboard.
    }

    public static function nocache_landing(): void
    {
        if (!self::should_nocache_html()) {
            return;
        }
        if (!defined('DONOTCACHEPAGE')) {
            define('DONOTCACHEPAGE', true);
        }
        if (!defined('DONOTCACHEDB')) {
            define('DONOTCACHEDB', true);
        }
        if (function_exists('nocache_headers')) {
            nocache_headers();
        }
        // HTML nunca em cache de browser/proxy — assets usam ?ver=DSN_DASH_VERSION.
        header('Cache-Control: no-store, no-cache, must-revalidate, max-age=0');
        header('Pragma: no-cache');
        header('Expires: 0');
        header('CDN-Cache-Control: no-store');
        header('Cloudflare-CDN-Cache-Control: no-store');
        header('Surrogate-Control: no-store');
        header('X-DSN-Build: ' . (defined('DSN_DASH_VERSION') ? DSN_DASH_VERSION : ''));
    }

    /**
     * @param array<string, string> $headers
     * @return array<string, string>
     */
    public static function filter_headers(array $headers): array
    {
        if (!self::should_nocache_html()) {
            return $headers;
        }
        $headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0';
        $headers['Pragma'] = 'no-cache';
        $headers['Expires'] = '0';
        $headers['X-DSN-Build'] = defined('DSN_DASH_VERSION') ? (string) DSN_DASH_VERSION : '';
        return $headers;
    }

    /**
     * @param bool   $can_cache
     * @param mixed  $w3_buffer
     */
    public static function w3tc_can_cache($can_cache, $w3_buffer = null): bool
    {
        if (self::should_nocache_html()) {
            return false;
        }
        return (bool) $can_cache;
    }

    public static function should_nocache_html(): bool
    {
        if (self::is_current()) {
            return true;
        }
        if (is_page(['inicio', 'por-plataforma', 'por-tema'])) {
            return true;
        }
        // Fallback por URI (antes do query estar pronto / page cache file_generic).
        $uri = $_SERVER['REQUEST_URI'] ?? '';
        if (!is_string($uri) || $uri === '') {
            return false;
        }
        $path = (string) (parse_url($uri, PHP_URL_PATH) ?: '/');
        if ($path === '/' || $path === '') {
            return true;
        }
        return (bool) preg_match('#^/(inicio|por-plataforma|por-tema)(/|$)#', $path);
    }

    public static function is_current(): bool
    {
        $post = get_queried_object();
        if (!$post instanceof WP_Post) {
            $post = get_post();
        }
        return $post instanceof WP_Post && has_shortcode($post->post_content, 'dsn_landing');
    }

    public static function template(string $template): string
    {
        if (!self::is_current()) {
            return $template;
        }
        return DSN_DASH_PATH . 'templates/landing-canvas.php';
    }

    public static function shortcode(): string
    {
        return self::markup();
    }

    public static function markup(): string
    {
        ob_start();
        include DSN_DASH_PATH . 'templates/landing.php';
        return (string) ob_get_clean();
    }
}
