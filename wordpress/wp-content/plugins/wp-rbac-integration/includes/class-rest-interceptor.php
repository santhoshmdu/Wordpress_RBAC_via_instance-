<?php
/**
 * REST API Interceptor for RBAC Integration
 */

class WP_RBAC_REST_Interceptor {
    private $api_client;
    
    public function __construct($api_client) {
        $this->api_client = $api_client;
    }
    
    /**
     * Validate REST API requests against RBAC
     */
    public function validate_rest_request($result) {
        // Check if RBAC integration is enabled
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return $result;
        }
        
        // Skip if already an error
        if (is_wp_error($result)) {
            return $result;
        }
        
        // Get current user
        $user = wp_get_current_user();
        
        // If user is logged in via WordPress (including SSO), allow access
        if ($user && $user->exists()) {
            // User is authenticated via WordPress cookie (SSO creates this)
            // Check if they have RBAC privileges stored
            $rbac_privileges = get_user_meta($user->ID, 'rbac_privileges', true);
            
            if (!empty($rbac_privileges)) {
                // User authenticated via RBAC SSO - allow REST API access
                return $result;
            }
            
            // Regular WordPress user - also allow (for compatibility)
            return $result;
        }
        
        // No WordPress session - check for JWT token in Authorization header
        $token = $this->extract_jwt_token();
        if ($token) {
            return $this->validate_jwt_token($token);
        }
        
        // No authentication at all - let WordPress default behavior handle it
        return $result;
    }
    
    /**
     * Enforce RBAC on specific REST endpoints
     */
    public function enforce_rbac($result, $server, $request) {
        // Check if RBAC integration is enabled
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return $result;
        }
        
        // Skip if already an error
        if (is_wp_error($result)) {
            return $result;
        }
        
        $route = $request->get_route();
        $method = $request->get_method();
        
        // Get current user
        $user = wp_get_current_user();
        if (!$user || !$user->exists()) {
            return $result; // Let WordPress handle unauthenticated requests
        }
        
        // Get RBAC privileges from user meta
        $privileges = get_user_meta($user->ID, 'rbac_privileges', true);
        
        // If no RBAC privileges stored, user is a regular WP user or managed by default WP roles - allow
        if (empty($privileges) || !is_array($privileges)) {
            return $result;
        }

        // SUPER ADMIN BYPASS: If user is Super Admin, allow all REST operations
        // (CMS Lockdown will still block writes if it runs after this)
        if (WP_RBAC_Capability_Mapper::is_super_admin($privileges)) {
            return $result;
        }
        
        // Allow internal WordPress routes without privilege check
        // These are needed for the block editor, admin, etc.
        $allowed_routes = [
            '/wp/v2/users/me',
            '/wp/v2/types',
            '/wp/v2/taxonomies',
            '/wp/v2/statuses',
            '/wp/v2/block-types',
            '/wp/v2/templates',
            '/wp/v2/template-parts',
            '/wp/v2/navigation',
            '/wp/v2/menu-items',
            '/wp/v2/menus',
            '/wp/v2/menu-locations',
            '/wp/v2/block-patterns',
            '/wp/v2/global-styles',
            '/wp/v2/block-directory',
            '/wp/v2/themes',
            '/wp/v2/plugins',
            '/wp/v2/font-families',
            '/wp/v2/font-collections',
            '/wp-block-editor',
        ];
        
        // Check if route is in allowed list (internal WordPress routes)
        foreach ($allowed_routes as $allowed) {
            if (strpos($route, $allowed) !== false) {
                return $result; // Allow without privilege check
            }
        }

        // Map WP REST routes to RBAC privileges
        // Aligned with backend/app/services/init_service.py
        $privilege_map = [
            '/wp/v2/posts' => [
                'GET' => 'CONTENT_READ',
                'POST' => 'CONTENT_CREATE',
                'PUT' => 'CONTENT_EDIT',
                'PATCH' => 'CONTENT_EDIT',
                'DELETE' => 'CONTENT_DELETE'
            ],
            '/wp/v2/pages' => [
                'GET' => 'CONTENT_READ',
                'POST' => 'CONTENT_CREATE',
                'PUT' => 'CONTENT_EDIT',
                'PATCH' => 'CONTENT_EDIT',
                'DELETE' => 'CONTENT_DELETE'
            ],
            '/wp/v2/media' => [
                'GET' => 'CONTENT_READ',
                'POST' => 'MEDIA_UPLOAD',
                'DELETE' => 'CONTENT_DELETE'
            ],
            '/wp/v2/categories' => [
                'GET' => 'CONTENT_READ',
                'POST' => 'CONTENT_EDIT',
                'DELETE' => 'CONTENT_DELETE'
            ],
            '/wp/v2/tags' => [
                'GET' => 'CONTENT_READ',
                'POST' => 'CONTENT_EDIT',
                'DELETE' => 'CONTENT_DELETE'
            ],
            '/wp/v2/users' => [
                'GET' => 'USER_READ',
                'POST' => 'USER_CREATE',
                'PUT' => 'USER_EDIT',
                'PATCH' => 'USER_EDIT',
                'DELETE' => 'USER_DELETE'
            ],
            '/wp/v2/comments' => [
                'GET' => 'CONTENT_READ',
                'POST' => 'COMMENT_MODERATE',
                'DELETE' => 'CONTENT_DELETE'
            ],
            '/wp/v2/plugins' => [
                'GET' => 'SETTINGS_READ',
                'POST' => 'PLUGIN_INSTALL',
                'DELETE' => 'SETTINGS_EDIT'
            ],
            '/wp/v2/themes' => [
                'GET' => 'SETTINGS_READ',
                'POST' => 'SETTINGS_EDIT'
            ],
            '/wp/v2/settings' => [
                'GET' => 'SETTINGS_READ',
                'POST' => 'SETTINGS_EDIT',
                'PATCH' => 'SETTINGS_EDIT'
            ]
        ];
        
        // Find matching privilege
        $required_privilege = null;
        foreach ($privilege_map as $pattern => $methods) {
            if (strpos($route, $pattern) === 0 && isset($methods[$method])) {
                $required_privilege = $methods[$method];
                break;
            }
        }
        
        // If a privilege is required, check it
        if ($required_privilege) {
            if (!in_array($required_privilege, $privileges)) {
                return new WP_Error(
                    'rbac_insufficient_privileges',
                    "Insufficient privileges: {$required_privilege} required",
                    ['status' => 403]
                );
            }
        }
        
        return $result;
    }
    
    private function extract_jwt_token() {
        $auth_header = $_SERVER['HTTP_AUTHORIZATION'] ?? '';
        if (preg_match('/Bearer\s+(.+)/', $auth_header, $matches)) {
            return $matches[1];
        }
        return null;
    }
    
    private function validate_jwt_token($token) {
        $validation = $this->api_client->validate_jwt($token);
        
        if (!isset($validation['valid']) || !$validation['valid']) {
            return new WP_Error(
                'rbac_invalid_token',
                'Invalid JWT token',
                ['status' => 401]
            );
        }
        
        return true;
    }
}

