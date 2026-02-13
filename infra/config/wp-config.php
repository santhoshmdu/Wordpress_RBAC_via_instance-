<?php
/**
 * The base configuration for WordPress
 *
 * This file handles dynamic database switching for the Multi-Instance Architecture.
 */

// 1. Parse the Request URI to determine the instance
$request_uri = $_SERVER['REQUEST_URI'];
$parts = explode('/', trim($request_uri, '/'));

// Default to Live
$db_name = 'rbac_db';
$table_prefix = 'wp_';
$instance_type = 'LIVE';

// Check for MAIN-TEST
if (isset($parts[0]) && $parts[0] === 'main-test') {
    $db_name = 'rbac_db_main_test';
    $instance_type = 'MAIN_TEST';
}
// Check for Superadmin Alias
elseif (isset($parts[0]) && $parts[0] === 'superadmin') {
    $db_name = 'rbac_db_u_superadmin';  // Underscores instead of hyphens
    $instance_type = 'USER_WORKSPACE';
}
// Check for User Instances (starts with 'user_' or 'u-')
elseif (isset($parts[0]) && (strpos($parts[0], 'user_') === 0 || strpos($parts[0], 'u-') === 0)) {
    // Sanitize user ID to prevent SQL injection via DB name
    $safe_user_id = preg_replace('/[^a-zA-Z0-9_-]/', '', $parts[0]);
    // Convert hyphens to underscores for MySQL compatibility
    $db_safe_id = str_replace('-', '_', $safe_user_id);
    $db_name = 'rbac_db_' . $db_safe_id;
    $instance_type = 'USER_WORKSPACE';
}
// Generic instance path - any alphanumeric string that's not a WordPress file/dir
elseif (isset($parts[0]) && !empty($parts[0]) && 
        !in_array($parts[0], ['wp-admin', 'wp-content', 'wp-includes', 'wp-json', 'favicon.ico', 'robots.txt']) &&
        preg_match('/^[a-zA-Z0-9][a-zA-Z0-9_-]*$/', $parts[0])) {
    // This could be a dynamically created user instance
    $safe_user_id = preg_replace('/[^a-zA-Z0-9_-]/', '', $parts[0]);
    // Convert hyphens to underscores for MySQL compatibility
    $db_safe_id = str_replace('-', '_', $safe_user_id);
    $db_name = 'rbac_db_' . $db_safe_id;
    $instance_type = 'USER_WORKSPACE';
}

// ** Database settings ** //
define( 'DB_NAME', $db_name );
define( 'DB_USER', getenv('WORDPRESS_DB_USER') ?: 'root' );
define( 'DB_PASSWORD', getenv('WORDPRESS_DB_PASSWORD') ?: 'password' );
define( 'DB_HOST', getenv('WORDPRESS_DB_HOST') ?: 'db:3306' );
define( 'DB_CHARSET', 'utf8mb4' );
define( 'DB_COLLATE', '' );

// ** Dynamic URL Settings ** //
$protocol = (isset($_SERVER['HTTPS']) && $_SERVER['HTTPS'] === 'on') ? "https://" : "http://";
$host = $_SERVER['HTTP_HOST'];

if ($instance_type === 'MAIN_TEST') {
    define('WP_HOME', $protocol . $host . '/main-test');
    define('WP_SITEURL', $protocol . $host . '/main-test');
} elseif ($instance_type === 'USER_WORKSPACE' && isset($parts[0])) {
    define('WP_HOME', $protocol . $host . '/' . $parts[0]);
    define('WP_SITEURL', $protocol . $host . '/' . $parts[0]);
} else {
    // Live
    define('WP_HOME', $protocol . $host);
    define('WP_SITEURL', $protocol . $host);
}

// ** Cookie Settings for Isolation ** //
if ($instance_type === 'USER_WORKSPACE' && isset($parts[0])) {
    define( 'COOKIEPATH', '/' . $parts[0] . '/' );
    define( 'SITECOOKIEPATH', '/' . $parts[0] . '/' );
    define( 'ADMIN_COOKIE_PATH', '/' . $parts[0] . '/wp-admin' ); 
    // define( 'PLUGINS_COOKIE_PATH', '/' . $parts[0] . '/wp-content/plugins' ); 
} elseif ($instance_type === 'MAIN_TEST') {
     define( 'COOKIEPATH', '/main-test/' );
     define( 'SITECOOKIEPATH', '/main-test/' );
     define( 'ADMIN_COOKIE_PATH', '/main-test/wp-admin' );
}

define('WP_ALLOW_REPAIR', true);

// ** Auth Keys and Salts ** //
define( 'AUTH_KEY',         getenv('WORDPRESS_AUTH_KEY') );
define( 'SECURE_AUTH_KEY',  getenv('WORDPRESS_SECURE_AUTH_KEY') );
define( 'LOGGED_IN_KEY',    getenv('WORDPRESS_LOGGED_IN_KEY') );
define( 'NONCE_KEY',        getenv('WORDPRESS_NONCE_KEY') );
define( 'AUTH_SALT',        getenv('WORDPRESS_AUTH_SALT') );
define( 'SECURE_AUTH_SALT', getenv('WORDPRESS_SECURE_AUTH_SALT') );
define( 'LOGGED_IN_SALT',   getenv('WORDPRESS_LOGGED_IN_SALT') );
define( 'NONCE_SALT',       getenv('WORDPRESS_NONCE_SALT') );

// ** Debugging ** //
// Log the decision for verification (viewable in docker logs)
error_log("RBAC CMS: Request to [$request_uri] -> mapped to DB [$db_name] ($instance_type)");

define( 'WP_DEBUG', true );
define( 'WP_DEBUG_LOG', true ); 
define( 'WP_DEBUG_DISPLAY', false );

/* That's all, stop editing! Happy publishing. */

/** Absolute path to the WordPress directory. */
if ( ! defined( 'ABSPATH' ) ) {
	define( 'ABSPATH', __DIR__ . '/' );
}

/** Sets up WordPress vars and included files. */
require_once ABSPATH . 'wp-settings.php';
