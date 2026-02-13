import client from './client';

export const authApi = {
    // Login - POST /auth/token
    login: async (email, password) => {
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);
        const response = await client.post('/auth/token', formData, {
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        });
        return response.data;
    },

    // Register - POST /auth/register
    register: async (data) => {
        const response = await client.post('/auth/register', data);
        return response.data;
    },

    // Forgot Password - POST /auth/forgot-password
    forgotPassword: async (email) => {
        const response = await client.post('/auth/forgot-password', { email });
        return response.data;
    },

    // Reset Password - POST /auth/reset-password
    resetPassword: async (token, newPassword) => {
        const response = await client.post('/auth/reset-password', { token, new_password: newPassword });
        return response.data;
    },

    // Activate Account - POST /auth/activate
    activateAccount: async (token) => {
        const response = await client.post('/auth/activate', { token });
        return response.data;
    },

    // WP Validate Credentials - POST /auth/wp-validate
    wpValidateCredentials: async (email, password) => {
        const response = await client.post('/auth/wp-validate', { email, password });
        return response.data;
    },

    // Check Privilege - POST /auth/check-privilege
    checkPrivilege: async (privilege) => {
        const response = await client.post('/auth/check-privilege', { privilege });
        return response.data;
    },

    // Validate Token - POST /auth/validate-token
    validateToken: async () => {
        const response = await client.post('/auth/validate-token');
        return response.data;
    },

    // Get WP Session Token - GET /auth/wp-session-token
    getWpSessionToken: async () => {
        const response = await client.get('/auth/wp-session-token');
        return response.data;
    },

    // Validate WP SSO Token - POST /auth/wp-sso-validate
    wpSsoValidate: async (token) => {
        const response = await client.post('/auth/wp-sso-validate', { token });
        return response.data;
    },

    // Setup MFA - POST /auth/mfa/setup
    mfaSetup: async () => {
        const response = await client.post('/auth/mfa/setup');
        return response.data;
    },

    // Verify MFA - POST /auth/mfa/verify
    mfaVerify: async (code) => {
        const response = await client.post('/auth/mfa/verify', { code });
        return response.data;
    },

    // Disable MFA - POST /auth/mfa/disable
    mfaDisable: async (code) => {
        const response = await client.post('/auth/mfa/disable', { code });
        return response.data;
    },

    // Get Current User - GET /auth/me
    me: async () => {
        const response = await client.get('/auth/me');
        return response.data;
    },
};

export default authApi;
