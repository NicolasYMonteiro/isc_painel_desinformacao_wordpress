<?php
if (!defined('ABSPATH')) {
    exit;
}
?><!DOCTYPE html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo('charset'); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="dsn-build" content="<?php echo esc_attr((string) DSN_DASH_VERSION); ?>">
<meta http-equiv="Cache-Control" content="no-store, no-cache, must-revalidate, max-age=0">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
<?php wp_head(); ?>
</head>
<!-- dsn-build:<?php echo esc_html((string) DSN_DASH_VERSION); ?> -->
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<?php echo DSN_Landing::markup(); ?>
<?php wp_footer(); ?>
</body>
</html>
