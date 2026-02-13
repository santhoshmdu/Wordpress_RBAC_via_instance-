<?php
// Settings page content
if (!defined('ABSPATH')) exit;
?>
<div class="wrap">
    <h1>RBAC Integration Settings</h1>
    
    <form method="post" action="options.php">
        <?php settings_fields('wp_rbac_settings'); ?>
        <?php do_settings_sections('wp_rbac_settings'); ?>
        
        <table class="form-table">
            <tr>
                <th scope="row">
                    <label for="wp_rbac_enabled">Enable RBAC Integration</label>
                </th>
                <td>
                    <input type="checkbox" 
                           id="wp_rbac_enabled" 
                           name="wp_rbac_enabled" 
                           value="1"
                           <?php checked('1', get_option('wp_rbac_enabled', '0')); ?> />
                    <p class="description">Enable to redirect authentication to FastAPI RBAC system</p>
                </td>
            </tr>
            
            <tr>
                <th scope="row">
                    <label for="wp_rbac_fastapi_url">FastAPI URL</label>
                </th>
                <td>
                    <input type="url" 
                           id="wp_rbac_fastapi_url" 
                           name="wp_rbac_fastapi_url" 
                           value="<?php echo esc_attr(get_option('wp_rbac_fastapi_url', 'http://localhost:8000')); ?>" 
                           class="regular-text" 
                           required />
                    <p class="description">Base URL of your FastAPI backend (e.g., http://localhost:8000)</p>
                </td>
            </tr>
            
            <tr>
                <th scope="row">
                    <label for="wp_rbac_react_url">React App URL</label>
                </th>
                <td>
                    <input type="url" 
                           id="wp_rbac_react_url" 
                           name="wp_rbac_react_url" 
                           value="<?php echo esc_attr(get_option('wp_rbac_react_url', 'http://localhost:5173')); ?>" 
                           class="regular-text" 
                           required />
                    <p class="description">URL of your React admin application (e.g., http://localhost:5173)</p>
                </td>
            </tr>
            
            <tr>
                <th scope="row">
                    <label for="wp_rbac_api_key">API Key</label>
                </th>
                <td>
                    <input type="password" 
                           id="wp_rbac_api_key" 
                           name="wp_rbac_api_key" 
                           value="<?php echo esc_attr(get_option('wp_rbac_api_key', '')); ?>" 
                           class="regular-text" />
                    <p class="description">API key for authenticating with FastAPI (optional)</p>
                </td>
            </tr>
        </table>
        
        <?php submit_button(); ?>
    </form>
    
    <hr />
    
    <h2>Connection Test</h2>
    <button type="button" id="test-connection" class="button">Test Connection</button>
    <span id="connection-result" style="margin-left: 10px;"></span>
</div>

<script>
document.getElementById('test-connection').addEventListener('click', async function() {
    const resultSpan = document.getElementById('connection-result');
    resultSpan.innerHTML = '<span style="color: #666;">Testing connection...</span>';
    
    try {
        const response = await fetch(ajaxurl, {
            method: 'POST',
            headers: {'Content-Type': 'application/x-www-form-urlencoded'},
            body: 'action=wp_rbac_test_connection&nonce=<?php echo wp_create_nonce('wp_rbac_nonce'); ?>'
        });
        
        const result = await response.json();
        
        if (result.success) {
            resultSpan.innerHTML = '<span style="color: green;">✓ Connection successful!</span>';
        } else {
            resultSpan.innerHTML = '<span style="color: red;">✗ Connection failed: ' + result.data + '</span>';
        }
    } catch (error) {
        resultSpan.innerHTML = '<span style="color: red;">✗ Error: ' + error.message + '</span>';
    }
});
</script>
