import client from './client';

export const rolesApi = {
    list: async () => {
        const response = await client.get('/roles/');
        return response.data;
    },

    create: async (data) => {
        const response = await client.post('/roles/', data);
        return response.data;
    },

    delete: async (roleId) => {
        const response = await client.delete(`/roles/${roleId}`);
        return response.data;
    },

    get: async (roleId) => {
        const response = await client.get(`/roles/${roleId}`);
        return response.data;
    },

    update: async (roleId, data) => {
        const response = await client.put(`/roles/${roleId}`, data);
        return response.data;
    },

    updatePrivileges: async (roleId, privilegeCodes) => {
        const response = await client.put(`/roles/${roleId}/privileges`, privilegeCodes);
        return response.data;
    },

    // Privileges
    listPrivileges: async () => {
        const response = await client.get('/roles/privileges');
        return response.data;
    },

    createPrivilege: async (data) => {
        const response = await client.post('/roles/privileges', data);
        return response.data;
    },

    deletePrivilege: async (code) => {
        const response = await client.delete(`/roles/privileges/${code}`);
        return response.data;
    },
};

export default rolesApi;
