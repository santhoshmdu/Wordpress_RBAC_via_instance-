<?php
/*
Plugin Name: RBAC Instance Router
Description: Provides instance detection logging and admin UI enhancements for the multi-instance architecture.
Version: 1.0
Author: Platform Engineering
*/

// Get instance ID from wp-config or detect from URL
$instance_id = defined('RBAC_INSTANCE_ID') ? RBAC_INSTANCE_ID : 'main';

/**
 * Log all admin requests with instance info
 */
if (is_admin()) {
    add_action('admin_init', function() {
        global $wpdb;
        
        $instance = defined('RBAC_INSTANCE_ID') ? RBAC_INSTANCE_ID : 'main';
        $db_name = defined('RBAC_DB_NAME') ? RBAC_DB_NAME : $wpdb->dbname;
        
        // Only log in debug mode
        if (defined('WP_DEBUG') && WP_DEBUG) {
            error_log("RBAC CMS: Request to [{$_SERVER['REQUEST_URI']}] -> mapped to DB [$db_name] Instance [$instance]");
        }
    });
}

/**
 * Add instance indicator to admin bar
 */
add_action('admin_bar_menu', function($wp_admin_bar) {
    $instance = defined('RBAC_INSTANCE_ID') ? RBAC_INSTANCE_ID : 'main';
    $is_main = ($instance === 'main' || $instance === 'LIVE');
    
    $color = $is_main ? '#0073aa' : '#46b450';
    $icon = $is_main ? '🏠' : '👤';
    
    $wp_admin_bar->add_node(array(
        'id' => 'rbac-instance',
        'title' => "<span style='background:$color;color:#fff;padding:2px 8px;border-radius:3px;font-size:11px;'>$icon " . strtoupper($instance) . "</span>",
        'href' => '#',
        'meta' => array(
            'title' => 'Current RBAC Instance: ' . $instance
        )
    ));
}, 5);

/**
 * Add instance info to admin footer
 */
add_filter('admin_footer_text', function($text) {
    $instance = defined('RBAC_INSTANCE_ID') ? RBAC_INSTANCE_ID : 'main';
    $db_name = defined('RBAC_DB_NAME') ? RBAC_DB_NAME : DB_NAME;
    
    return $text . " | <strong>RBAC Instance:</strong> <code>$instance</code> | <strong>Database:</strong> <code>$db_name</code>";
});

/**
 * Customize admin color scheme based on instance
 */
add_action('admin_head', function() {
    $instance = defined('RBAC_INSTANCE_ID') ? RBAC_INSTANCE_ID : 'main';
    $is_main = ($instance === 'main' || $instance === 'LIVE');
    
    if (!$is_main) {
        // User workspace - add subtle indicator
        echo '<style>
            #wpadminbar { background: linear-gradient(90deg, #23282d 0%, #2c3338 100%); }
            #wpadminbar::before {
                content: "";
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 2px;
                background: linear-gradient(90deg, #46b450, #00a0d2);
            }
        </style>';
    }
});

/**
 * Redirect logged-out users to React login
 */
add_action('login_init', function() {
    // Don't redirect for logout requests
    if (isset($_GET['action']) && $_GET['action'] === 'logout') {
        return;
    }
    
    // Don't redirect for SSO requests
    if (isset($_GET['rbac_sso'])) {
        return;
    }
    
    // Check if RBAC React URL is configured
    $react_url = get_option('wp_rbac_react_url', '');
    
    if ($react_url && !isset($_GET['wp_login'])) {
        wp_redirect($react_url . '/login?from=wp');
        exit;
    }
});

/**
 * Dashboard widget with instance info
 */
add_action('wp_dashboard_setup', function() {
    wp_add_dashboard_widget(
        'rbac_instance_widget',
        '📊 RBAC Instance Status',
        'rbac_render_instance_widget'
    );
});

function rbac_render_instance_widget() {
    $instance = defined('RBAC_INSTANCE_ID') ? RBAC_INSTANCE_ID : 'main';
    $db_name = defined('RBAC_DB_NAME') ? RBAC_DB_NAME : DB_NAME;
    $is_main = ($instance === 'main' || $instance === 'LIVE');
    
    $current_user = wp_get_current_user();
    $rbac_id = get_user_meta($current_user->ID, 'rbac_user_id', true);
    ?>
    <div style="font-size:14px;">
        <p><strong>Instance:</strong> 
            <span style="background:<?php echo $is_main ? '#0073aa' : '#46b450'; ?>;color:#fff;padding:2px 8px;border-radius:3px;">
                <?php echo strtoupper($instance); ?>
            </span>
        </p>
        <p><strong>Database:</strong> <code><?php echo esc_html($db_name); ?></code></p>
        <p><strong>Logged in as:</strong> <?php echo esc_html($current_user->display_name); ?></p>
        <?php if ($rbac_id): ?>
        <p><strong>RBAC User ID:</strong> <code><?php echo esc_html($rbac_id); ?></code></p>
        <?php endif; ?>
        <hr>
        <p style="font-size:12px;color:#666;">
            <?php if ($is_main): ?>
                This is the <strong>main production instance</strong>. Changes here affect all users.
            <?php else: ?>
                This is your <strong>personal workspace</strong>. Changes are tracked and can be submitted for review.
            <?php endif; ?>
        </p>
    </div>
    <?php
}
