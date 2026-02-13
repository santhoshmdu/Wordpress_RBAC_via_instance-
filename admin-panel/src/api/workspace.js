import client from './client';

export const workspaceApi = {
    // Launch/provision a new workspace
    launch: async () => {
        const response = await client.post('/workspace/launch');
        return response.data;
    },

    // Get workspace status
    getStatus: async () => {
        const response = await client.get('/workspace/status');
        return response.data;
    },

    // Alias for getStatus to match some older code if any
    status: async () => {
        const response = await client.get('/workspace/status');
        return response.data;
    },

    // Auto-provision (check if exists, create if not)
    autoProvision: async () => {
        const response = await client.post('/workspace/auto-provision');
        return response.data;
    },

    // Stop workspace
    stop: async () => {
        const response = await client.post('/workspace/stop');
        return response.data;
    },

    // Commit changes
    commit: async () => {
        const response = await client.post('/workspace/commit');
        return response.data;
    },
};

export default workspaceApi;
