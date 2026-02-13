import { useState, useEffect } from 'react';
import { instancesApi } from '../../api/instances';
import { usersApi } from '../../api/users';
import { useAuth } from '../../context/AuthContext';
import DataTable from '../../components/DataTable/DataTable';
import '../PageStyles.css';

const InstancesPage = () => {
    const [instances, setInstances] = useState([]);
    const [users, setUsers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('all');
    const [modalOpen, setModalOpen] = useState(false);
    const [editingInstance, setEditingInstance] = useState(null);
    const [formData, setFormData] = useState({
        id: '',
        instance_type: 'USER_WORKSPACE',
        owner_user_id: '',
        base_url: '',
        wp_database: '',
        status: 'ACTIVE'
    });

    const { hasPrivilege, isSuperAdmin } = useAuth();

    useEffect(() => {
        fetchInstances();
        if (hasPrivilege('INSTANCE_CREATE') || hasPrivilege('INSTANCE_EDIT')) {
            fetchUsers();
        }
    }, [filter]);

    const fetchInstances = async () => {
        setLoading(true);
        try {
            const type = filter === 'all' ? null : filter;
            const data = await instancesApi.list(type);
            setInstances(data.instances || data);
        } catch (error) {
            console.error('Failed to fetch instances:', error);
        } finally {
            setLoading(false);
        }
    };

    const fetchUsers = async () => {
        try {
            const data = await usersApi.list();
            setUsers(data);
        } catch (error) {
            console.error('Failed to fetch users:', error);
        }
    };

    const handleOpenModal = (instance = null) => {
        if (instance) {
            setEditingInstance(instance);
            setFormData({
                id: instance.id,
                instance_type: instance.instance_type,
                owner_user_id: instance.owner_user_id || '',
                base_url: instance.base_url,
                wp_database: instance.wp_database,
                status: instance.status
            });
        } else {
            setEditingInstance(null);
            setFormData({
                id: '',
                instance_type: 'USER_WORKSPACE',
                owner_user_id: '',
                base_url: '',
                wp_database: '',
                status: 'ACTIVE'
            });
        }
        setModalOpen(true);
    };

    const handleCloseModal = () => {
        setModalOpen(false);
        setEditingInstance(null);
    };

    const handleFormSubmit = async (e) => {
        e.preventDefault();
        try {
            if (editingInstance) {
                await instancesApi.update(editingInstance.id, formData);
            } else {
                await instancesApi.create(formData);
            }
            fetchInstances();
            handleCloseModal();
        } catch (error) {
            alert('Error: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleArchive = async (instanceId) => {
        if (!confirm('Are you sure you want to archive this instance?')) return;
        try {
            await instancesApi.archive(instanceId);
            fetchInstances();
        } catch (error) {
            console.error('Failed to archive instance:', error);
        }
    };

    const columns = [
        { header: 'ID', accessor: 'id' },
        {
            header: 'Type',
            accessor: 'instance_type',
            render: (value) => (
                <span className={`badge badge-${value?.toLowerCase()}`}>{value}</span>
            )
        },
        { header: 'Owner', accessor: 'owner_user_id', render: (v) => v || '-' },
        { header: 'Base URL', accessor: 'base_url' },
        { header: 'Database', accessor: 'wp_database' },
        {
            header: 'Status',
            accessor: 'status',
            render: (value) => (
                <span className={`badge badge-${value?.toLowerCase()}`}>{value}</span>
            )
        },
    ];

    const renderActions = (instance) => (
        <div className="table-actions">
            {hasPrivilege('INSTANCE_EDIT') && (
                <button className="btn-sm btn-info" onClick={() => handleOpenModal(instance)}>
                    ✏️ Edit
                </button>
            )}
            {instance.status === 'ACTIVE' && hasPrivilege('INSTANCE_ARCHIVE') && (
                <button className="btn-sm btn-warning" onClick={() => handleArchive(instance.id)}>
                    📦 Archive
                </button>
            )}
        </div>
    );

    return (
        <div className="page">
            <header className="page-header">
                <div className="header-content">
                    <h1>🖥️ Instances</h1>
                    <p>Manage CMS instances and workspaces</p>
                </div>
                {hasPrivilege('INSTANCE_CREATE') && (
                    <button className="btn btn-primary" onClick={() => handleOpenModal()}>
                        ➕ New Instance
                    </button>
                )}
            </header>

            <div className="tabs">
                <button className={`tab ${filter === 'all' ? 'active' : ''}`} onClick={() => setFilter('all')}>
                    All
                </button>
                <button className={`tab ${filter === 'USER_WORKSPACE' ? 'active' : ''}`} onClick={() => setFilter('USER_WORKSPACE')}>
                    User Workspaces
                </button>
                <button className={`tab ${filter === 'MAIN_TEST' ? 'active' : ''}`} onClick={() => setFilter('MAIN_TEST')}>
                    Main Test
                </button>
                {isSuperAdmin() && (
                    <button className={`tab ${filter === 'LIVE' ? 'active' : ''}`} onClick={() => setFilter('LIVE')}>
                        Live
                    </button>
                )}
            </div>

            <DataTable
                columns={columns}
                data={instances}
                loading={loading}
                emptyMessage="No instances found"
                actions={renderActions}
            />

            {modalOpen && (
                <div className="modal-overlay">
                    <div className="modal">
                        <div className="modal-header">
                            <h2 className="modal-title">{editingInstance ? 'Edit Instance' : 'Create New Instance'}</h2>
                            <button className="modal-close" onClick={handleCloseModal}>&times;</button>
                        </div>
                        <form onSubmit={handleFormSubmit}>
                            <div className="form-group">
                                <label>Instance ID</label>
                                <input
                                    type="text"
                                    value={formData.id}
                                    onChange={e => setFormData({ ...formData, id: e.target.value })}
                                    disabled={!!editingInstance}
                                    placeholder="e.g., u-admin"
                                    required
                                />
                            </div>
                            <div className="form-group">
                                <label>Instance Type</label>
                                <select
                                    value={formData.instance_type}
                                    onChange={e => setFormData({ ...formData, instance_type: e.target.value })}
                                    disabled={!!editingInstance}
                                >
                                    <option value="USER_WORKSPACE">User Workspace</option>
                                    <option value="MAIN_TEST">Main Test</option>
                                    <option value="LIVE">Live</option>
                                </select>
                            </div>
                            {formData.instance_type === 'USER_WORKSPACE' && (
                                <div className="form-group">
                                    <label>Owner User</label>
                                    <select
                                        value={formData.owner_user_id}
                                        onChange={e => setFormData({ ...formData, owner_user_id: e.target.value })}
                                        required
                                    >
                                        <option value="">Select a user...</option>
                                        {users.map(u => (
                                            <option key={u.id} value={u.id}>{u.display_name} ({u.email})</option>
                                        ))}
                                    </select>
                                </div>
                            )}
                            <div className="form-group">
                                <label>Base URL</label>
                                <input
                                    type="text"
                                    value={formData.base_url}
                                    onChange={e => setFormData({ ...formData, base_url: e.target.value })}
                                    placeholder="e.g., /u-admin/"
                                    required
                                />
                            </div>
                            <div className="form-group">
                                <label>WP Database</label>
                                <input
                                    type="text"
                                    value={formData.wp_database}
                                    onChange={e => setFormData({ ...formData, wp_database: e.target.value })}
                                    placeholder="e.g., rbac_db_u_admin"
                                    required
                                />
                            </div>
                            {editingInstance && (
                                <div className="form-group">
                                    <label>Status</label>
                                    <select
                                        value={formData.status}
                                        onChange={e => setFormData({ ...formData, status: e.target.value })}
                                    >
                                        <option value="ACTIVE">ACTIVE</option>
                                        <option value="STOPPED">STOPPED</option>
                                        <option value="SUSPENDED">SUSPENDED</option>
                                        <option value="ARCHIVED">ARCHIVED</option>
                                    </select>
                                </div>
                            )}
                            <div className="modal-actions">
                                <button type="button" className="btn btn-secondary" onClick={handleCloseModal}>Cancel</button>
                                <button type="submit" className="btn btn-primary">
                                    {editingInstance ? 'Update Instance' : 'Create Instance'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            <style>{`
                .page-header { display: flex; justify-content: space-between; align-items: flex-start; }
                .table-actions { display: flex; gap: 0.5rem; }
                .btn-sm { padding: 0.25rem 0.5rem; font-size: 0.75rem; border-radius: 4px; border: none; cursor: pointer; }
                .btn-info { background: #0ea5e9; color: white; }
                .btn-warning { background: #f59e0b; color: white; }
                .badge-user_workspace { background: rgba(102, 126, 234, 0.2); color: #667eea; }
                .badge-main_test { background: rgba(251, 191, 36, 0.2); color: #fbbf24; }
                .badge-live { background: rgba(34, 197, 94, 0.2); color: #22c55e; }
                .badge-archived { background: rgba(156, 163, 175, 0.2); color: #9ca3af; }
                .badge-stopped { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
                .btn-secondary { background: #374151; color: white; }
            `}</style>
        </div>
    );
};

export default InstancesPage;
