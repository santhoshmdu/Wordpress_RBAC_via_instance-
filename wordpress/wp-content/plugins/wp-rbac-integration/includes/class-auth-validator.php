<?php
/**
 * Authentication Validator for RBAC Integration
 */

class WP_RBAC_Auth_Validator {
    private $api_client;
    
    public function __construct($api_client) {
        $this->api_client = $api_client;
        
        // Handle SSO token on init
        add_action('init', [$this, 'handle_sso_token']);
        
        // Filter user capabilities based on RBAC
        add_filter('user_has_cap', [$this, 'filter_user_capabilities'], 10, 4);
        
        // Filter admin menu based on RBAC privileges
        add_action('admin_menu', [$this, 'filter_admin_menu'], 999);
    }
    
    /**
     * Handle SSO token from React app
     */
    public function handle_sso_token() {
        // Check if RBAC integration is enabled
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return;
        }
        
        // Check for SSO token in URL
        if (!isset($_GET['rbac_sso'])) {
            return;
        }
        
        $sso_token = sanitize_text_field($_GET['rbac_sso']);
        
        // Validate token with FastAPI
        $response = $this->api_client->validate_sso_token($sso_token);
        
        if (is_wp_error($response) || !isset($response['valid']) || !$response['valid']) {
            wp_die('Invalid or expired SSO token. Please login again via the React admin panel.');
        }
        
        // Get or create WordPress user
        $wp_user = $this->get_or_create_wp_user([
            'email' => $response['email'],
            'display_name' => $response['display_name'],
            'user_id' => $response['user_id'],
            'privileges' => $response['privileges']
        ]);
        
        // Store RBAC privileges in user meta
        update_user_meta($wp_user->ID, 'rbac_privileges', $response['privileges']);
        update_user_meta($wp_user->ID, 'rbac_user_id', $response['user_id']);
        
        // Log the user in
        wp_set_current_user($wp_user->ID);
        wp_set_auth_cookie($wp_user->ID, true);
        
        // Redirect to wp-admin without the token in URL
        // Use the instance-specific admin URL
        $redirect_url = defined('WP_HOME') ? trailingslashit(WP_HOME) . 'wp-admin/' : admin_url();
        
        // Remove the rbac_sso param from current URL to prevent loops
        $clean_url = remove_query_arg('rbac_sso');
        if (strpos($clean_url, 'wp-admin') !== false) {
            $redirect_url = $clean_url;
        }
        
        wp_redirect($redirect_url);
        exit;
    }
    
    /**
     * Intercept WordPress login and validate against FastAPI
     */
    public function validate_login($user, $username, $password) {
        // Check if RBAC integration is enabled
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return $user;
        }
        
        // Skip validation for non-user objects (already authenticated)
        if ($user instanceof WP_User) {
            return $user;
        }
        
        // Skip if no username provided
        if (empty($username)) {
            return $user;
        }
        
        // Validate against FastAPI
        $response = $this->api_client->validate_credentials($username, $password);
        
        if (is_wp_error($response)) {
            return new WP_Error(
                'rbac_auth_failed',
                'Authentication failed: ' . $response->get_error_message()
            );
        }
        
        if (!isset($response['valid']) || !$response['valid']) {
            return new WP_Error(
                'rbac_auth_denied',
                $response['message'] ?? 'Authentication denied by RBAC system'
            );
        }
        
        // Get or create WordPress user
        $wp_user = $this->get_or_create_wp_user($response['user_data']);
        
        // Store RBAC token in session
        $this->store_rbac_token($wp_user->ID, $response['token']);
        
        // Store user privileges
        update_user_meta($wp_user->ID, 'rbac_privileges', $response['user_data']['privileges'] ?? []);
        
        return $wp_user;
    }
    
    private function get_or_create_wp_user($user_data) {
        $wp_user = get_user_by('email', $user_data['email']);
        
        if (!$wp_user) {
            // Create WP user if doesn't exist
            $user_id = wp_create_user(
                $user_data['email'],
                wp_generate_password(24, true, true), // Random password - auth via RBAC
                $user_data['email']
            );
            
            if (is_wp_error($user_id)) {
                wp_die('Failed to create WordPress user: ' . $user_id->get_error_message());
            }
            
            // Determine WordPress role based on RBAC privileges
            $wp_role = WP_RBAC_Capability_Mapper::get_wp_role_from_privileges($user_data['privileges'] ?? []);
            
            wp_update_user([
                'ID' => $user_id,
                'display_name' => $user_data['display_name'],
                'role' => $wp_role
            ]);
            
            $wp_user = get_user_by('ID', $user_id);
        } else {
            // Update existing user's role based on current RBAC privileges
            $wp_role = WP_RBAC_Capability_Mapper::get_wp_role_from_privileges($user_data['privileges'] ?? []);
            wp_update_user([
                'ID' => $wp_user->ID,
                'display_name' => $user_data['display_name'],
                'role' => $wp_role
            ]);
        }
        
        return $wp_user;
    }
    
    /**
     * Filter user capabilities based on RBAC privileges
     */
    public function filter_user_capabilities($allcaps, $caps, $args, $user) {
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return $allcaps;
        }
        
        // Get RBAC privileges from user meta
        $rbac_privileges = get_user_meta($user->ID, 'rbac_privileges', true);
        
        if (empty($rbac_privileges) || !is_array($rbac_privileges)) {
            return $allcaps;
        }
        
        // Get capabilities from RBAC privileges
        $rbac_caps = WP_RBAC_Capability_Mapper::privileges_to_capabilities($rbac_privileges);
        
        // Merge with existing (RBAC takes precedence)
        return array_merge($allcaps, $rbac_caps);
    }
    
    /**
     * Filter admin menu based on RBAC privileges
     */
    public function filter_admin_menu() {
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return;
        }
        
        $user_id = get_current_user_id();
        if (!$user_id) {
            return;
        }
        
        $rbac_privileges = get_user_meta($user_id, 'rbac_privileges', true);
        
        if (empty($rbac_privileges) || !is_array($rbac_privileges)) {
            return;
        }
        
        WP_RBAC_Capability_Mapper::filter_admin_menu($rbac_privileges);
    }
    
    private function store_rbac_token($user_id, $token) {
        update_user_meta($user_id, '_rbac_token', $token);
        update_user_meta($user_id, '_rbac_token_expires', time() + 3600);
    }
    
    public function on_login_success($user_login, $user) {
        // Log successful login to FastAPI audit system
        $token = get_user_meta($user->ID, '_rbac_token', true);
        $this->api_client->log_audit_event('WP_LOGIN_SUCCESS', $user->user_email, $token);
    }
}

