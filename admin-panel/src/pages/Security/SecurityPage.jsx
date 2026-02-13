import { useState, useEffect } from 'react';
import client from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DataTable from '../../components/DataTable/DataTable';
import '../PageStyles.css';

const SecurityPage = () => {
    const [policies, setPolicies] = useState({});
    const [ipPolicies, setIpPolicies] = useState([]);
    const [rateLimits, setRateLimits] = useState([]);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);

    // New entity state
    const [showIpModal, setShowIpModal] = useState(false);
    const [newIp, setNewIp] = useState({ mode: 'ALLOW', cidr: '', description: '', is_active: true });

    const [showRateModal, setShowRateModal] = useState(false);
    const [newRate, setNewRate] = useState({ scope: 'API', limit: 100, window_seconds: 60 });

    const { hasPrivilege } = useAuth();

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            const [policyData, ipData, rateData] = await Promise.all([
                client.get('/security/policies').then(r => r.data).catch(() => ({})),
                client.get('/security/ip-policies').then(r => r.data).catch(() => []),
                client.get('/security/rate-limits').then(r => r.data).catch(() => []),
            ]);
            setPolicies(policyData);
            setIpPolicies(ipData);
            setRateLimits(rateData);
        } catch (error) {
            console.error('Failed to fetch security data:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleUpdatePolicies = async (e) => {
        e.preventDefault();
        setSaving(true);
        try {
            await client.put('/security/policies', policies);
            alert('✅ Security policy updated successfully!');
        } catch (error) {
            alert('Update failed: ' + (error.response?.data?.detail || error.message));
        } finally {
            setSaving(false);
        }
    };

    const handleAddIpPolicy = async (e) => {
        e.preventDefault();
        try {
            await client.post('/security/ip-policies', newIp);
            setShowIpModal(false);
            setNewIp({ mode: 'ALLOW', cidr: '', description: '', is_active: true });
            fetchData();
        } catch (error) {
            alert('Failed to add IP policy: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleAddRateLimit = async (e) => {
        e.preventDefault();
        try {
            await client.post('/security/rate-limits', newRate);
            setShowRateModal(false);
            setNewRate({ scope: 'API', limit: 100, window_seconds: 60 });
            fetchData();
        } catch (error) {
            alert('Failed to add rate limit: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleDeleteIpPolicy = async (id) => {
        if (!confirm('Delete this IP policy?')) return;
        try {
            await client.delete(`/security/ip-policies/${id}`);
            fetchData();
        } catch (error) {
            console.error('Delete failed:', error);
        }
    };

    const handleDeleteRateLimit = async (id) => {
        if (!confirm('Delete this rate limit?')) return;
        try {
            await client.delete(`/security/rate-limits/${id}`);
            fetchData();
        } catch (error) {
            console.error('Delete failed:', error);
        }
    };

    const ipColumns = [
        {
            header: 'Mode',
            accessor: 'mode',
            render: (v) => <span className={`badge badge-${v.toLowerCase()}`}>{v}</span>
        },
        { header: 'CIDR Range', accessor: 'cidr', render: (v) => <code className="cidr">{v}</code> },
        { header: 'Description', accessor: 'description' },
        {
            header: 'Status',
            accessor: 'is_active',
            render: (v) => (
                <span className={`status-dot ${v ? 'active' : 'inactive'}`}>
                    {v ? 'Active' : 'Disabled'}
                </span>
            )
        },
    ];

    const rateColumns = [
        { header: 'Scope', accessor: 'scope', render: (v) => <strong>{v}</strong> },
        { header: 'Request Limit', accessor: 'limit' },
        { header: 'Window', accessor: 'window_seconds', render: (v) => `${v}s` },
    ];

    if (loading) return <div className="loading">🛡️ Loading security configuration...</div>;

    return (
        <div className="page">
            <header className="page-header">
                <div className="header-content">
                    <h1>🛡️ Security Settings</h1>
                    <p>Global security policies, network access, and API rate limiting</p>
                </div>
            </header>

            <div className="security-dashboard">
                {/* Policy Form */}
                <section className="card security-card">
                    <div className="card-header">
                        <h2 className="card-title">Password & Session Policies</h2>
                        <button
                            type="submit"
                            form="policy-form"
                            className="btn btn-primary"
                            disabled={saving}
                        >
                            {saving ? 'Saving...' : '💾 Save Changes'}
                        </button>
                    </div>
                    <form id="policy-form" onSubmit={handleUpdatePolicies} className="policy-form">
                        <div className="form-grid">
                            <div className="form-group">
                                <label>Min Password Length</label>
                                <input
                                    type="number"
                                    value={policies.password_min_length || 8}
                                    onChange={e => setPolicies({ ...policies, password_min_length: parseInt(e.target.value) })}
                                />
                            </div>
                            <div className="form-group">
                                <label>Password History</label>
                                <input
                                    type="number"
                                    value={policies.password_history_size || 5}
                                    onChange={e => setPolicies({ ...policies, password_history_size: parseInt(e.target.value) })}
                                />
                            </div>
                            <div className="form-group">
                                <label>Password Expiry (Days)</label>
                                <input
                                    type="number"
                                    value={policies.password_expiry_days || 90}
                                    onChange={e => setPolicies({ ...policies, password_expiry_days: parseInt(e.target.value) })}
                                />
                            </div>
                            <div className="form-group">
                                <label>Lockout Threshold (Attempts)</label>
                                <input
                                    type="number"
                                    value={policies.lockout_threshold || 5}
                                    onChange={e => setPolicies({ ...policies, lockout_threshold: parseInt(e.target.value) })}
                                />
                            </div>
                            <div className="form-group">
                                <label>Lockout Duration (Min)</label>
                                <input
                                    type="number"
                                    value={policies.lockout_duration_minutes || 30}
                                    onChange={e => setPolicies({ ...policies, lockout_duration_minutes: parseInt(e.target.value) })}
                                />
                            </div>
                            <div className="form-group">
                                <label>Session Timeout (Min)</label>
                                <input
                                    type="number"
                                    value={policies.session_timeout_minutes || 60}
                                    onChange={e => setPolicies({ ...policies, session_timeout_minutes: parseInt(e.target.value) })}
                                />
                            </div>
                            <div className="form-group checkbox-group">
                                <label className="checkbox-label">
                                    <input
                                        type="checkbox"
                                        checked={policies.mfa_required_for_admin || false}
                                        onChange={e => setPolicies({ ...policies, mfa_required_for_admin: e.target.checked })}
                                    />
                                    MFA Required for Administrators
                                </label>
                            </div>
                        </div>
                    </form>
                </section>

                <div className="security-grid">
                    {/* IP Whitelisting */}
                    <section className="card security-card">
                        <div className="card-header">
                            <h2 className="card-title">Network IP Policies</h2>
                            <button className="btn btn-outline" onClick={() => setShowIpModal(true)}>➕ Add IP Range</button>
                        </div>
                        <DataTable
                            columns={ipColumns}
                            data={ipPolicies}
                            emptyMessage="No IP restrictions configured"
                            actions={(row) => (
                                <button className="btn-sm btn-outline-danger" onClick={() => handleDeleteIpPolicy(row.id)}>🗑️</button>
                            )}
                        />
                    </section>

                    {/* Rate Limits */}
                    <section className="card security-card">
                        <div className="card-header">
                            <h2 className="card-title">API Rate Limits</h2>
                            <button className="btn btn-outline" onClick={() => setShowRateModal(true)}>➕ Configure Limit</button>
                        </div>
                        <DataTable
                            columns={rateColumns}
                            data={rateLimits}
                            emptyMessage="Using system defaults"
                            actions={(row) => (
                                <button className="btn-sm btn-outline-danger" onClick={() => handleDeleteRateLimit(row.id)}>🗑️</button>
                            )}
                        />
                    </section>
                </div>
            </div>

            {/* Modals */}
            {showIpModal && (
                <div className="modal-overlay">
                    <div className="modal">
                        <div className="modal-header">
                            <h2 className="modal-title">Add IP Policy</h2>
                            <button className="modal-close" onClick={() => setShowIpModal(false)}>&times;</button>
                        </div>
                        <form onSubmit={handleAddIpPolicy}>
                            <div className="modal-body">
                                <div className="form-group">
                                    <label>Action Mode</label>
                                    <select value={newIp.mode} onChange={e => setNewIp({ ...newIp, mode: e.target.value })}>
                                        <option value="ALLOW">Allow (Whitelist)</option>
                                        <option value="DENY">Deny (Blacklist)</option>
                                    </select>
                                </div>
                                <div className="form-group">
                                    <label>IP range (CIDR)</label>
                                    <input
                                        type="text"
                                        placeholder="e.g., 192.168.1.0/24"
                                        value={newIp.cidr}
                                        onChange={e => setNewIp({ ...newIp, cidr: e.target.value })}
                                        required
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Description</label>
                                    <input
                                        type="text"
                                        value={newIp.description}
                                        onChange={e => setNewIp({ ...newIp, description: e.target.value })}
                                    />
                                </div>
                            </div>
                            <div className="modal-actions">
                                <button type="button" className="btn btn-secondary" onClick={() => setShowIpModal(false)}>Cancel</button>
                                <button type="submit" className="btn btn-primary">Add Policy</button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {showRateModal && (
                <div className="modal-overlay">
                    <div className="modal">
                        <div className="modal-header">
                            <h2 className="modal-title">Configure Rate Limit</h2>
                            <button className="modal-close" onClick={() => setShowRateModal(false)}>&times;</button>
                        </div>
                        <form onSubmit={handleAddRateLimit}>
                            <div className="modal-body">
                                <div className="form-group">
                                    <label>Endpoint Scope</label>
                                    <input
                                        type="text"
                                        placeholder="e.g., /api/login, /api/snapshots"
                                        value={newRate.scope}
                                        onChange={e => setNewRate({ ...newRate, scope: e.target.value })}
                                        required
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Request Limit</label>
                                    <input
                                        type="number"
                                        value={newRate.limit}
                                        onChange={e => setNewRate({ ...newRate, limit: parseInt(e.target.value) })}
                                        required
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Time Window (Seconds)</label>
                                    <input
                                        type="number"
                                        value={newRate.window_seconds}
                                        onChange={e => setNewRate({ ...newRate, window_seconds: parseInt(e.target.value) })}
                                        required
                                    />
                                </div>
                            </div>
                            <div className="modal-actions">
                                <button type="button" className="btn btn-secondary" onClick={() => setShowRateModal(false)}>Cancel</button>
                                <button type="submit" className="btn btn-primary">Add Limit</button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            <style>{`
                .security-dashboard { display: flex; flex-direction: column; gap: 2rem; }
                .security-card { background: rgba(15, 15, 25, 0.7); border: 1px solid #2d2d44; }
                .card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; }
                
                .form-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 1.5rem; }
                .checkbox-group { grid-column: 1 / -1; margin-top: 1rem; }
                .checkbox-label { display: flex; align-items: center; gap: 0.75rem; color: #667eea; font-weight: 500; cursor: pointer; }
                
                .security-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }
                @media (max-width: 1024px) { .security-grid { grid-template-columns: 1fr; } }
                
                .cidr { background: #000; padding: 0.2rem 0.5rem; border-radius: 4px; color: #667eea; font-size: 0.9rem; }
                .status-dot { display: flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; }
                .status-dot:before { content: ''; width: 8px; height: 8px; border-radius: 50%; }
                .status-dot.active:before { background: #22c55e; box-shadow: 0 0 8px #22c55e; }
                .status-dot.inactive:before { background: #ef4444; }
                
                .btn-outline { background: transparent; border: 1px solid #667eea; color: #667eea; font-size: 0.8rem; }
                .btn-outline:hover { background: rgba(102, 126, 234, 0.1); }
            `}</style>
        </div>
    );
};

export default SecurityPage;
