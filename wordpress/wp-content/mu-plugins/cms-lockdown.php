<?php
/**
 * Plugin Name: CMS Lockdown
 * Description: Enforces Git-First workflow by disabling UI edits, API writes (except CI), and restricting admin access.
 * Version: 1.0.0
 * Author: Super Admin
 */

// Exit if accessed directly.
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// 1. Disable File Editing (Theme/Plugin Editors)
if ( ! defined( 'DISALLOW_FILE_EDIT' ) ) {
	define( 'DISALLOW_FILE_EDIT', true );
}
// Allow Plugin/Theme installation for Super Admins (Removed DISALLOW_FILE_MODS)
// if ( ! defined( 'DISALLOW_FILE_MODS' ) ) {
// 	define( 'DISALLOW_FILE_MODS', true );
// }

class CMS_Lockdown {

	private static $instance = null;
	private $ci_user_agent = 'Git-First-CI-Agent'; // Secret agent string for CI
	private $ci_header_token = 'X-CI-Secret-Token'; // Header to look for

	public static function get_instance() {
		if ( null === self::$instance ) {
			self::$instance = new self();
		}
		return self::$instance;
	}

	public function __construct() {
		// UI Restrictions
		add_action( 'init', array( $this, 'disable_editors' ) );
		add_action( 'admin_menu', array( $this, 'remove_admin_menus' ), 999 );
		add_action( 'admin_init', array( $this, 'restrict_admin_access' ) );
		add_action( 'wp_before_admin_bar_render', array( $this, 'cleanup_admin_bar' ) );

		// API Restrictions
		add_filter( 'xmlrpc_enabled', '__return_false' );
		add_filter( 'rest_pre_dispatch', array( $this, 'guard_rest_api' ), 10, 3 );
        add_filter( 'rest_authentication_errors', array( $this, 'authenticate_ci_token' ) );
		
		// Disable aggressive updates (managed by Git)
		add_filter( 'automatic_updater_disabled', '__return_true' );
	}

    private function get_ci_token_from_request() {
        // 1. Try getallheaders (Apache/Nginx)
        if ( function_exists( 'getallheaders' ) ) {
            $headers = getallheaders();
            foreach ( $headers as $key => $value ) {
                if ( strtolower( $key ) === 'x-ci-secret-token' ) {
                    return $value;
                }
            }
        }

        // 2. Try $_SERVER (Standard CGI/FCGI)
        if ( isset( $_SERVER['HTTP_X_CI_SECRET_TOKEN'] ) ) {
            return $_SERVER['HTTP_X_CI_SECRET_TOKEN'];
        }

        // 3. Try Apache specific (if getallheaders missing but apache_request_headers exists)
        if ( function_exists( 'apache_request_headers' ) ) {
            $headers = apache_request_headers();
            foreach ( $headers as $key => $value ) {
                if ( strtolower( $key ) === 'x-ci-secret-token' ) {
                    return $value;
                }
            }
        }
        
        return null;
    }

    public function authenticate_ci_token( $result ) {
        // If already authenticated (true), pass through.
        if ( $result === true ) {
            return $result;
        }
        
        $token = $this->get_ci_token_from_request();
        $valid_token = defined( 'CI_DEPLOY_TOKEN' ) ? CI_DEPLOY_TOKEN : 'super-secret-ci-token-123';

        if ( $token === $valid_token ) {
            // It is the CI system deploying content. Allow.
            // Force authentication as Super Admin (ID 1)
            wp_set_current_user( 1 );
            
            // BYPASS EXTERNAL RBAC PLUGINS
            
            // 1. Disable generic RBAC checks (works for run-time checks like REST Interceptor)
            add_filter( 'pre_option_wp_rbac_enabled', '__return_zero' );
            
            // 2. Disable Content Lock (works via explicit bypass constant)
            if ( ! defined( 'RBAC_GIT_SYNC' ) ) {
                define( 'RBAC_GIT_SYNC', true );
            }
            
            return true;
        }
        
        return $result;
    }

	/**
	 * Disable Gutenberg and Classic Editor.
	 */
	public function disable_editors() {
        // ALLOW for Admins (manage_options) to manage Layouts/Templates
        if ( current_user_can( 'manage_options' ) ) {
            return;
        }

		// Disable Gutenberg for posts/pages
		add_filter( 'use_block_editor_for_post', '__return_false', 10 );
		add_filter( 'use_block_editor_for_post_type', '__return_false', 10 );

		// Remove post type support for 'editor'
		$post_types = get_post_types( array( 'public' => true ), 'names' );
		foreach ( $post_types as $post_type ) {
			remove_post_type_support( $post_type, 'editor' );
		}
	}

	/**
	 * Remove menu items that allow content creation/editing.
	 */
	public function remove_admin_menus() {
		// Only strictly allow if not Super Admin (User ID 1 or specific capability)
        // CHECK: If user is Admin (manage_options), DO NOT HIDE MENUS.
        // They need to verify content.
        if ( current_user_can( 'manage_options' ) ) {
            return;
        }
		
		// Content
		remove_menu_page( 'edit.php' );                   // Posts
		remove_menu_page( 'edit.php?post_type=page' );    // Pages
		remove_menu_page( 'upload.php' );                 // Media (Use Git LFS ideally, but maybe allowed?)
		remove_menu_page( 'edit-comments.php' );          // Comments

		// Appearance/Plugins (already handled by DISALLOW_FILE_MODS, but hide menus too)
		remove_menu_page( 'themes.php' );
		remove_menu_page( 'plugins.php' );
		
		// Tools/Settings
		// remove_menu_page( 'tools.php' ); 
		// remove_menu_page( 'options-general.php' );
	}

	/**
	 * Redirect non-super-admins away from WP Admin.
	 */
	public function restrict_admin_access() {
		if ( defined( 'DOING_AJAX' ) && DOING_AJAX ) {
			return;
		}

		$user = wp_get_current_user();
		
		// Allow if user has 'manage_options' (Admins) just to see read-only view or settings? 
		// Principles say "Editor login to WordPress for editing" is DISALLOWED.
		// So we redirect standard editors.
		
		if ( in_array( 'editor', (array) $user->roles ) || in_array( 'author', (array) $user->roles ) ) {
			wp_redirect( home_url() );
			exit;
		}
	}

	/**
	 * Clean up the Admin Bar.
	 */
	public function cleanup_admin_bar() {
		global $wp_admin_bar;
		$wp_admin_bar->remove_menu( 'new-content' ); // Remove "+ New"
		$wp_admin_bar->remove_menu( 'edit' );        // Remove "Edit Page"
		$wp_admin_bar->remove_menu( 'comments' );
		$wp_admin_bar->remove_menu( 'customize' );
	}

	/**
	 * Guard REST API against writes unless authorized by CI Token.
	 */
	public function guard_rest_api( $result, $server, $request ) {
		$method = $request->get_method();
		$route  = $request->get_route();

		// Allow read-only methods (GET, HEAD)
		if ( in_array( $method, array( 'GET', 'HEAD' ) ) ) {
			return $result;
		}

		// Allow Login/Token generation endpoints if necessary (e.g. JWT Auth)
		if ( strpos( $route, '/jwt-auth/' ) !== false ) {
			return $result;
		}

		// CHECK FOR CI TOKEN
        $token = $this->get_ci_token_from_request();

		// In a real app, this would be a hashed comparison against a stored option
		// For prototype, we check a defined constant or hardcoded
		$valid_token = defined( 'CI_DEPLOY_TOKEN' ) ? CI_DEPLOY_TOKEN : 'super-secret-ci-token-123';

		if ( $token === $valid_token ) {
			// It is the CI system deploying content. Allow.
            // Force authentication as Super Admin (ID 1)
            wp_set_current_user( 1 );
			return $result;
		}

		// Super Admin Bypass (Admins can bypass lockdown for UI operations)
        if ( current_user_can( 'manage_options' ) ) {
            return $result;
        }
		
		// Block everything else with clear message explaining the Git-First policy.
		return new WP_Error( 
			'rest_forbidden', 
			'Git-First Architecture Enforced: Direct writes (POST/PUT/DELETE) to ' . $route . ' are disabled in WordPress. Please use the React Dashboard or commit to Git to deploy changes.', 
			array( 'status' => 403 ) 
		);
	}
}

CMS_Lockdown::get_instance();
