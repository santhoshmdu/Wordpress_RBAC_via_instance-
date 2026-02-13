<?php
/**
 * Admin Redirect for RBAC Integration
 */

class WP_RBAC_Admin_Redirect {
    
    public function __construct() {
        // Redirect login page immediately (before WordPress processes it)
        add_action('login_init', [$this, 'redirect_login_page']);
    }
    
    /**
     * Redirect WordPress login page to React SPA login
     */
    public function redirect_login_page() {
        // Check if RBAC integration is enabled
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return;
        }
        
        // Skip logout requests - let WordPress handle them
        if (isset($_GET['action']) && $_GET['action'] === 'logout') {
            return;
        }
        
        // Skip password reset requests for now
        if (isset($_GET['action']) && in_array($_GET['action'], ['lostpassword', 'rp', 'resetpass'])) {
            return;
        }
        
        // Redirect to React login
        $react_url = get_option('wp_rbac_react_url', 'http://localhost:5173');
        $redirect_url = $react_url . '/login';
        
        // Pass redirect_to if present
        if (isset($_GET['redirect_to'])) {
            $redirect_url = add_query_arg('redirect_to', urlencode($_GET['redirect_to']), $redirect_url);
        }
        
        wp_redirect($redirect_url);
        exit;
    }
    
    /**
     * Redirect WordPress admin to React SPA
     */
    public function redirect_to_react_app() {
        // Check if RBAC integration is enabled
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return;
        }
        
        // IMPORTANT: Skip if SSO token is present (user coming from React)
        if (isset($_GET['rbac_sso'])) {
            return;
        }
        
        // Skip if user was authenticated via RBAC SSO (has rbac_privileges meta)
        $user_id = get_current_user_id();
        if ($user_id) {
            $rbac_privileges = get_user_meta($user_id, 'rbac_privileges', true);
            if (!empty($rbac_privileges)) {
                return; // User authenticated via RBAC, let them stay in WP
            }
        }
        
        // Skip AJAX requests
        if (wp_doing_ajax()) {
            return;
        }
        
        // Skip REST API requests
        if (defined('REST_REQUEST') && REST_REQUEST) {
            return;
        }
        
        // Skip if on plugin settings page
        if (isset($_GET['page']) && $_GET['page'] === 'wp-rbac-integration') {
            return;
        }
        
        // Skip cron requests
        if (defined('DOING_CRON') && DOING_CRON) {
            return;
        }
        
        // Get React app URL
        $react_url = get_option('wp_rbac_react_url', 'http://localhost:5173');
        
        // Only redirect NON-RBAC users who try to access wp-admin directly
        $user = wp_get_current_user();
        if ($user && $user->ID > 0) {
            // User is logged in but not via RBAC - redirect to React
            wp_redirect($react_url . '/dashboard');
            exit;
        }
    }
    
    /**
     * Override WordPress login URL to point to React app
     */
    public function override_login_url($login_url, $redirect, $force_reauth) {
        // Check if RBAC integration is enabled
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return $login_url;
        }
        
        $react_url = get_option('wp_rbac_react_url', 'http://localhost:5173');
        
        $new_login_url = $react_url . '/login';
        
        if (!empty($redirect)) {
            $new_login_url = add_query_arg('redirect_to', urlencode($redirect), $new_login_url);
        }
        
        if ($force_reauth) {
            $new_login_url = add_query_arg('reauth', '1', $new_login_url);
        }
        
        return $new_login_url;
    }
}

