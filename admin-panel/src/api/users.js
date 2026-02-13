import client from './client';

export const usersApi = {
    list: async (skip = 0, limit = 100) => {
        const response = await client.get('/users/', { params: { skip, limit } });
        return response.data;
    },

    create: async (data) => {
        const response = await client.post('/users/', data);
        return response.data;
    },

    me: async () => {
        const response = await client.get('/users/me');
        return response.data;
    },

    approve: async (userId) => {
        const response = await client.patch(`/users/${userId}/approve`);
        return response.data;
    },

    delete: async (userId) => {
        const response = await client.delete(`/users/${userId}`);
        return response.data;
    },

    update: async (userId, data) => {
        const response = await client.put(`/users/${userId}`, data);
        return response.data;
    },
};

export default usersApi;
