<?php
/**
 * FastAPI Client for RBAC Integration
 */

class WP_RBAC_API_Client {
    private $base_url;
    private $api_key;
    
    public function __construct() {
        $this->base_url = get_option('wp_rbac_fastapi_url', 'http://localhost:8000');
        $this->api_key = get_option('wp_rbac_api_key', '');
    }
    
    /**
     * Test connection to FastAPI
     */
    public function test_connection() {
        $response = wp_remote_get($this->base_url . '/', [
            'timeout' => 10
        ]);
        
        if (is_wp_error($response)) {
            return ['success' => false, 'error' => $response->get_error_message()];
        }
        
        $status_code = wp_remote_retrieve_response_code($response);
        if ($status_code === 200) {
            return ['success' => true];
        }
        
        return ['success' => false, 'error' => 'Unexpected status code: ' . $status_code];
    }
    
    /**
     * Validate user credentials against FastAPI
     */
    public function validate_credentials($email, $password) {
        $response = wp_remote_post($this->base_url . '/auth/wp-validate', [
            'headers' => [
                'Content-Type' => 'application/json',
                'X-API-Key' => $this->api_key
            ],
            'body' => json_encode([
                'email' => $email,
                'password' => $password
            ]),
            'timeout' => 10
        ]);
        
        if (is_wp_error($response)) {
            return $response;
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        $status_code = wp_remote_retrieve_response_code($response);
        
        if ($status_code !== 200) {
            return new WP_Error(
                'api_error',
                $body['detail'] ?? 'Authentication API error',
                ['status' => $status_code]
            );
        }
        
        return $body;
    }
    
    /**
     * Check if user has specific privilege
     */
    public function check_privilege($token, $privilege) {
        $response = wp_remote_post($this->base_url . '/auth/check-privilege', [
            'headers' => [
                'Content-Type' => 'application/json',
                'Authorization' => 'Bearer ' . $token,
                'X-API-Key' => $this->api_key
            ],
            'body' => json_encode([
                'privilege' => $privilege
            ]),
            'timeout' => 5
        ]);
        
        if (is_wp_error($response)) {
            error_log('RBAC privilege check failed: ' . $response->get_error_message());
            return false;
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        return $body['has_privilege'] ?? false;
    }
    
    /**
     * Validate JWT token
     */
    public function validate_jwt($token) {
        $response = wp_remote_post($this->base_url . '/auth/validate-token', [
            'headers' => [
                'Content-Type' => 'application/json',
                'Authorization' => 'Bearer ' . $token,
                'X-API-Key' => $this->api_key
            ],
            'timeout' => 5
        ]);
        
        if (is_wp_error($response)) {
            return ['valid' => false, 'error' => $response->get_error_message()];
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        return $body;
    }
    
    /**
     * Log audit event
     */
    public function log_audit_event($event_type, $actor_email, $token = null) {
        $headers = [
            'Content-Type' => 'application/json',
            'X-API-Key' => $this->api_key
        ];
        
        if ($token) {
            $headers['Authorization'] = 'Bearer ' . $token;
        }
        
        wp_remote_post($this->base_url . '/audit/', [
            'headers' => $headers,
            'body' => json_encode([
                'event_type' => $event_type,
                'metadata_info' => [
                    'source' => 'wordpress',
                    'actor_email' => $actor_email,
                    'ip_address' => $_SERVER['REMOTE_ADDR'] ?? null
                ]
            ]),
            'blocking' => false
        ]);
    }
    
    /**
     * Validate SSO token for WordPress authentication
     */
    public function validate_sso_token($token) {
        $response = wp_remote_post($this->base_url . '/auth/wp-sso-validate', [
            'headers' => [
                'Content-Type' => 'application/json',
                'X-API-Key' => $this->api_key
            ],
            'body' => json_encode([
                'token' => $token
            ]),
            'timeout' => 10
        ]);
        
        if (is_wp_error($response)) {
            error_log('RBAC SSO validation failed: ' . $response->get_error_message());
            return $response;
        }
        
        $status_code = wp_remote_retrieve_response_code($response);
        $body = json_decode(wp_remote_retrieve_body($response), true);
        
        if ($status_code !== 200) {
            return new WP_Error(
                'sso_invalid',
                $body['detail'] ?? 'SSO token validation failed',
                ['status' => $status_code]
            );
        }
        
        return $body;
    }
    /**
     * Sync content back to Git via FastAPI
     */
    public function sync_back_to_git($post_id, $title, $content, $token) {
        $response = wp_remote_post($this->base_url . '/git-content/sync-back', [
            'headers' => [
                'Content-Type' => 'application/json',
                'Authorization' => 'Bearer ' . $token,
                'X-API-Key' => $this->api_key
            ],
            'body' => json_encode([
                'wp_post_id' => $post_id,
                'title' => $title,
                'content' => $content
            ]),
            'timeout' => 15
        ]);
        
        if (is_wp_error($response)) {
            return ['success' => false, 'error' => $response->get_error_message()];
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        $status_code = wp_remote_retrieve_response_code($response);
        
        if ($status_code !== 200) {
            return ['success' => false, 'error' => $body['detail'] ?? 'Sync-back API error'];
        }
        
        return ['success' => true, 'commit' => $body['commit']];
    }
}

