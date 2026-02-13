<?php
/**
 * RBAC Privilege to WordPress Capability Mapper
 */

class WP_RBAC_Capability_Mapper {
    
    /**
     * Map of RBAC privileges to WordPress capabilities
     */
    private static $privilege_to_capability_map = [
        // Content privileges (Generic maps to Posts/Pages in WP)
        'CONTENT_READ' => ['read'],
        'CONTENT_CREATE' => ['edit_posts', 'edit_pages'],
        'CONTENT_EDIT' => ['edit_posts', 'edit_pages', 'edit_others_posts', 'edit_others_pages', 'edit_published_posts', 'edit_published_pages'],
        'CONTENT_PUBLISH' => ['publish_posts', 'publish_pages'],
        'CONTENT_DELETE' => ['delete_posts', 'delete_pages', 'delete_others_posts', 'delete_others_pages', 'delete_published_posts', 'delete_published_pages'],
        'CONTENT_APPROVE' => ['edit_others_posts', 'edit_others_pages'],
        'CONTENT_DEPLOY' => ['publish_posts', 'publish_pages'],

        // Post privileges (Legacy support)
        'POST_READ' => ['read'],
        'POST_CREATE' => ['edit_posts'],
        'POST_EDIT' => ['edit_posts'],
        'POST_EDIT_OTHERS' => ['edit_others_posts', 'edit_published_posts'],
        'POST_PUBLISH' => ['publish_posts'],
        'POST_DELETE' => ['delete_posts'],
        'POST_DELETE_OTHERS' => ['delete_others_posts', 'delete_published_posts', 'delete_private_posts'],
        
        // Page privileges (Legacy support)
        'PAGE_READ' => ['read'],
        'PAGE_CREATE' => ['edit_pages'],
        'PAGE_EDIT' => ['edit_pages', 'edit_others_pages', 'edit_published_pages'],
        'PAGE_DELETE' => ['delete_pages', 'delete_others_pages', 'delete_published_pages'],
        
        // Media privileges
        'MEDIA_READ' => ['upload_files'],
        'MEDIA_UPLOAD' => ['upload_files'],
        'MEDIA_DELETE' => ['delete_others_pages'],
        
        // Comment privileges
        'COMMENT_READ' => ['read'],
        'COMMENT_MODERATE' => ['moderate_comments', 'edit_comment'],
        
        // Taxonomy privileges
        'TAXONOMY_MANAGE' => ['manage_categories'],
        
        // User privileges
        'USER_READ' => ['list_users'],
        'USER_CREATE' => ['create_users'],
        'USER_EDIT' => ['edit_users'],
        'USER_DELETE' => ['delete_users', 'remove_users'],
        'USER_ROLE_ASSIGN' => ['promote_users'],
        
        // Role privileges
        'ROLE_READ' => ['list_users'],
        'ROLE_CREATE' => ['promote_users'],
        'ROLE_EDIT' => ['promote_users'],
        'ROLE_DELETE' => ['delete_users'],
        
        // Plugin privileges
        'PLUGIN_READ' => ['activate_plugins'],
        'PLUGIN_INSTALL' => ['install_plugins', 'update_plugins'],
        'PLUGIN_ACTIVATE' => ['activate_plugins'],
        'PLUGIN_DELETE' => ['delete_plugins'],
        'PLUGIN_EDIT' => ['edit_plugins'],
        
        // Theme privileges
        'THEME_READ' => ['switch_themes'],
        'THEME_INSTALL' => ['install_themes', 'update_themes'],
        'THEME_SWITCH' => ['switch_themes'],
        'THEME_EDIT' => ['edit_themes'],
        'THEME_CUSTOMIZE' => ['edit_theme_options', 'customize'],
        
        // Settings privileges
        'SETTINGS_READ' => ['manage_options'],
        'SETTINGS_EDIT' => ['manage_options'],
        'SECURITY_READ' => ['manage_options'],
        'SECURITY_EDIT' => ['manage_options', 'update_core'],
        
        // Network/Multisite privileges (Super Admin)
        'NETWORK_MANAGE' => ['manage_network', 'manage_sites', 'manage_network_users', 'manage_network_plugins', 'manage_network_themes', 'manage_network_options'],
        'SITE_CREATE' => ['create_sites'],
        'SITE_DELETE' => ['delete_sites'],
        
        // Tools privileges
        'TOOLS_IMPORT' => ['import'],
        'TOOLS_EXPORT' => ['export'],
        
        // Audit privileges
        'AUDIT_VIEW' => ['read'],
        'AUDIT_READ' => ['read'],
        
        // Profile privileges
        'PROFILE_READ' => ['read'],
        'PROFILE_EDIT' => ['read'],
    ];
    
    /**
     * Convert RBAC privileges to WordPress capabilities
     */
    public static function privileges_to_capabilities($privileges) {
        // Check if user is super admin - give ALL capabilities
        if (self::is_super_admin($privileges)) {
            return self::get_all_admin_capabilities();
        }
        
        $capabilities = ['read' => true]; // Everyone can read
        
        foreach ($privileges as $privilege) {
            if (isset(self::$privilege_to_capability_map[$privilege])) {
                foreach (self::$privilege_to_capability_map[$privilege] as $cap) {
                    $capabilities[$cap] = true;
                }
            }
        }
        
        return $capabilities;
    }
    
    /**
     * Get all administrator capabilities for super admins
     */
    public static function get_all_admin_capabilities() {
        return [
            // Core admin
            'read' => true,
            'manage_options' => true,
            'update_core' => true,
            'unfiltered_html' => true,
            
            // Posts
            'edit_posts' => true,
            'edit_others_posts' => true,
            'edit_published_posts' => true,
            'publish_posts' => true,
            'delete_posts' => true,
            'delete_others_posts' => true,
            'delete_published_posts' => true,
            'delete_private_posts' => true,
            'edit_private_posts' => true,
            'read_private_posts' => true,
            
            // Pages
            'edit_pages' => true,
            'edit_others_pages' => true,
            'edit_published_pages' => true,
            'publish_pages' => true,
            'delete_pages' => true,
            'delete_others_pages' => true,
            'delete_published_pages' => true,
            'delete_private_pages' => true,
            'edit_private_pages' => true,
            'read_private_pages' => true,
            
            // Media
            'upload_files' => true,
            
            // Users
            'list_users' => true,
            'create_users' => true,
            'edit_users' => true,
            'delete_users' => true,
            'promote_users' => true,
            'remove_users' => true,
            
            // Themes
            'switch_themes' => true,
            'edit_themes' => true,
            'install_themes' => true,
            'update_themes' => true,
            'delete_themes' => true,
            'edit_theme_options' => true,
            'customize' => true,
            
            // Plugins
            'activate_plugins' => true,
            'install_plugins' => true,
            'update_plugins' => true,
            'delete_plugins' => true,
            'edit_plugins' => true,
            
            // Comments
            'moderate_comments' => true,
            'edit_comment' => true,
            
            // Categories/Tags
            'manage_categories' => true,
            
            // Tools
            'import' => true,
            'export' => true,
        ];
    }
    
    /**
     * Check if user is a super admin based on privileges (Network Admin level)
     */
    public static function is_super_admin($privileges) {
        // Super Admin has network management privileges
        return in_array('NETWORK_MANAGE', $privileges) || 
               (in_array('SECURITY_EDIT', $privileges) && 
                in_array('PLUGIN_INSTALL', $privileges) && 
                in_array('USER_DELETE', $privileges) &&
                in_array('ROLE_DELETE', $privileges));
    }
    
    /**
     * Check if user is an administrator (Site Admin level)
     */
    public static function is_administrator($privileges) {
        return in_array('SETTINGS_EDIT', $privileges) && 
               in_array('PLUGIN_ACTIVATE', $privileges) && 
               in_array('USER_CREATE', $privileges);
    }
    
    /**
     * Get WordPress role name based on RBAC privileges
     */
    public static function get_wp_role_from_privileges($privileges) {
        // Super Admin - highest level
        if (self::is_super_admin($privileges)) {
            return 'administrator';
        }
        
        // Administrator - full site control
        if (self::is_administrator($privileges)) {
            return 'administrator';
        }
        
        // Editor - can edit others' posts/pages, moderate comments
        if (in_array('POST_EDIT_OTHERS', $privileges) && in_array('COMMENT_MODERATE', $privileges)) {
            return 'editor';
        }
        
        // Author - can publish own posts, upload media
        if (in_array('POST_PUBLISH', $privileges) && in_array('MEDIA_UPLOAD', $privileges)) {
            return 'author';
        }
        
        // Contributor - can create posts but not publish
        if (in_array('POST_CREATE', $privileges) && !in_array('POST_PUBLISH', $privileges)) {
            return 'contributor';
        }
        
        // Default to subscriber
        return 'subscriber';
    }
    
    /**
     * Filter capabilities for a user based on RBAC privileges
     */
    public static function filter_user_capabilities($allcaps, $caps, $args, $user) {
        // Get RBAC privileges from user meta
        $rbac_privileges = get_user_meta($user->ID, 'rbac_privileges', true);
        
        if (empty($rbac_privileges) || !is_array($rbac_privileges)) {
            return $allcaps;
        }
        
        // Get capabilities from RBAC privileges
        $rbac_caps = self::privileges_to_capabilities($rbac_privileges);
        
        // Merge with existing (RBAC takes precedence)
        return array_merge($allcaps, $rbac_caps);
    }
    
    /**
     * Remove WordPress menu items based on capabilities
     */
    public static function filter_admin_menu($privileges) {
        // Super admin sees everything - don't filter
        if (self::is_super_admin($privileges)) {
            return;
        }
        
        global $menu, $submenu;
        
        // Menu items to potentially remove based on missing privileges
        $menu_map = [
            'edit.php' => ['POST_READ', 'POST_CREATE', 'POST_EDIT'],              // Posts
            'edit.php?post_type=page' => ['PAGE_READ', 'PAGE_CREATE', 'PAGE_EDIT'], // Pages
            'upload.php' => ['MEDIA_READ', 'MEDIA_UPLOAD'],                        // Media
            'edit-comments.php' => ['COMMENT_READ', 'COMMENT_EDIT'],               // Comments
            'themes.php' => ['THEME_READ', 'THEME_EDIT', 'SECURITY_EDIT'],         // Appearance
            'plugins.php' => ['PLUGIN_READ', 'PLUGIN_EDIT', 'SECURITY_EDIT'],      // Plugins
            'users.php' => ['USER_READ', 'USER_CREATE', 'USER_EDIT'],              // Users
            'tools.php' => ['SECURITY_READ', 'SECURITY_EDIT'],                     // Tools
            'options-general.php' => ['SECURITY_EDIT'],                             // Settings
        ];
        
        foreach ($menu_map as $menu_slug => $required_privs) {
            $has_access = false;
            foreach ($required_privs as $priv) {
                if (in_array($priv, $privileges)) {
                    $has_access = true;
                    break;
                }
            }
            
            if (!$has_access) {
                remove_menu_page($menu_slug);
            }
        }
    }
}
