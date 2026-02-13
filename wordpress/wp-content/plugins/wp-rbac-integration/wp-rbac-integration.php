<?php
/**
 * Plugin Name: WP RBAC Integration
 * Description: Integrates WordPress with FastAPI RBAC system for centralized authentication and authorization
 * Version: 1.0.0
 * Author: RBAC Team
 * License: GPL v2 or later
 */

defined('ABSPATH') or die('No direct access allowed');

// Define plugin constants
define('WP_RBAC_VERSION', '1.0.0');
define('WP_RBAC_PLUGIN_DIR', plugin_dir_path(__FILE__));
define('WP_RBAC_PLUGIN_URL', plugin_dir_url(__FILE__));

// Load dependencies
require_once WP_RBAC_PLUGIN_DIR . 'includes/class-api-client.php';
require_once WP_RBAC_PLUGIN_DIR . 'includes/class-capability-mapper.php';
require_once WP_RBAC_PLUGIN_DIR . 'includes/class-auth-validator.php';
require_once WP_RBAC_PLUGIN_DIR . 'includes/class-rest-interceptor.php';
require_once WP_RBAC_PLUGIN_DIR . 'includes/class-admin-redirect.php';
require_once WP_RBAC_PLUGIN_DIR . 'includes/class-content-lock.php';

/**
 * Main Plugin Class
 */
class WP_RBAC_Integration {
    private $api_client;
    private $auth_validator;
    private $rest_interceptor;
    private $admin_redirect;
    
    public function __construct() {
        $this->api_client = new WP_RBAC_API_Client();
        $this->auth_validator = new WP_RBAC_Auth_Validator($this->api_client);
        $this->rest_interceptor = new WP_RBAC_REST_Interceptor($this->api_client);
        $this->admin_redirect = new WP_RBAC_Admin_Redirect();
        
        $this->init_hooks();
    }
    
    private function init_hooks() {
        // Authentication hooks
        add_filter('authenticate', [$this->auth_validator, 'validate_login'], 30, 3);
        add_action('wp_login', [$this->auth_validator, 'on_login_success'], 10, 2);
        
        // REST API hooks
        add_filter('rest_authentication_errors', [$this->rest_interceptor, 'validate_rest_request']);
        add_filter('rest_pre_dispatch', [$this->rest_interceptor, 'enforce_rbac'], 10, 3);
        
        // Admin redirect hooks
        add_action('admin_init', [$this->admin_redirect, 'redirect_to_react_app']);
        add_filter('login_url', [$this->admin_redirect, 'override_login_url'], 10, 3);
        
        // Settings page
        if (is_admin()) {
            add_action('admin_menu', [$this, 'add_settings_page']);
            add_action('admin_init', [$this, 'register_settings']);
        }
        
        // AJAX handler for connection test
        add_action('wp_ajax_wp_rbac_test_connection', [$this, 'ajax_test_connection']);
    }
    
    public function add_settings_page() {
        add_options_page(
            'RBAC Integration Settings',
            'RBAC Integration',
            'manage_options',
            'wp-rbac-integration',
            [$this, 'render_settings_page']
        );
    }
    
    public function register_settings() {
        register_setting('wp_rbac_settings', 'wp_rbac_fastapi_url');
        register_setting('wp_rbac_settings', 'wp_rbac_react_url');
        register_setting('wp_rbac_settings', 'wp_rbac_api_key');
        register_setting('wp_rbac_settings', 'wp_rbac_enabled');
    }
    
    public function render_settings_page() {
        require_once WP_RBAC_PLUGIN_DIR . 'admin/settings-page.php';
    }
    
    public function ajax_test_connection() {
        check_ajax_referer('wp_rbac_nonce', 'nonce');
        
        if (!current_user_can('manage_options')) {
            wp_send_json_error('Unauthorized');
        }
        
        $result = $this->api_client->test_connection();
        
        if ($result['success']) {
            wp_send_json_success('Connection successful');
        } else {
            wp_send_json_error($result['error']);
        }
    }
}

// Initialize plugin
function wp_rbac_integration_init() {
    global $wp_rbac_integration;
    $wp_rbac_integration = new WP_RBAC_Integration();
}
add_action('plugins_loaded', 'wp_rbac_integration_init');

// Activation hook
register_activation_hook(__FILE__, 'wp_rbac_integration_activate');
function wp_rbac_integration_activate() {
    add_option('wp_rbac_fastapi_url', 'http://backend:8000');
    add_option('wp_rbac_react_url', 'http://localhost:5173');
    add_option('wp_rbac_api_key', '');
    add_option('wp_rbac_enabled', '0');
}

// Deactivation hook
register_deactivation_hook(__FILE__, 'wp_rbac_integration_deactivate');
function wp_rbac_integration_deactivate() {
    // Cleanup if needed
}
