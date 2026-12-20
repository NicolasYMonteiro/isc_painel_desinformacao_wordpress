<?php
if (!defined('ABSPATH')) {
    exit;
}

final class DSN_Pages
{
    public static function register(): void
    {
        add_action('init', [self::class, 'ensure_pages']);
        // /por-plataforma/ permanece ativo: carrossel com dashs [NM] (space de testes).
    }

    public static function activate(): void
    {
        self::ensure_pages();
        flush_rewrite_rules();
    }

    public static function ensure_pages(): void
    {
        $pages = [
            'por-tema' => [
                'title' => 'Por Tema',
                'content' => '[dsn_dashboard page="tema"]',
            ],
            'por-plataforma' => [
                'title' => 'Por Plataforma',
                'content' => '[dsn_dashboard page="plataforma"]',
            ],
            'inicio' => [
                'title' => 'Início',
                'content' => '[dsn_landing]',
            ],
        ];

        $landing_id = 0;
        foreach ($pages as $slug => $cfg) {
            $existing = get_page_by_path($slug);
            if ($existing instanceof WP_Post) {
                if ($slug === 'inicio') {
                    $landing_id = (int) $existing->ID;
                }
                continue;
            }
            $created = wp_insert_post([
                'post_title' => $cfg['title'],
                'post_name' => $slug,
                'post_status' => 'publish',
                'post_type' => 'page',
                'post_content' => $cfg['content'],
            ]);
            if ($slug === 'inicio' && is_int($created) && $created > 0) {
                $landing_id = $created;
            }
        }

        if ($landing_id > 0 && (get_option('show_on_front') !== 'page' || (int) get_option('page_on_front') !== $landing_id)) {
            update_option('show_on_front', 'page');
            update_option('page_on_front', $landing_id);
        }
    }
}
