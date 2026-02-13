<?php
/*
Plugin Name: RBAC SSO Integration
Description: Single Sign-On integration with RBAC FastAPI backend. Handles automatic login via SSO tokens.
Version: 1.0
Author: Platform Engineering
*/

// Don't run on AJAX or REST API requests during init
if (defined('DOING_AJAX') && DOING_AJAX) return;

/**
 * Handle SSO login via rbac_sso token parameter
 */
add_action('init', function() {
    // Check for SSO token in URL
    if (!isset($_GET['rbac_sso']) || empty($_GET['rbac_sso'])) {
        return;
    }
    
    $sso_token = sanitize_text_field($_GET['rbac_sso']);
    
    // Validate token with FastAPI backend
    $response = wp_remote_post('http://backend:8000/auth/wp-sso-validate', array(
        'headers' => array(
            'Content-Type' => 'application/json',
            'Authorization' => 'Bearer ' . $sso_token
        ),
        'body' => json_encode(array('token' => $sso_token)),
        'timeout' => 10
    ));
    
    if (is_wp_error($response)) {
        error_log("RBAC SSO Error: " . $response->get_error_message());
        wp_die('SSO authentication failed. Please try again.');
        return;
    }
    
    $body = json_decode(wp_remote_retrieve_body($response), true);
    $status_code = wp_remote_retrieve_response_code($response);
    
    if ($status_code !== 200 || !isset($body['valid']) || !$body['valid']) {
        error_log("RBAC SSO Invalid: " . print_r($body, true));
        wp_die('Invalid SSO token. Please log in again through the admin portal.');
        return;
    }
    
    // Token is valid - get user info
    $user_email = $body['user']['email'] ?? null;
    $user_id = $body['user']['id'] ?? null;
    $display_name = $body['user']['display_name'] ?? $user_email;
    $privileges = $body['user']['privileges'] ?? array();
    
    if (!$user_email) {
        wp_die('SSO token missing user email.');
        return;
    }
    
    // Find or create WordPress user
    $wp_user = get_user_by('email', $user_email);
    
    if (!$wp_user) {
        // Create new WordPress user
        $username = sanitize_user(str_replace('@', '_', $user_email));
        $random_password = wp_generate_password(24);
        
        $wp_user_id = wp_create_user($username, $random_password, $user_email);
        
        if (is_wp_error($wp_user_id)) {
            error_log("Failed to create WP user: " . $wp_user_id->get_error_message());
            wp_die('Failed to create user account.');
            return;
        }
        
        $wp_user = get_user_by('id', $wp_user_id);
        
        // Update display name
        wp_update_user(array(
            'ID' => $wp_user_id,
            'display_name' => $display_name,
            'first_name' => explode(' ', $display_name)[0] ?? ''
        ));
    }
    
    // Store RBAC user ID and privileges in user meta
    update_user_meta($wp_user->ID, 'rbac_user_id', $user_id);
    update_user_meta($wp_user->ID, 'rbac_privileges', json_encode($privileges));
    update_user_meta($wp_user->ID, 'rbac_last_sso', current_time('mysql'));
    
    // Set WordPress role based on RBAC privileges
    $wp_role = 'subscriber';
    
    if (in_array('ELEVATED_ADMIN', $privileges)) {
        $wp_role = 'administrator';
    } elseif (in_array('CONTENT_PUBLISH', $privileges) || in_array('POST_PUBLISH', $privileges)) {
        $wp_role = 'editor';
    } elseif (in_array('POST_EDIT', $privileges) || in_array('POST_CREATE', $privileges)) {
        $wp_role = 'author';
    } elseif (in_array('POST_EDIT_OWN', $privileges)) {
        $wp_role = 'contributor';
    }
    
    $wp_user->set_role($wp_role);
    
    // Log the user in
    wp_set_current_user($wp_user->ID);
    wp_set_auth_cookie($wp_user->ID, true);
    
    // Redirect to admin without the SSO token in URL
    $redirect_url = remove_query_arg('rbac_sso');
    
    // If we're at the root, go to admin
    if (strpos($redirect_url, 'wp-admin') === false) {
        $redirect_url = admin_url();
    }
    
    wp_safe_redirect($redirect_url);
    exit;
}, 1);

/**
 * Add RBAC info to user profile
 */
add_action('show_user_profile', 'rbac_show_user_rbac_info');
add_action('edit_user_profile', 'rbac_show_user_rbac_info');

function rbac_show_user_rbac_info($user) {
    $rbac_id = get_user_meta($user->ID, 'rbac_user_id', true);
    $privileges = get_user_meta($user->ID, 'rbac_privileges', true);
    $last_sso = get_user_meta($user->ID, 'rbac_last_sso', true);
    
    if (!$rbac_id) return;
    
    ?>
    <h3>RBAC Integration</h3>
    <table class="form-table">
        <tr>
            <th>RBAC User ID</th>
            <td><code><?php echo esc_html($rbac_id); ?></code></td>
        </tr>
        <tr>
            <th>Last SSO Login</th>
            <td><?php echo $last_sso ? esc_html($last_sso) : 'Never'; ?></td>
        </tr>
        <tr>
            <th>RBAC Privileges</th>
            <td>
                <?php 
                $privs = json_decode($privileges, true) ?: array();
                if ($privs) {
                    echo '<ul style="margin:0;padding-left:20px;">';
                    foreach ($privs as $priv) {
                        echo '<li><code>' . esc_html($priv) . '</code></li>';
                    }
                    echo '</ul>';
                } else {
                    echo '<em>None</em>';
                }
                ?>
            </td>
        </tr>
    </table>
    <?php
}

/**
 * Disable password reset for SSO users
 */
add_filter('allow_password_reset', function($allow, $user_id) {
    $rbac_id = get_user_meta($user_id, 'rbac_user_id', true);
    if ($rbac_id) {
        return false; // SSO users can't reset WP password
    }
    return $allow;
}, 10, 2);

/**
 * Add logout redirect to React app
 */
add_action('wp_logout', function() {
    $react_url = get_option('wp_rbac_react_url', 'http://localhost:5173');
    wp_redirect($react_url . '/login?logged_out=1');
    exit;
});
