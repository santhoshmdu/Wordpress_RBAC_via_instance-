import client from './client';

export const snapshotsApi = {
    list: async (params = {}) => {
        const response = await client.get('/snapshots/', { params });
        return response.data;
    },

    build: async (instanceId, data) => {
        const response = await client.post(`/snapshots/${instanceId}/build`, data);
        return response.data;
    },

    createPartial: async (data) => {
        const response = await client.post('/snapshots/partial', data);
        return response.data;
    },

    get: async (snapshotId) => {
        const response = await client.get(`/snapshots/${snapshotId}`);
        return response.data;
    },

    getDiff: async (snapshotId) => {
        const response = await client.get(`/snapshots/${snapshotId}/diff`);
        return response.data;
    },

    validate: async (snapshotId) => {
        const response = await client.post(`/snapshots/${snapshotId}/validate`);
        return response.data;
    },

    checkConflicts: async (snapshotId, targetInstanceId) => {
        const response = await client.post(`/snapshots/${snapshotId}/check-conflicts/${targetInstanceId}`);
        return response.data;
    },
};

export default snapshotsApi;
