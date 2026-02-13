import client from './client';

export const dashboardApi = {
    getStats: async () => {
        const response = await client.get('/dashboard/stats');
        return response.data;
    },

    getPendingReview: async () => {
        const response = await client.get('/dashboard/pending-review');
        return response.data;
    },

    getMyChanges: async () => {
        const response = await client.get('/dashboard/my-changes');
        return response.data;
    },
};

export default dashboardApi;
