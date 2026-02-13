import client from './client';

export const promotionsApi = {
    pendingReview: async () => {
        const response = await client.get('/promotions/pending-review');
        return response.data;
    },

    review: async (snapshotId, action, reason = null) => {
        const response = await client.post(`/promotions/${snapshotId}/review`, { action, reason });
        return response.data;
    },

    promoteToMainTest: async (snapshotId, force = false) => {
        const response = await client.post(`/promotions/user-to-main-test/${snapshotId}`, { force });
        return response.data;
    },

    readyForLive: async () => {
        const response = await client.get('/promotions/ready-for-live');
        return response.data;
    },

    promoteToLive: async (snapshotId, confirmationCode) => {
        const response = await client.post(`/promotions/main-test-to-live/${snapshotId}`, { confirmation_code: confirmationCode });
        return response.data;
    },

    rollback: async (targetSnapshotId, confirmationCode) => {
        const response = await client.post('/promotions/rollback', { target_snapshot_id: targetSnapshotId, confirmation_code: confirmationCode });
        return response.data;
    },

    history: async (limit = 50) => {
        const response = await client.get('/promotions/history', { params: { limit } });
        return response.data;
    },

    liveHistory: async (limit = 20) => {
        const response = await client.get('/promotions/live-history', { params: { limit } });
        return response.data;
    },
};

export default promotionsApi;
