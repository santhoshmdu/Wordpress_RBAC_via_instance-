<?php
/**
 * Content Lock - Blocks WordPress direct publishing
 * 
 * Ensures all content must come through Git workflow.
 * No Git merge = No WordPress publish.
 */

class WP_RBAC_Content_Lock {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    public function __construct() {
        // Only enable if RBAC integration is enabled
        if (get_option('wp_rbac_enabled', '0') !== '1') {
            return;
        }
        
        // Skip for admins in settings page
        if (isset($_GET['page']) && $_GET['page'] === 'wp-rbac-integration') {
            return;
        }
        
        $this->init_hooks();
    }
    
    private function init_hooks() {
        // Block post status transitions (except from Git sync)
        add_filter('wp_insert_post_data', [$this, 'block_publish_transition'], 10, 2);
        
        // Disable publish button in editor
        add_action('admin_head', [$this, 'hide_publish_button']);
        
        // Block quick edit publish
        add_filter('post_row_actions', [$this, 'remove_quick_edit'], 10, 2);
        add_filter('page_row_actions', [$this, 'remove_quick_edit'], 10, 2);
        
        // Add notice in editor
        add_action('admin_notices', [$this, 'show_git_workflow_notice']);
        
        // Block REST API publishing
        add_filter('rest_pre_insert_post', [$this, 'block_rest_publish'], 10, 2);
        add_filter('rest_pre_insert_page', [$this, 'block_rest_publish'], 10, 2);
        
        // Disable XML-RPC publishing
        add_filter('xmlrpc_enabled', '__return_false');
        
        // Add Git metadata metabox
        add_action('add_meta_boxes', [$this, 'add_git_metabox']);
        
        // Sync back to Git on save (for Super Admins)
        add_action('save_post', [$this, 'handle_sync_back'], 10, 3);
    }
    
    /**
     * Block post status transitions to 'publish' unless from Git sync
     */
    public function block_publish_transition($data, $postarr) {
        // Allow if this is a Git sync operation
        if (defined('RBAC_GIT_SYNC') && RBAC_GIT_SYNC === true) {
            return $data;
        }
        
        // Allow if post has Git metadata (already synced)
        if (isset($postarr['ID']) && $postarr['ID'] > 0) {
            $git_hash = get_post_meta($postarr['ID'], '_git_commit_hash', true);
            if (!empty($git_hash)) {
                // This post is managed by Git - block direct edits too
                $original = get_post($postarr['ID']);
                if ($original && $original->post_status === 'publish') {
                    // Keep the original data for published Git-managed posts
                    $data['post_content'] = $original->post_content;
                    $data['post_title'] = $original->post_title;
                }
            }
        }
        
        // Block transition to 'publish' status
        if ($data['post_status'] === 'publish') {
            // Check if current user has RBAC bypass
            $user_id = get_current_user_id();
            $rbac_privileges = get_user_meta($user_id, 'rbac_privileges', true);
            
            // Only Super Admins can force publish (emergency override)
            if (current_user_can('manage_options')) {
                // Super Admin bypass - allow but log
                $this->log_emergency_publish($postarr['ID'] ?? 0);
                return $data;
            }
            
            // Force back to draft
            $data['post_status'] = 'draft';
        }
        
        return $data;
    }
    
    /**
     * Hide publish button in editor
     */
    public function hide_publish_button() {
        global $post;
        
        if (!$post) {
            return;
        }
        
        // Check if user has emergency override
        // Fix: Use standard WordPress capability 'manage_options' for Super Admins
        if (current_user_can('manage_options')) {
            return; // Super Admin sees publish button
        }
        
        ?>
        <style>
            #publish,
            #publishing-action,
            .editor-post-publish-button,
            .editor-post-publish-panel {
                display: none !important;
            }
            
            .git-workflow-notice {
                background: #fff3cd;
                border-left: 4px solid #ffc107;
                padding: 15px;
                margin: 10px 0;
                border-radius: 4px;
            }
            
            .git-workflow-notice h4 {
                margin: 0 0 10px 0;
                color: #856404;
            }
            
            .git-workflow-notice p {
                margin: 0;
                color: #856404;
            }
        </style>
        <?php
    }
    
    /**
     * Remove quick edit option
     */
    public function remove_quick_edit($actions, $post) {
        // Keep for Super Admins
        if (current_user_can('manage_options')) {
            return $actions;
        }
        
        unset($actions['inline hide-if-no-js']);
        return $actions;
    }
    
    /**
     * Show Git workflow notice in editor
     */
    public function show_git_workflow_notice() {
        global $pagenow, $post;
        
        if (!in_array($pagenow, ['post.php', 'post-new.php'])) {
            return;
        }
        
        // Check if user has emergency override
        if (current_user_can('manage_options')) {
            return;
        }
        
        ?>
        <div class="notice notice-warning git-workflow-notice">
            <h4>🔒 Git-Based Content Governance Active</h4>
            <p>
                Direct publishing is disabled. All content must go through the Git workflow:
            </p>
            <ol style="margin: 10px 0 0 20px; color: #856404;">
                <li>Create/edit content in Git repository</li>
                <li>Submit Pull Request for review</li>
                <li>Get approval from editors/admins</li>
                <li>Merge to main branch → Auto-publish</li>
            </ol>
            <p style="margin-top: 10px;">
                <a href="<?php echo esc_url(get_option('wp_rbac_react_url', 'http://localhost:5173')); ?>/content" 
                   target="_blank" class="button button-primary">
                    Open Content Dashboard →
                </a>
            </p>
        </div>
        <?php
    }
    
    /**
     * Block REST API publishing
     */
    public function block_rest_publish($prepared_post, $request) {
        // Allow Git sync operations
        if (defined('RBAC_GIT_SYNC') && RBAC_GIT_SYNC === true) {
            return $prepared_post;
        }
        
        // Check for publish status
        if (isset($prepared_post->post_status) && $prepared_post->post_status === 'publish') {
            // Check for Super Admin bypass
            if (current_user_can('manage_options')) {
                return $prepared_post;
            }
            
            return new WP_Error(
                'rbac_publish_blocked',
                'Direct publishing is disabled. Content must be published through Git workflow.',
                ['status' => 403]
            );
        }
        
        return $prepared_post;
    }
    
    /**
     * Add Git metadata metabox
     */
    public function add_git_metabox() {
        add_meta_box(
            'rbac_git_metadata',
            '📁 Git Metadata',
            [$this, 'render_git_metabox'],
            ['post', 'page'],
            'side',
            'high'
        );
    }
    
    /**
     * Render Git metadata metabox
     */
    public function render_git_metabox($post) {
        $commit_hash = get_post_meta($post->ID, '_git_commit_hash', true);
        $git_branch = get_post_meta($post->ID, '_git_branch', true);
        $git_author = get_post_meta($post->ID, '_git_author', true);
        $sync_timestamp = get_post_meta($post->ID, '_git_sync_timestamp', true);
        $content_id = get_post_meta($post->ID, '_rbac_content_id', true);
        
        if (empty($commit_hash)) {
            echo '<p style="color: #999;">Not synced from Git yet.</p>';
            echo '<p><small>This content was created directly in WordPress.</small></p>';
            return;
        }
        
        ?>
        <table class="form-table" style="margin: 0;">
            <tr>
                <th style="padding: 5px 0; width: 80px;">Commit:</th>
                <td style="padding: 5px 0;">
                    <code style="font-size: 11px;"><?php echo esc_html(substr($commit_hash, 0, 8)); ?></code>
                </td>
            </tr>
            <?php if ($git_branch): ?>
            <tr>
                <th style="padding: 5px 0;">Branch:</th>
                <td style="padding: 5px 0;"><?php echo esc_html($git_branch); ?></td>
            </tr>
            <?php endif; ?>
            <?php if ($git_author): ?>
            <tr>
                <th style="padding: 5px 0;">Author:</th>
                <td style="padding: 5px 0;"><?php echo esc_html($git_author); ?></td>
            </tr>
            <?php endif; ?>
            <?php if ($sync_timestamp): ?>
            <tr>
                <th style="padding: 5px 0;">Synced:</th>
                <td style="padding: 5px 0;"><?php echo esc_html(date('M j, Y H:i', strtotime($sync_timestamp))); ?></td>
            </tr>
            <?php endif; ?>
        </table>
        
        <?php if ($content_id): ?>
        <p style="margin-top: 10px;">
            <a href="<?php echo esc_url(get_option('wp_rbac_react_url', 'http://localhost:5173') . '/content/' . $content_id); ?>" 
               target="_blank" class="button button-small">
                View in Dashboard
            </a>
        </p>
        <?php endif; ?>
        <?php
    }
    
    /**
     * Log emergency publish for audit
     */
    private function log_emergency_publish($post_id) {
        // Log to audit via API
        $api_url = get_option('wp_rbac_api_url', 'http://localhost:8000');
        
        wp_remote_post($api_url . '/audit/', [
            'headers' => ['Content-Type' => 'application/json'],
            'body' => json_encode([
                'event_type' => 'EMERGENCY_PUBLISH',
                'resource_type' => 'WORDPRESS_POST',
                'resource_id' => (string)$post_id,
                'actor_user_id' => (string)get_current_user_id(),
                'metadata' => [
                    'bypass_reason' => 'Super Admin emergency override',
                    'timestamp' => current_time('mysql')
                ]
            ]),
            'timeout' => 5
        ]);
    }
    
    /**
     * Handle syncing content BACK to Git when saved in WordPress
     */
    public function handle_sync_back($post_id, $post, $update) {
        // Only trigger for real updates, not new posts or revisions
        if (!$update || wp_is_post_revision($post_id) || $post->post_status === 'auto-draft') {
            return;
        }

        // Only trigger for Super Admins
        if (!current_user_can('manage_options')) {
            return;
        }

        // Avoid infinite loop (don't sync if we are currently syncing FROM git)
        if (defined('RBAC_GIT_SYNC') && RBAC_GIT_SYNC === true) {
            return;
        }

        // Check if this post is already managed by Git
        $git_hash = get_post_meta($post_id, '_git_commit_hash', true);
        if (empty($git_hash)) {
            return; // Not a Git-managed post
        }

        // Get API client and token
        $api_client = new WP_RBAC_API_Client();
        $token = get_user_meta(get_current_user_id(), '_rbac_token', true);

        if (!$token) {
            return; // No token, can't sync back
        }

        // Send to FastAPI
        $result = $api_client->sync_back_to_git(
            $post_id,
            $post->post_title,
            $post->post_content,
            $token
        );

        if ($result['success']) {
            // Update local meta with new commit hash
            update_post_meta($post_id, '_git_commit_hash', $result['commit']);
            update_post_meta($post_id, '_git_sync_timestamp', current_time('mysql'));
        }
    }
}

// Initialize
WP_RBAC_Content_Lock::get_instance();
