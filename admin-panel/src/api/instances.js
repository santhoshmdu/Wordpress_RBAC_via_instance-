import client from './client';

export const instancesApi = {
    list: async (instanceType = null) => {
        const params = instanceType ? { instance_type: instanceType } : {};
        const response = await client.get('/instances/', { params });
        return response.data;
    },

    create: async (data) => {
        const response = await client.post('/instances/', data);
        return response.data;
    },

    get: async (instanceId) => {
        const response = await client.get(`/instances/${instanceId}`);
        return response.data;
    },

    update: async (instanceId, data) => {
        const response = await client.put(`/instances/${instanceId}`, data);
        return response.data;
    },

    archive: async (instanceId) => {
        const response = await client.delete(`/instances/${instanceId}`);
        return response.data;
    },

    getStats: async () => {
        const response = await client.get('/instances/stats/overview');
        return response.data;
    },

    getInstanceStats: async (instanceId) => {
        const response = await client.get(`/instances/${instanceId}/stats`);
        return response.data;
    },
};

export default instancesApi;
