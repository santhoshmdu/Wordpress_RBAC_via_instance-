import { useState, useEffect } from 'react';
import { rolesApi } from '../../api/roles';
import { useAuth } from '../../context/AuthContext';
import DataTable from '../../components/DataTable/DataTable';
import '../PageStyles.css';

const RolesPage = () => {
    const [roles, setRoles] = useState([]);
    const [privileges, setPrivileges] = useState([]);
    const [loading, setLoading] = useState(true);
    const [modalOpen, setModalOpen] = useState(false);
    const [editingRole, setEditingRole] = useState(null);
    const [formData, setFormData] = useState({
        id: '',
        name: '',
        description: '',
        privileges: []
    });
    const [activeTab, setActiveTab] = useState('roles');
    const { hasPrivilege } = useAuth();

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [rolesData, privsData] = await Promise.all([
                rolesApi.list(),
                rolesApi.listPrivileges(),
            ]);
            setRoles(rolesData);
            setPrivileges(privsData);
        } catch (error) {
            console.error('Failed to fetch roles:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleOpenModal = (role = null) => {
        if (role) {
            setEditingRole(role);
            setFormData({
                id: role.id,
                name: role.name,
                description: role.description || '',
                privileges: role.privileges?.map(p => p.code) || []
            });
        } else {
            setEditingRole(null);
            setFormData({
                id: '',
                name: '',
                description: '',
                privileges: []
            });
        }
        setModalOpen(true);
    };

    const handleCloseModal = () => {
        setModalOpen(false);
        setEditingRole(null);
    };

    const handleFormSubmit = async (e) => {
        e.preventDefault();
        try {
            if (editingRole) {
                // Update - the current backend implementation has PUT /{role_id}
                // We'll update both details and privileges
                await rolesApi.update(editingRole.id, formData);
            } else {
                // Create
                await rolesApi.create({
                    ...formData,
                    is_system_role: false
                });
            }
            fetchData();
            handleCloseModal();
        } catch (error) {
            alert('Error: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handlePrivilegeToggle = (privCode) => {
        setFormData(prev => {
            const privs = prev.privileges.includes(privCode)
                ? prev.privileges.filter(code => code !== privCode)
                : [...prev.privileges, privCode];
            return { ...prev, privileges: privs };
        });
    };

    const handleDelete = async (roleId) => {
        if (!confirm('Are you sure you want to delete this role?')) return;
        try {
            await rolesApi.delete(roleId);
            fetchData();
        } catch (error) {
            console.error('Failed to delete role:', error);
        }
    };

    // Group privileges by resource
    const groupedPrivileges = privileges.reduce((acc, priv) => {
        const resource = priv.resource || 'OTHER';
        if (!acc[resource]) acc[resource] = [];
        acc[resource].push(priv);
        return acc;
    }, {});

    const columns = [
        { header: 'ID', accessor: 'id' },
        { header: 'Name', accessor: 'name' },
        { header: 'Description', accessor: 'description' },
        {
            header: 'Privileges',
            accessor: 'privileges',
            render: (privs) => (
                <span className="priv-count">{privs?.length || 0} assigned</span>
            )
        },
        {
            header: 'System',
            accessor: 'is_system_role',
            render: (value) => value ? <span className="badge badge-active">Yes</span> : '-'
        },
    ];

    const renderActions = (role) => (
        <div className="table-actions">
            <button className="btn-sm btn-info" onClick={() => handleOpenModal(role)}>
                ✏️ Edit
            </button>
            {!role.is_system_role && hasPrivilege('ROLE_DELETE') && (
                <button className="btn-sm btn-danger" onClick={() => handleDelete(role.id)}>
                    🗑️ Del
                </button>
            )}
        </div>
    );

    return (
        <div className="page">
            <header className="page-header">
                <div className="header-content">
                    <h1>🔑 Roles & Privileges</h1>
                    <p>Manage roles and their associated privileges ({privileges.length} total privileges)</p>
                </div>
                {hasPrivilege('ROLE_CREATE') && (
                    <button className="btn btn-primary" onClick={() => handleOpenModal()}>
                        ➕ New Role
                    </button>
                )}
            </header>

            <div className="tabs">
                <button className={`tab ${activeTab === 'roles' ? 'active' : ''}`} onClick={() => setActiveTab('roles')}>
                    Roles ({roles.length})
                </button>
                <button className={`tab ${activeTab === 'privileges' ? 'active' : ''}`} onClick={() => setActiveTab('privileges')}>
                    All Privileges ({privileges.length})
                </button>
            </div>

            {activeTab === 'roles' && (
                <DataTable
                    columns={columns}
                    data={roles}
                    loading={loading}
                    actions={renderActions}
                />
            )}

            {activeTab === 'privileges' && (
                <div className="privileges-by-resource">
                    {Object.entries(groupedPrivileges).sort().map(([resource, privs]) => (
                        <section key={resource} className="privilege-group">
                            <h3 className="resource-header">{resource}</h3>
                            <div className="privileges-grid">
                                {privs.map(priv => (
                                    <div key={priv.code} className="privilege-card">
                                        <span className="priv-code">{priv.code}</span>
                                        <span className="priv-action">{priv.action}</span>
                                        <span className="priv-desc">{priv.description}</span>
                                    </div>
                                ))}
                            </div>
                        </section>
                    ))}
                </div>
            )}

            {modalOpen && (
                <div className="modal-overlay">
                    <div className="modal wide-modal">
                        <div className="modal-header">
                            <h2 className="modal-title">{editingRole ? 'Edit Role' : 'Create New Role'}</h2>
                            <button className="modal-close" onClick={handleCloseModal}>&times;</button>
                        </div>
                        <form onSubmit={handleFormSubmit}>
                            <div className="form-row">
                                <div className="form-group">
                                    <label>Role ID (Internal)</label>
                                    <input
                                        type="text"
                                        value={formData.id}
                                        onChange={e => setFormData({ ...formData, id: e.target.value.toUpperCase().replace(/\s/g, '_') })}
                                        disabled={!!editingRole}
                                        placeholder="ROLE_ADMIN"
                                        required
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Role Name (Display)</label>
                                    <input
                                        type="text"
                                        value={formData.name}
                                        onChange={e => setFormData({ ...formData, name: e.target.value })}
                                        required
                                        disabled={editingRole?.is_system_role}
                                    />
                                </div>
                            </div>
                            <div className="form-group">
                                <label>Description</label>
                                <textarea
                                    value={formData.description}
                                    onChange={e => setFormData({ ...formData, description: e.target.value })}
                                    rows="2"
                                    disabled={editingRole?.is_system_role}
                                />
                            </div>

                            <div className="form-group">
                                <label>Privileges Assignment</label>
                                <div className="privileges-picker">
                                    {Object.entries(groupedPrivileges).sort().map(([resource, privs]) => (
                                        <div key={resource} className="picker-resource-group">
                                            <h4>{resource}</h4>
                                            <div className="picker-grid">
                                                {privs.map(priv => (
                                                    <label key={priv.code} className="priv-checkbox">
                                                        <input
                                                            type="checkbox"
                                                            checked={formData.privileges.includes(priv.code)}
                                                            onChange={() => handlePrivilegeToggle(priv.code)}
                                                        />
                                                        <span title={priv.description}>{priv.action}</span>
                                                    </label>
                                                ))}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            <div className="modal-actions">
                                <button type="button" className="btn btn-secondary" onClick={handleCloseModal}>Cancel</button>
                                <button type="submit" className="btn btn-primary">
                                    {editingRole ? 'Update Role' : 'Create Role'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            <style>{`
                .page-header { display: flex; justify-content: space-between; align-items: flex-start; }
                .privileges-by-resource { display: flex; flex-direction: column; gap: 1.5rem; }
                .privilege-group { background: rgba(26, 26, 46, 0.8); border: 1px solid #2d2d44; border-radius: 12px; padding: 1.25rem; }
                .resource-header { margin: 0 0 1rem; color: #667eea; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; border-bottom: 1px solid #2d2d44; padding-bottom: 0.5rem; }
                .privileges-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 0.75rem; }
                .privilege-card { display: flex; flex-direction: column; padding: 0.75rem; background: rgba(0, 0, 0, 0.2); border-radius: 8px; border-left: 3px solid #667eea; }
                .priv-code { color: #e0e0e0; font-family: monospace; font-size: 0.85rem; font-weight: 600; }
                .priv-action { color: #667eea; font-size: 0.7rem; text-transform: uppercase; margin: 0.25rem 0; }
                .priv-desc { color: #a0a0b8; font-size: 0.8rem; }
                .table-actions { display: flex; gap: 0.5rem; }
                .btn-sm { padding: 0.25rem 0.5rem; font-size: 0.75rem; border-radius: 4px; border: none; cursor: pointer; }
                .btn-info { background: #0ea5e9; color: white; }
                .wide-modal { max-width: 800px; width: 90%; }
                .privileges-picker { max-height: 400px; overflow-y: auto; background: #0f0f0f; border: 1px solid #2d2d44; border-radius: 8px; padding: 1rem; display: flex; flex-direction: column; gap: 1.5rem; }
                .picker-resource-group h4 { margin: 0 0 0.5rem; color: #667eea; font-size: 0.8rem; text-transform: uppercase; }
                .picker-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(130px, 1fr)); gap: 0.5rem; }
                .priv-checkbox { display: flex; align-items: center; gap: 0.5rem; color: #e0e0e0; font-size: 0.85rem; cursor: pointer; }
                textarea { width: 100%; background: #0f0f0f; border: 1px solid #2d2d44; border-radius: 8px; color: #e0e0e0; padding: 0.5rem; font-family: inherit; resize: vertical; }
                .btn-secondary { background: #374151; color: white; }
            `}</style>
        </div>
    );
};

export default RolesPage;
