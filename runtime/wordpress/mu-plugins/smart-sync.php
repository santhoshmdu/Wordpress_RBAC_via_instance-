<?php
/*
Plugin Name: RBAC Smart Sync Notifications
Description: Notifies user workspaces when main instance has updates, tracks sync status, preserves user changes.
Version: 2.0
Author: Platform Engineering
*/

// Determine instance type
$request_uri = $_SERVER['REQUEST_URI'] ?? '';
$parts = explode('/', trim($request_uri, '/'));
$GLOBALS['RBAC_INSTANCE_ID'] = 'LIVE';
$GLOBALS['RBAC_IS_USER_WORKSPACE'] = false;
$GLOBALS['RBAC_IS_MAIN'] = true;

if (isset($parts[0]) && !empty($parts[0])) {
    $first_part = $parts[0];
    
    if ($first_part === 'superadmin' || 
        strpos($first_part, 'user_') === 0 || 
        strpos($first_part, 'u-') === 0 ||
        $first_part === 'main-test' ||
        (preg_match('/^[a-zA-Z0-9][a-zA-Z0-9_-]*$/', $first_part) && 
         !in_array($first_part, ['wp-admin', 'wp-content', 'wp-includes', 'wp-json', 'favicon.ico', 'robots.txt']))) {
        $GLOBALS['RBAC_INSTANCE_ID'] = $first_part;
        $GLOBALS['RBAC_IS_USER_WORKSPACE'] = true;
        $GLOBALS['RBAC_IS_MAIN'] = false;
    }
}

// Constants
if (!defined('RBAC_FASTAPI_URL')) {
    define('RBAC_FASTAPI_URL', 'http://backend:8000');
}
define('RBAC_SYNC_TABLE', 'wp_rbac_sync_status');

/**
 * Create sync status table on activation
 */
add_action('init', function() {
    global $wpdb;
    
    $table_name = $wpdb->prefix . 'rbac_sync_status';
    
    if ($wpdb->get_var("SHOW TABLES LIKE '$table_name'") != $table_name) {
        $charset_collate = $wpdb->get_charset_collate();
        
        $sql = "CREATE TABLE $table_name (
            id INT AUTO_INCREMENT PRIMARY KEY,
            post_id BIGINT NOT NULL,
            main_version VARCHAR(50),
            local_version VARCHAR(50),
            is_modified_locally TINYINT(1) DEFAULT 0,
            last_sync_from_main DATETIME,
            last_local_change DATETIME,
            sync_status ENUM('SYNCED', 'MAIN_AHEAD', 'LOCAL_AHEAD', 'CONFLICT') DEFAULT 'SYNCED',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY idx_post (post_id)
        ) $charset_collate;";
        
        require_once(ABSPATH . 'wp-admin/includes/upgrade.php');
        dbDelta($sql);
    }
});

/**
 * Track when a post is modified locally in user workspace
 */
if ($GLOBALS['RBAC_IS_USER_WORKSPACE']) {
    add_action('save_post', function($post_id, $post, $update) {
        global $wpdb;
        
        if (wp_is_post_revision($post_id)) return;
        if ($post->post_status === 'auto-draft') return;
        
        $table = $wpdb->prefix . 'rbac_sync_status';
        
        // Check if record exists
        $existing = $wpdb->get_row($wpdb->prepare(
            "SELECT * FROM $table WHERE post_id = %d",
            $post_id
        ));
        
        $local_version = md5($post->post_content . $post->post_title . $post->post_modified);
        
        if ($existing) {
            // Update existing - mark as locally modified
            $new_status = 'LOCAL_AHEAD';
            if ($existing->main_version && $existing->main_version !== $local_version) {
                // Check if main has also changed
                if ($existing->sync_status === 'MAIN_AHEAD') {
                    $new_status = 'CONFLICT';
                }
            }
            
            $wpdb->update($table, array(
                'local_version' => $local_version,
                'is_modified_locally' => 1,
                'last_local_change' => current_time('mysql'),
                'sync_status' => $new_status
            ), array('post_id' => $post_id));
        } else {
            // Insert new
            $wpdb->insert($table, array(
                'post_id' => $post_id,
                'local_version' => $local_version,
                'is_modified_locally' => 1,
                'last_local_change' => current_time('mysql'),
                'sync_status' => 'LOCAL_AHEAD'
            ));
        }
    }, 10, 3);
}

/**
 * When main instance saves a post, notify all user instances
 */
if ($GLOBALS['RBAC_IS_MAIN']) {
    add_action('save_post', function($post_id, $post, $update) {
        if (wp_is_post_revision($post_id)) return;
        if ($post->post_status !== 'publish') return;
        
        // Calculate version hash
        $version = md5($post->post_content . $post->post_title . $post->post_modified);
        
        // Send notification to backend
        wp_remote_post(RBAC_FASTAPI_URL . '/sync/main-updated', array(
            'headers' => array('Content-Type' => 'application/json'),
            'body' => json_encode(array(
                'post_id' => $post_id,
                'post_title' => $post->post_title,
                'version' => $version,
                'modified_at' => $post->post_modified
            )),
            'timeout' => 5,
            'blocking' => false
        ));
    }, 20, 3);
    
    /**
     * Add Sync Admin Page for Main Instance
     */
    add_action('admin_menu', function() {
        add_management_page(
            'Sync to Workspaces',
            '🔄 Sync to All',
            'manage_options',
            'rbac-main-sync',
            'rbac_render_main_sync_page'
        );
    });
    
    /**
     * Add admin bar button for quick sync
     */
    add_action('admin_bar_menu', function($wp_admin_bar) {
        if (!current_user_can('manage_options')) return;
        
        $wp_admin_bar->add_node(array(
            'id' => 'rbac-sync-all',
            'title' => '🔄 Sync to All Workspaces',
            'href' => admin_url('tools.php?page=rbac-main-sync'),
            'meta' => array(
                'title' => 'Push content to all user workspaces'
            )
        ));
    }, 100);
}

/**
 * Main Sync Page - Push content to all workspaces
 */
function rbac_render_main_sync_page() {
    $message = '';
    
    // Handle sync all action
    if (isset($_POST['rbac_sync_all']) && wp_verify_nonce($_POST['_wpnonce'], 'rbac_sync_all')) {
        // Call FastAPI to sync all content
        $response = wp_remote_post(RBAC_FASTAPI_URL . '/sync/push-to-all', array(
            'headers' => array('Content-Type' => 'application/json'),
            'body' => json_encode(array('force' => true)),
            'timeout' => 60
        ));
        
        if (is_wp_error($response)) {
            $message = '<div class="notice notice-error"><p>Sync failed: ' . esc_html($response->get_error_message()) . '</p></div>';
        } else {
            $body = json_decode(wp_remote_retrieve_body($response), true);
            $message = '<div class="notice notice-success"><p>✅ Sync completed: ' . esc_html($body['message'] ?? 'Content pushed to all workspaces') . '</p></div>';
        }
    }
    
    // Handle sync single post
    if (isset($_POST['rbac_sync_post']) && wp_verify_nonce($_POST['_wpnonce'], 'rbac_sync_post')) {
        $post_id = intval($_POST['post_id']);
        
        $response = wp_remote_post(RBAC_FASTAPI_URL . '/sync/push-post/' . $post_id, array(
            'headers' => array('Content-Type' => 'application/json'),
            'timeout' => 30
        ));
        
        if (is_wp_error($response)) {
            $message = '<div class="notice notice-error"><p>Sync failed: ' . esc_html($response->get_error_message()) . '</p></div>';
        } else {
            $body = json_decode(wp_remote_retrieve_body($response), true);
            $message = '<div class="notice notice-success"><p>✅ Post synced: ' . esc_html($body['message'] ?? 'Done') . '</p></div>';
        }
    }
    
    // Get recent posts
    $recent_posts = get_posts(array(
        'post_type' => array('post', 'page'),
        'post_status' => 'publish',
        'numberposts' => 20,
        'orderby' => 'modified',
        'order' => 'DESC'
    ));
    
    ?>
    <div class="wrap">
        <h1>🔄 Sync Content to All Workspaces</h1>
        
        <?php echo $message; ?>
        
        <div style="background:#fff;padding:20px;border:1px solid #ccd0d4;border-radius:4px;margin:20px 0;">
            <h2 style="margin-top:0;">Push All Content</h2>
            <p>This will push all published content from the main instance to <strong>all user workspaces</strong>.</p>
            <p style="color:#d54e21;"><strong>⚠️ Warning:</strong> This will overwrite content in user workspaces that hasn't been modified locally.</p>
            
            <form method="post">
                <?php wp_nonce_field('rbac_sync_all'); ?>
                <button type="submit" name="rbac_sync_all" class="button button-primary button-hero" 
                        onclick="return confirm('This will sync all content to all workspaces. Continue?');">
                    🔄 Sync All Content to All Workspaces
                </button>
            </form>
        </div>
        
        <h2>Sync Individual Posts</h2>
        <p>Push specific posts to all workspaces:</p>
        
        <table class="wp-list-table widefat fixed striped">
            <thead>
                <tr>
                    <th>Post/Page</th>
                    <th>Type</th>
                    <th>Last Modified</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                <?php foreach ($recent_posts as $post): ?>
                <tr>
                    <td>
                        <a href="<?php echo get_edit_post_link($post->ID); ?>">
                            <?php echo esc_html($post->post_title ?: '(No title)'); ?>
                        </a>
                    </td>
                    <td><?php echo ucfirst($post->post_type); ?></td>
                    <td><?php echo date('M j, Y H:i', strtotime($post->post_modified)); ?></td>
                    <td>
                        <form method="post" style="display:inline;">
                            <?php wp_nonce_field('rbac_sync_post'); ?>
                            <input type="hidden" name="post_id" value="<?php echo $post->ID; ?>">
                            <button type="submit" name="rbac_sync_single" class="button button-small">
                                📤 Sync This Post
                            </button>
                        </form>
                    </td>
                </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php
}

/**
 * Show sync notification in user workspaces
 */
if ($GLOBALS['RBAC_IS_USER_WORKSPACE']) {
    add_action('admin_notices', function() {
        global $wpdb;
        
        $table = $wpdb->prefix . 'rbac_sync_status';
        
        // Check table exists
        if ($wpdb->get_var("SHOW TABLES LIKE '$table'") != $table) return;
        
        // Check for pending updates from main
        $pending_updates = $wpdb->get_var(
            "SELECT COUNT(*) FROM $table WHERE sync_status = 'MAIN_AHEAD'"
        );
        
        $conflicts = $wpdb->get_var(
            "SELECT COUNT(*) FROM $table WHERE sync_status = 'CONFLICT'"
        );
        
        $local_changes = $wpdb->get_var(
            "SELECT COUNT(*) FROM $table WHERE is_modified_locally = 1"
        );
        
        // Show notification if there are updates
        if ($pending_updates > 0 || $conflicts > 0) {
            $style = $conflicts > 0 ? 'notice-warning' : 'notice-info';
            echo '<div class="notice ' . $style . '" style="border-left-width:4px;">';
            echo '<p><strong>🔄 Sync Status</strong></p>';
            
            if ($pending_updates > 0) {
                echo '<p>📥 <strong>' . $pending_updates . ' update(s)</strong> available from main instance. ';
                echo '<a href="' . admin_url('tools.php?page=rbac-sync') . '" class="button button-small">Review & Sync</a></p>';
            }
            
            if ($conflicts > 0) {
                echo '<p>⚠️ <strong>' . $conflicts . ' conflict(s)</strong> detected - you have local changes that conflict with main updates. ';
                echo '<a href="' . admin_url('tools.php?page=rbac-sync') . '" class="button button-small">Resolve Conflicts</a></p>';
            }
            
            if ($local_changes > 0) {
                echo '<p>📤 You have <strong>' . $local_changes . ' local change(s)</strong> that can be submitted for review.</p>';
            }
            
            echo '</div>';
        }
    });
    
    /**
     * Add Sync Management Page for User Workspaces
     */
    add_action('admin_menu', function() {
        add_management_page(
            'RBAC Sync Manager',
            'Sync Manager',
            'edit_posts',
            'rbac-sync',
            'rbac_render_sync_manager_page'
        );
    });
}

/**
 * Sync Manager Page for User Workspaces
 */
function rbac_render_sync_manager_page() {
    global $wpdb;
    $table = $wpdb->prefix . 'rbac_sync_status';
    
    // Handle sync action
    if (isset($_POST['rbac_sync_post']) && wp_verify_nonce($_POST['_wpnonce'], 'rbac_sync_post')) {
        $post_id = intval($_POST['post_id']);
        $action = sanitize_text_field($_POST['sync_action']);
        
        if ($action === 'accept_main') {
            // Actually sync the content from main database
            $synced = rbac_sync_post_from_main($post_id);
            
            if ($synced) {
                $wpdb->update($table, array(
                    'sync_status' => 'SYNCED',
                    'is_modified_locally' => 0,
                    'last_sync_from_main' => current_time('mysql')
                ), array('post_id' => $post_id));
                
                echo '<div class="notice notice-success"><p>✅ Post synced from main!</p></div>';
            } else {
                echo '<div class="notice notice-error"><p>❌ Failed to sync post from main.</p></div>';
            }
        } elseif ($action === 'keep_local') {
            // Keep local version, mark as local ahead
            $wpdb->update($table, array(
                'sync_status' => 'LOCAL_AHEAD'
            ), array('post_id' => $post_id));
            
            echo '<div class="notice notice-success"><p>✅ Keeping your local version.</p></div>';
        }
    }
    
    // Get all sync status records
    $records = $wpdb->get_results("
        SELECT s.*, p.post_title as title, p.post_status
        FROM $table s
        LEFT JOIN {$wpdb->posts} p ON s.post_id = p.ID
        ORDER BY s.updated_at DESC
    ");
    
    ?>
    <div class="wrap">
        <h1>🔄 Sync Manager</h1>
        
        <p>Manage synchronization between your workspace and the main instance.</p>
        
        <h2>Your Changes</h2>
        <table class="wp-list-table widefat fixed striped">
            <thead>
                <tr>
                    <th>Post</th>
                    <th>Status</th>
                    <th>Last Local Change</th>
                    <th>Last Sync from Main</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                <?php if (empty($records)): ?>
                <tr><td colspan="5">No sync records yet. Start editing content to track changes!</td></tr>
                <?php else: ?>
                <?php foreach ($records as $record): ?>
                <tr>
                    <td>
                        <a href="<?php echo get_edit_post_link($record->post_id); ?>">
                            <?php echo esc_html($record->title ?: 'Post #' . $record->post_id); ?>
                        </a>
                    </td>
                    <td>
                        <?php 
                        $status_icons = array(
                            'SYNCED' => '<span style="color:green;">✅ Synced</span>',
                            'LOCAL_AHEAD' => '<span style="color:blue;">📤 Local Changes</span>',
                            'MAIN_AHEAD' => '<span style="color:orange;">📥 Main Updated</span>',
                            'CONFLICT' => '<span style="color:red;">⚠️ Conflict</span>'
                        );
                        echo $status_icons[$record->sync_status] ?? $record->sync_status;
                        ?>
                    </td>
                    <td><?php echo $record->last_local_change ? date('M j, H:i', strtotime($record->last_local_change)) : '-'; ?></td>
                    <td><?php echo $record->last_sync_from_main ? date('M j, H:i', strtotime($record->last_sync_from_main)) : 'Never'; ?></td>
                    <td>
                        <?php if ($record->sync_status === 'MAIN_AHEAD' || $record->sync_status === 'CONFLICT'): ?>
                        <form method="post" style="display:inline;">
                            <?php wp_nonce_field('rbac_sync_post'); ?>
                            <input type="hidden" name="post_id" value="<?php echo $record->post_id; ?>">
                            <button type="submit" name="sync_action" value="accept_main" class="button button-primary button-small">Accept Main</button>
                            <button type="submit" name="sync_action" value="keep_local" class="button button-small">Keep Local</button>
                        </form>
                        <?php elseif ($record->sync_status === 'LOCAL_AHEAD'): ?>
                        <span style="color:#666;">Submit for review →</span>
                        <?php else: ?>
                        <span style="color:#999;">Up to date</span>
                        <?php endif; ?>
                    </td>
                </tr>
                <?php endforeach; ?>
                <?php endif; ?>
            </tbody>
        </table>
        
        <h2 style="margin-top:30px;">How It Works</h2>
        <div style="background:#f9f9f9;padding:20px;border-radius:5px;">
            <p><strong>📥 Main Updated</strong> - The main instance has new changes you can pull.</p>
            <p><strong>📤 Local Changes</strong> - You have changes that aren't in main yet.</p>
            <p><strong>⚠️ Conflict</strong> - Both you and main have changed the same content.</p>
            <p><strong>✅ Synced</strong> - Your content matches main.</p>
        </div>
    </div>
    <?php
}

/**
 * Actually sync a post from main database to user workspace
 */
function rbac_sync_post_from_main($post_id) {
    // Call FastAPI to get the post from main and update locally
    $response = wp_remote_post(RBAC_FASTAPI_URL . '/sync/pull-post/' . $post_id, array(
        'headers' => array(
            'Content-Type' => 'application/json',
            'X-RBAC-Instance' => $GLOBALS['RBAC_INSTANCE_ID']
        ),
        'body' => json_encode(array(
            'target_instance' => $GLOBALS['RBAC_INSTANCE_ID']
        )),
        'timeout' => 30
    ));
    
    if (is_wp_error($response)) {
        error_log("RBAC Sync Error: " . $response->get_error_message());
        return false;
    }
    
    $body = json_decode(wp_remote_retrieve_body($response), true);
    return isset($body['status']) && $body['status'] === 'synced';
}

// Log that the plugin loaded
add_action('init', function() {
    if (defined('WP_DEBUG') && WP_DEBUG) {
        error_log("RBAC Smart Sync loaded for: " . $GLOBALS['RBAC_INSTANCE_ID'] . " (is_main=" . ($GLOBALS['RBAC_IS_MAIN'] ? 'true' : 'false') . ")");
    }
}, 1);
