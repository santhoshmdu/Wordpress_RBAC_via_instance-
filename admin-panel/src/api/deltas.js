import client from './client';

export const deltasApi = {
    listByInstance: async (instanceId, params = {}) => {
        const response = await client.get(`/deltas/${instanceId}`, { params });
        return response.data;
    },

    getSummary: async (instanceId) => {
        const response = await client.get(`/deltas/${instanceId}/summary`);
        return response.data;
    },

    getDetail: async (instanceId, deltaId) => {
        const response = await client.get(`/deltas/${instanceId}/${deltaId}`);
        return response.data;
    },

    listAll: async (params = {}) => {
        const response = await client.get('/deltas/', { params });
        return response.data;
    },

    get: async (deltaId) => {
        const response = await client.get(`/deltas/${deltaId}`);
        return response.data;
    },

    update: async (deltaId, data) => {
        const response = await client.put(`/deltas/${deltaId}`, data);
        return response.data;
    },

    delete: async (deltaId) => {
        const response = await client.delete(`/deltas/${deltaId}`);
        return response.data;
    },

    approve: async (deltaId) => {
        const response = await client.post(`/deltas/${deltaId}/approve`);
        return response.data;
    },

    reject: async (deltaId, reason) => {
        const response = await client.post(`/deltas/${deltaId}/reject`, { reason });
        return response.data;
    },

    bulkApprove: async (deltaIds) => {
        const response = await client.post('/deltas/bulk-approve', { delta_ids: deltaIds });
        return response.data;
    },

    track: async (data) => {
        const response = await client.post('/deltas/track', data);
        return response.data;
    },
};

export default deltasApi;
