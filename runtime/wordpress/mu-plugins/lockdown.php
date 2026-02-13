<?php
/*
Plugin Name: RBAC Delta Tracker
Description: Tracks ALL content changes in user workspaces and sends them to FastAPI backend.
Version: 3.0
Author: Platform Engineering
*/

// Determine instance type from URL
$request_uri = $_SERVER['REQUEST_URI'] ?? '';
$parts = explode('/', trim($request_uri, '/'));
$GLOBALS['RBAC_INSTANCE_ID'] = 'LIVE';
$GLOBALS['RBAC_IS_USER_WORKSPACE'] = false;

if (isset($parts[0]) && !empty($parts[0])) {
    $first_part = $parts[0];
    
    if ($first_part === 'superadmin' || 
        strpos($first_part, 'user_') === 0 || 
        strpos($first_part, 'u-') === 0 ||
        (preg_match('/^[a-zA-Z0-9][a-zA-Z0-9_-]*$/', $first_part) && 
         !in_array($first_part, ['wp-admin', 'wp-content', 'wp-includes', 'wp-json', 'main-test', 'favicon.ico', 'robots.txt']))) {
        $GLOBALS['RBAC_INSTANCE_ID'] = $first_part;
        $GLOBALS['RBAC_IS_USER_WORKSPACE'] = true;
    }
}

// FastAPI backend URL - use Docker internal network
define('RBAC_FASTAPI_URL', 'http://backend:8000');

/**
 * Send delta to FastAPI backend
 */
function rbac_send_delta($data) {
    $url = RBAC_FASTAPI_URL . '/deltas/track';
    
    // Add instance ID
    $data['instance_id'] = $GLOBALS['RBAC_INSTANCE_ID'];
    
    // Log the delta locally first
    error_log("RBAC Delta: " . json_encode($data));
    
    $args = array(
        'headers' => array(
            'Content-Type' => 'application/json',
            'X-RBAC-Instance' => $GLOBALS['RBAC_INSTANCE_ID']
        ),
        'body' => json_encode($data),
        'timeout' => 10,
        'blocking' => true  // Make it blocking to capture errors
    );
    
    $response = wp_remote_post($url, $args);
    
    if (is_wp_error($response)) {
        error_log("RBAC Delta Error: " . $response->get_error_message());
    } else {
        $code = wp_remote_retrieve_response_code($response);
        $body = wp_remote_retrieve_body($response);
        error_log("RBAC Delta Response ($code): $body");
    }
}

/**
 * Get RBAC user ID from WordPress user
 */
function rbac_get_user_id($wp_user_id = null) {
    if (!$wp_user_id) {
        $wp_user_id = get_current_user_id();
    }
    
    // Try to get from user meta
    $rbac_id = get_user_meta($wp_user_id, 'rbac_user_id', true);
    if ($rbac_id) {
        return $rbac_id;
    }
    
    // Try to get from email
    $user = get_userdata($wp_user_id);
    if ($user && $user->user_email) {
        return 'wp_' . sanitize_title($user->user_email);
    }
    
    return 'wp_user_' . $wp_user_id;
}

/**
 * Track ALL post saves (published, draft, pending, etc.)
 */
add_action('wp_insert_post', function($post_id, $post, $update) {
    // Skip revisions
    if (wp_is_post_revision($post_id)) return;
    
    // Skip auto-drafts on creation (they're empty)
    if (!$update && $post->post_status === 'auto-draft') return;
    
    $author_id = rbac_get_user_id($post->post_author);
    $change_type = $update ? 'UPDATE' : 'CREATE';
    
    $delta = array(
        'entity_type' => strtoupper($post->post_type),
        'entity_id' => strval($post_id),
        'entity_title' => $post->post_title ?: '(Untitled)',
        'change_type' => $change_type,
        'author_user_id' => $author_id,
        'delta_id' => 'delta_' . uniqid() . '_' . time(),
        'new_content' => array(
            'status' => $post->post_status,
            'title' => $post->post_title,
            'modified' => $post->post_modified,
            'content_length' => strlen($post->post_content)
        ),
        'timestamp' => current_time('c')
    );
    
    // Store in post meta
    update_post_meta($post_id, '_rbac_last_delta', $delta['delta_id']);
    update_post_meta($post_id, '_rbac_last_author', $author_id);
    update_post_meta($post_id, '_rbac_last_change', current_time('c'));
    
    rbac_send_delta($delta);
}, 10, 3);

/**
 * Track post status changes
 */
add_action('transition_post_status', function($new_status, $old_status, $post) {
    if ($new_status === $old_status) return;
    if (wp_is_post_revision($post->ID)) return;
    
    $author_id = rbac_get_user_id();
    
    $delta = array(
        'entity_type' => strtoupper($post->post_type),
        'entity_id' => strval($post->ID),
        'entity_title' => $post->post_title ?: '(Untitled)',
        'change_type' => 'UPDATE',
        'author_user_id' => $author_id,
        'delta_id' => 'status_' . uniqid() . '_' . time(),
        'new_content' => array(
            'old_status' => $old_status,
            'new_status' => $new_status,
            'action' => 'STATUS_CHANGE'
        ),
        'timestamp' => current_time('c')
    );
    
    rbac_send_delta($delta);
}, 10, 3);

/**
 * Track post deletions
 */
add_action('before_delete_post', function($post_id) {
    $post = get_post($post_id);
    if (!$post || wp_is_post_revision($post_id)) return;
    
    $author_id = rbac_get_user_id();
    
    $delta = array(
        'entity_type' => strtoupper($post->post_type),
        'entity_id' => strval($post_id),
        'entity_title' => $post->post_title ?: '(Untitled)',
        'change_type' => 'DELETE',
        'author_user_id' => $author_id,
        'delta_id' => 'delete_' . uniqid() . '_' . time(),
        'new_content' => array(
            'action' => 'PERMANENT_DELETE'
        ),
        'timestamp' => current_time('c')
    );
    
    rbac_send_delta($delta);
});

/**
 * Track trash
 */
add_action('trashed_post', function($post_id) {
    $post = get_post($post_id);
    if (!$post) return;
    
    $author_id = rbac_get_user_id();
    
    $delta = array(
        'entity_type' => strtoupper($post->post_type),
        'entity_id' => strval($post_id),
        'entity_title' => $post->post_title ?: '(Untitled)',
        'change_type' => 'DELETE',
        'author_user_id' => $author_id,
        'delta_id' => 'trash_' . uniqid() . '_' . time(),
        'new_content' => array(
            'action' => 'TRASHED'
        ),
        'timestamp' => current_time('c')
    );
    
    rbac_send_delta($delta);
});

/**
 * Track media uploads
 */
add_action('add_attachment', function($post_id) {
    $post = get_post($post_id);
    if (!$post) return;
    
    $author_id = rbac_get_user_id();
    
    $delta = array(
        'entity_type' => 'MEDIA',
        'entity_id' => strval($post_id),
        'entity_title' => $post->post_title ?: 'Untitled Media',
        'change_type' => 'CREATE',
        'author_user_id' => $author_id,
        'delta_id' => 'media_' . uniqid() . '_' . time(),
        'new_content' => array(
            'mime_type' => $post->post_mime_type,
            'file' => get_attached_file($post_id)
        ),
        'timestamp' => current_time('c')
    );
    
    rbac_send_delta($delta);
});

/**
 * Track option changes
 */
add_action('updated_option', function($option, $old_value, $value) {
    // Only track important options
    $tracked_options = array(
        'blogname', 'blogdescription', 'siteurl', 'home',
        'permalink_structure', 'default_category', 'posts_per_page'
    );
    
    if (!in_array($option, $tracked_options)) return;
    
    $author_id = rbac_get_user_id();
    
    $delta = array(
        'entity_type' => 'OPTION',
        'entity_id' => $option,
        'entity_title' => $option,
        'change_type' => 'UPDATE',
        'author_user_id' => $author_id,
        'delta_id' => 'option_' . uniqid() . '_' . time(),
        'new_content' => array(
            'old_value' => is_scalar($old_value) ? $old_value : '[complex]',
            'new_value' => is_scalar($value) ? $value : '[complex]'
        ),
        'timestamp' => current_time('c')
    );
    
    rbac_send_delta($delta);
}, 10, 3);

/**
 * Track term/taxonomy changes
 */
add_action('created_term', function($term_id, $tt_id, $taxonomy) {
    $term = get_term($term_id);
    if (!$term || is_wp_error($term)) return;
    
    $author_id = rbac_get_user_id();
    
    $delta = array(
        'entity_type' => 'POST',  // Use POST type for terms
        'entity_id' => 'term_' . $term_id,
        'entity_title' => $term->name . " ($taxonomy)",
        'change_type' => 'CREATE',
        'author_user_id' => $author_id,
        'delta_id' => 'term_' . uniqid() . '_' . time(),
        'new_content' => array(
            'taxonomy' => $taxonomy,
            'term_name' => $term->name,
            'slug' => $term->slug
        ),
        'timestamp' => current_time('c')
    );
    
    rbac_send_delta($delta);
}, 10, 3);

/**
 * Track comment changes
 */
add_action('wp_insert_comment', function($comment_id, $comment) {
    $author_id = rbac_get_user_id();
    
    $delta = array(
        'entity_type' => 'POST',  // Use POST type for comments
        'entity_id' => 'comment_' . $comment_id,
        'entity_title' => 'Comment on Post #' . $comment->comment_post_ID,
        'change_type' => 'CREATE',
        'author_user_id' => $author_id,
        'delta_id' => 'comment_' . uniqid() . '_' . time(),
        'new_content' => array(
            'post_id' => $comment->comment_post_ID,
            'author' => $comment->comment_author,
            'content_length' => strlen($comment->comment_content)
        ),
        'timestamp' => current_time('c')
    );
    
    rbac_send_delta($delta);
}, 10, 2);

/**
 * Track meta changes on posts
 */
add_action('updated_post_meta', function($meta_id, $post_id, $meta_key, $meta_value) {
    // Skip internal meta
    if (strpos($meta_key, '_rbac') === 0) return;
    if (strpos($meta_key, '_edit') === 0) return;
    if (strpos($meta_key, '_wp') === 0) return;
    
    $post = get_post($post_id);
    if (!$post) return;
    
    $author_id = rbac_get_user_id();
    
    $delta = array(
        'entity_type' => strtoupper($post->post_type),
        'entity_id' => strval($post_id),
        'entity_title' => $post->post_title . " (meta: $meta_key)",
        'change_type' => 'UPDATE',
        'author_user_id' => $author_id,
        'delta_id' => 'meta_' . uniqid() . '_' . time(),
        'new_content' => array(
            'meta_key' => $meta_key,
            'action' => 'META_UPDATE'
        ),
        'timestamp' => current_time('c')
    );
    
    rbac_send_delta($delta);
}, 10, 4);

/**
 * Show delta info in admin
 */
add_action('admin_notices', function() {
    if (!$GLOBALS['RBAC_IS_USER_WORKSPACE']) return;
    
    echo '<div class="notice notice-info" style="border-left-color:#2196f3;background:#e3f2fd;">
        <p><strong>📝 RBAC Workspace</strong> - Instance: <code>' . esc_html($GLOBALS['RBAC_INSTANCE_ID']) . '</code> | 
        All changes are tracked and recorded. Every edit, save, and publish is logged with a unique delta ID.</p>
    </div>';
});

/**
 * Add delta column to posts list
 */
add_filter('manage_posts_columns', function($columns) {
    $columns['rbac_delta'] = 'Last Delta';
    return $columns;
});

add_action('manage_posts_custom_column', function($column, $post_id) {
    if ($column === 'rbac_delta') {
        $delta = get_post_meta($post_id, '_rbac_last_delta', true);
        $author = get_post_meta($post_id, '_rbac_last_author', true);
        $time = get_post_meta($post_id, '_rbac_last_change', true);
        
        if ($delta) {
            echo '<small style="font-family:monospace;font-size:10px;">';
            echo esc_html(substr($delta, 0, 18)) . '...<br>';
            echo 'By: ' . esc_html($author ?: 'unknown') . '<br>';
            echo $time ? date('M j H:i', strtotime($time)) : '';
            echo '</small>';
        } else {
            echo '<small style="color:#999;">No delta</small>';
        }
    }
}, 10, 2);

// Log that the plugin loaded
add_action('init', function() {
    if (defined('WP_DEBUG') && WP_DEBUG) {
        error_log("RBAC Delta Tracker loaded for instance: " . $GLOBALS['RBAC_INSTANCE_ID']);
    }
});
