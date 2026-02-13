import { useState, useEffect } from 'react';
import { usersApi } from '../../api/users';
import { rolesApi } from '../../api/roles';
import { instancesApi } from '../../api/instances';
import client from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DataTable from '../../components/DataTable/DataTable';
import '../PageStyles.css';

const UsersPage = () => {
    const [users, setUsers] = useState([]);
    const [allRoles, setAllRoles] = useState([]);
    const [instances, setInstances] = useState([]);
    const [loading, setLoading] = useState(true);
    const [modalOpen, setModalOpen] = useState(false);
    const [editingUser, setEditingUser] = useState(null);
    const [formData, setFormData] = useState({
        email: '',
        display_name: '',
        password: '',
        status: 'ACTIVE',
        roles: []
    });

    const { hasPrivilege, user: currentUser } = useAuth();

    useEffect(() => {
        fetchData();
        fetchRoles();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [usersData, instancesData] = await Promise.all([
                usersApi.list(),
                instancesApi.list('USER_WORKSPACE').catch(() => ({ instances: [] })),
            ]);
            setUsers(usersData);
            setInstances(instancesData.instances || instancesData || []);
        } catch (error) {
            console.error('Failed to fetch data:', error);
        } finally {
            setLoading(false);
        }
    };

    const fetchRoles = async () => {
        try {
            const roles = await rolesApi.list();
            setAllRoles(roles);
        } catch (error) {
            console.error('Failed to fetch roles:', error);
        }
    };

    const handleOpenModal = (user = null) => {
        if (user) {
            setEditingUser(user);
            setFormData({
                email: user.email,
                display_name: user.display_name,
                password: '', // Don't show password for editing
                status: user.status,
                roles: user.roles.map(r => r.id)
            });
        } else {
            setEditingUser(null);
            setFormData({
                email: '',
                display_name: '',
                password: '',
                status: 'ACTIVE',
                roles: []
            });
        }
        setModalOpen(true);
    };

    const handleCloseModal = () => {
        setModalOpen(false);
        setEditingUser(null);
    };

    const handleFormSubmit = async (e) => {
        e.preventDefault();
        try {
            if (editingUser) {
                // Update
                const updateData = {
                    display_name: formData.display_name,
                    status: formData.status,
                    roles: formData.roles
                };
                await usersApi.update(editingUser.id, updateData);
            } else {
                // Create
                await usersApi.create(formData);
            }
            fetchData();
            handleCloseModal();
        } catch (error) {
            alert('Error: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleRoleToggle = (roleId) => {
        setFormData(prev => {
            const roles = prev.roles.includes(roleId)
                ? prev.roles.filter(id => id !== roleId)
                : [...prev.roles, roleId];
            return { ...prev, roles };
        });
    };

    const handleApprove = async (userId) => {
        try {
            await usersApi.approve(userId);
            fetchData();
        } catch (error) {
            console.error('Failed to approve user:', error);
        }
    };

    const handleDelete = async (userId) => {
        if (!confirm('Are you sure you want to delete this user?')) return;
        try {
            await usersApi.delete(userId);
            fetchData();
        } catch (error) {
            console.error('Failed to delete user:', error);
        }
    };

    const handleOpenWP = async (userId) => {
        const userInstance = instances.find(i => i.owner_user_id === userId);
        if (!userInstance) {
            alert('No workspace found for this user. Create one first.');
            return;
        }

        try {
            const response = await client.get('/auth/wp-session-token');
            const { redirect_url } = response.data;
            const wpUrl = `${userInstance.base_url}${redirect_url}`;
            window.open(wpUrl, '_blank');
        } catch (error) {
            window.open(userInstance.base_url, '_blank');
        }
    };

    const getUserInstance = (userId) => {
        return instances.find(i => i.owner_user_id === userId);
    };

    const columns = [
        { header: 'Email', accessor: 'email' },
        { header: 'Display Name', accessor: 'display_name' },
        {
            header: 'Status',
            accessor: 'status',
            render: (value) => (
                <span className={`badge badge-${value?.toLowerCase()}`}>{value}</span>
            )
        },
        {
            header: 'Roles',
            accessor: 'roles',
            render: (roles) => (
                <div className="roles-list">
                    {roles?.map(r => (
                        <span key={r.id} className="role-badge">{r.name}</span>
                    )) || '-'}
                </div>
            )
        },
        {
            header: 'Privs',
            accessor: 'roles',
            render: (roles) => {
                const uniquePrivs = new Set();
                roles?.forEach(role => {
                    role.privileges?.forEach(p => uniquePrivs.add(p.code || p));
                });
                return <span className="priv-count-badge">{uniquePrivs.size}</span>;
            }
        },
        {
            header: 'Workspace',
            accessor: 'id',
            render: (userId) => {
                const instance = getUserInstance(userId);
                return instance ? (
                    <span className="badge badge-active">Active</span>
                ) : (
                    <span className="badge badge-pending">None</span>
                );
            }
        },
        { header: 'Created', accessor: 'created_at', render: (v) => v ? new Date(v).toLocaleDateString() : '-' },
    ];

    const renderActions = (user) => (
        <div className="table-actions">
            {getUserInstance(user.id) && (
                <button className="btn-sm btn-primary" onClick={() => handleOpenWP(user.id)} title="Open WordPress">
                    🌐 WP
                </button>
            )}
            {hasPrivilege('USER_EDIT') && (
                <button className="btn-sm btn-info" onClick={() => handleOpenModal(user)}>
                    ✏️ Edit
                </button>
            )}
            {user.status === 'PENDING' && hasPrivilege('USER_APPROVE') && (
                <button className="btn-sm btn-success" onClick={() => handleApprove(user.id)}>
                    ✅ Approve
                </button>
            )}
            {hasPrivilege('USER_DELETE') && user.id !== currentUser?.id && (
                <button className="btn-sm btn-danger" onClick={() => handleDelete(user.id)}>
                    🗑️ Del
                </button>
            )}
        </div>
    );

    return (
        <div className="page">
            <header className="page-header">
                <div className="header-content">
                    <h1>👥 Users Management</h1>
                    <p>Manage user accounts, permissions, and WordPress workspaces</p>
                </div>
                {hasPrivilege('USER_CREATE') && (
                    <button className="btn btn-primary" onClick={() => handleOpenModal()}>
                        ➕ New User
                    </button>
                )}
            </header>

            <div className="stats-row">
                <div className="mini-stat">
                    <span className="mini-stat-value">{users.length}</span>
                    <span className="mini-stat-label">Total Users</span>
                </div>
                <div className="mini-stat">
                    <span className="mini-stat-value">{users.filter(u => u.status === 'ACTIVE').length}</span>
                    <span className="mini-stat-label">Active</span>
                </div>
                <div className="mini-stat">
                    <span className="mini-stat-value">{instances.length}</span>
                    <span className="mini-stat-label">Workspaces</span>
                </div>
            </div>

            <DataTable
                columns={columns}
                data={users}
                loading={loading}
                emptyMessage="No users found"
                actions={renderActions}
            />

            {modalOpen && (
                <div className="modal-overlay">
                    <div className="modal">
                        <div className="modal-header">
                            <h2 className="modal-title">{editingUser ? 'Edit User' : 'Create New User'}</h2>
                            <button className="modal-close" onClick={handleCloseModal}>&times;</button>
                        </div>
                        <form onSubmit={handleFormSubmit}>
                            <div className="form-group">
                                <label>Email Address</label>
                                <input
                                    type="email"
                                    value={formData.email}
                                    onChange={e => setFormData({ ...formData, email: e.target.value })}
                                    disabled={!!editingUser}
                                    required
                                />
                            </div>
                            <div className="form-group">
                                <label>Display Name</label>
                                <input
                                    type="text"
                                    value={formData.display_name}
                                    onChange={e => setFormData({ ...formData, display_name: e.target.value })}
                                    required
                                />
                            </div>
                            {!editingUser && (
                                <div className="form-group">
                                    <label>Password</label>
                                    <input
                                        type="password"
                                        value={formData.password}
                                        onChange={e => setFormData({ ...formData, password: e.target.value })}
                                        required
                                    />
                                </div>
                            )}
                            <div className="form-group">
                                <label>Status</label>
                                <select
                                    value={formData.status}
                                    onChange={e => setFormData({ ...formData, status: e.target.value })}
                                >
                                    <option value="ACTIVE">ACTIVE</option>
                                    <option value="PENDING">PENDING</option>
                                    <option value="SUSPENDED">SUSPENDED</option>
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Roles</label>
                                <div className="roles-selector">
                                    {allRoles.map(role => (
                                        <label key={role.id} className="role-checkbox">
                                            <input
                                                type="checkbox"
                                                checked={formData.roles.includes(role.id)}
                                                onChange={() => handleRoleToggle(role.id)}
                                            />
                                            {role.name}
                                        </label>
                                    ))}
                                </div>
                            </div>
                            <div className="modal-actions">
                                <button type="button" className="btn btn-secondary" onClick={handleCloseModal}>Cancel</button>
                                <button type="submit" className="btn btn-primary">
                                    {editingUser ? 'Save Changes' : 'Create User'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            <style>{`
                .page-header { display: flex; justify-content: space-between; align-items: flex-start; }
                .stats-row { display: flex; gap: 1rem; margin-bottom: 1.5rem; }
                .mini-stat { background: rgba(26, 26, 46, 0.8); border: 1px solid #2d2d44; border-radius: 8px; padding: 1rem 1.5rem; flex: 1; }
                .mini-stat-value { font-size: 1.5rem; font-weight: 700; color: #667eea; }
                .mini-stat-label { font-size: 0.8rem; color: #a0a0b8; }
                .roles-list { display: flex; flex-wrap: wrap; gap: 0.25rem; }
                .role-badge { background: rgba(102, 126, 234, 0.15); color: #667eea; padding: 0.2rem 0.5rem; border-radius: 4px; font-size: 0.75rem; }
                .table-actions { display: flex; gap: 0.5rem; }
                .btn-sm { padding: 0.25rem 0.5rem; font-size: 0.75rem; border-radius: 4px; border: none; cursor: pointer; }
                .btn-info { background: #0ea5e9; color: white; }
                .roles-selector { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; max-height: 150px; overflow-y: auto; padding: 0.5rem; background: #0f0f0f; border-radius: 8px; border: 1px solid #2d2d44; }
                .role-checkbox { display: flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; color: #e0e0e0; cursor: pointer; }
                .btn-secondary { background: #374151; color: white; }
            `}</style>
        </div>
    );
};

export default UsersPage;
