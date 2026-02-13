import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { dashboardApi } from '../api/dashboard';
import { instancesApi } from '../api/instances';
import { workspaceApi } from '../api/workspace';
import './Dashboard.css';

const Dashboard = () => {
    const navigate = useNavigate();
    const { user, isSuperAdmin, isAdmin } = useAuth();
    const [stats, setStats] = useState(null);
    const [pendingReview, setPendingReview] = useState([]);
    const [myChanges, setMyChanges] = useState([]);
    const [instanceStats, setInstanceStats] = useState(null);
    const [workspace, setWorkspace] = useState(null);
    const [loading, setLoading] = useState(true);
    const [actionLoading, setActionLoading] = useState(null);

    useEffect(() => {
        fetchDashboardData();
    }, []);

    const fetchDashboardData = async () => {
        setLoading(true);
        try {
            const [statsData, instanceData, wsData, reviewData] = await Promise.all([
                dashboardApi.getStats().catch(() => null),
                instancesApi.getStats().catch(() => null),
                workspaceApi.getStatus().catch(() => null),
                isAdmin() ? dashboardApi.getPendingReview().catch(() => []) : Promise.resolve([]),
            ]);

            setStats(statsData);
            setInstanceStats(instanceData);
            setWorkspace(wsData);
            setPendingReview(reviewData || []);
        } catch (error) {
            console.error('Failed to fetch dashboard data:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleAutoProvision = async () => {
        setActionLoading('provision');
        try {
            await workspaceApi.autoProvision();
            await fetchDashboardData();
        } catch (error) {
            alert('Provisioning failed: ' + (error.response?.data?.detail || error.message));
        } finally {
            setActionLoading(null);
        }
    };

    const handleLaunch = async () => {
        setActionLoading('launch');
        try {
            await workspaceApi.launch();
            await fetchDashboardData();
        } catch (error) {
            alert('Launch failed');
        } finally {
            setActionLoading(null);
        }
    };

    const handleStop = async () => {
        setActionLoading('stop');
        try {
            await workspaceApi.stop();
            await fetchDashboardData();
        } catch (error) {
            alert('Stop failed');
        } finally {
            setActionLoading(null);
        }
    };

    const handleCommit = async () => {
        setActionLoading('commit');
        try {
            const res = await workspaceApi.commit();
            alert(res.data?.message || 'Changes committed successfully!');
            await fetchDashboardData();
        } catch (error) {
            alert('Commit failed: ' + (error.response?.data?.detail || error.message));
        } finally {
            setActionLoading(null);
        }
    };

    const handleOpenWP = async () => {
        if (!workspace?.url) {
            alert('Workspace URL not available. Please launch or provision first.');
            return;
        }

        setActionLoading('openwp');
        try {
            // Get SSO token from backend
            const { authApi } = await import('../api/auth');
            const ssoData = await authApi.getWpSessionToken();

            if (ssoData.token) {
                // Build URL with SSO token
                let wpUrl = workspace.url;
                if (!wpUrl.endsWith('/')) wpUrl += '/';
                wpUrl += 'wp-admin/?rbac_sso=' + ssoData.token;
                window.open(wpUrl, '_blank');
            } else {
                // Fallback: open without SSO
                let wpUrl = workspace.url;
                if (!wpUrl.includes('wp-admin')) {
                    wpUrl = wpUrl.endsWith('/') ? wpUrl + 'wp-admin/' : wpUrl + '/wp-admin/';
                }
                window.open(wpUrl, '_blank');
            }
        } catch (error) {
            console.error('SSO token error:', error);
            // Fallback: open without SSO
            let wpUrl = workspace.url;
            if (!wpUrl.includes('wp-admin')) {
                wpUrl = wpUrl.endsWith('/') ? wpUrl + 'wp-admin/' : wpUrl + '/wp-admin/';
            }
            window.open(wpUrl, '_blank');
        } finally {
            setActionLoading(null);
        }
    };

    const refreshWorkspaceStatus = async () => {
        try {
            const wsData = await workspaceApi.getStatus();
            setWorkspace(wsData);
        } catch (error) {
            console.error('Failed to refresh status');
        }
    };

    if (loading && !stats) {
        return <div className="loading-container">Loading Dashboard...</div>;
    }

    return (
        <div className="dashboard-page">
            <header className="dashboard-header">
                <h1>Welcome, {user?.full_name || 'Admin'}</h1>
                <p>RBAC Content Governance Center</p>
            </header>

            <section className="workspace-card">
                <div className="workspace-header">
                    <div className="ws-title-group">
                        <h2>🛠️ Your User Workspace</h2>
                        <span className={`ws-status-badge status-${workspace?.status || 'inactive'}`}>
                            {workspace?.status?.toUpperCase() || 'NOT PROVISIONED'}
                        </span>
                    </div>
                </div>

                <div className="workspace-body">
                    <div className="ws-info">
                        <div className="info-item">
                            <label>Internal ID</label>
                            <span>{user?.id || '—'}</span>
                        </div>
                        <div className="info-item">
                            <label>Domain</label>
                            <span>{workspace?.url ? new URL(workspace.url).hostname : 'No active workspace'}</span>
                        </div>
                    </div>

                    <div className="workspace-actions">
                        <button
                            className="ws-btn ws-btn-primary"
                            onClick={handleAutoProvision}
                            disabled={actionLoading === 'provision'}
                            title="Create your private WordPress instance"
                        >
                            {actionLoading === 'provision' ? '⏳' : '🚀'} Auto-Provision
                        </button>

                        <button
                            className="ws-btn ws-btn-secondary"
                            onClick={handleLaunch}
                            disabled={actionLoading === 'launch'}
                            title="Start your instance containers"
                        >
                            {actionLoading === 'launch' ? '⏳' : '▶️'} Launch
                        </button>

                        <button
                            className="ws-btn ws-btn-success"
                            onClick={handleOpenWP}
                            disabled={!workspace?.url || workspace?.status === 'stopped' || actionLoading === 'openwp'}
                            title="Open WordPress Admin with SSO"
                        >
                            {actionLoading === 'openwp' ? '⏳' : '🌐'} Open WP
                        </button>

                        <button
                            className="ws-btn ws-btn-warning"
                            onClick={handleCommit}
                            disabled={actionLoading === 'commit'}
                            title="Sync local changes to staging (Upload)"
                        >
                            {actionLoading === 'commit' ? '⏳' : '💾'} Commit Changes
                        </button>

                        <button
                            className="ws-btn ws-btn-danger"
                            onClick={handleStop}
                            disabled={actionLoading === 'stop'}
                            title="Shut down local containers"
                        >
                            {actionLoading === 'stop' ? '⏳' : '⏹️'} Stop
                        </button>

                        <button
                            className="ws-btn ws-btn-outline"
                            onClick={refreshWorkspaceStatus}
                        >
                            🔄 Refresh Status
                        </button>
                    </div>
                </div>
            </section>

            <div className="stats-grid">
                {instanceStats && (
                    <>
                        <div className="stat-card clickable" onClick={() => navigate('/instances')}>
                            <div className="stat-icon">🖥️</div>
                            <div className="stat-content">
                                <span className="stat-value">{instanceStats.total || 0}</span>
                                <span className="stat-label">Total Instances</span>
                            </div>
                            <div className="stat-arrow">→</div>
                        </div>
                        <div className="stat-card">
                            <div className="stat-icon">✅</div>
                            <div className="stat-content">
                                <span className="stat-value">{instanceStats.active_count || 0}</span>
                                <span className="stat-label">Active</span>
                            </div>
                        </div>
                    </>
                )}
                {stats && (
                    <>
                        <div className="stat-card clickable" onClick={() => navigate('/deltas')}>
                            <div className="stat-icon">📝</div>
                            <div className="stat-content">
                                <span className="stat-value">{stats.deltas?.by_status?.PENDING || 0}</span>
                                <span className="stat-label">Pending Deltas (Needs Review)</span>
                            </div>
                            <div className="stat-arrow">→</div>
                        </div>
                        <div className="stat-card clickable" onClick={() => navigate('/promotions')}>
                            <div className="stat-icon">📸</div>
                            <div className="stat-content">
                                <span className="stat-value">{stats.snapshots?.pending || 0}</span>
                                <span className="stat-label">Pending Snapshots (Needs Build/Deploy)</span>
                            </div>
                            <div className="stat-arrow">→</div>
                        </div>
                    </>
                )}
            </div>

            <div className="dashboard-sections">
                {isAdmin() && pendingReview.length > 0 && (
                    <section className="dashboard-section">
                        <div className="section-header">
                            <h2>⏳ Pending Review</h2>
                            <button className="btn-link" onClick={() => navigate('/deltas')}>View All</button>
                        </div>
                        <div className="pending-list">
                            {pendingReview.slice(0, 5).map((item, index) => (
                                <div key={index} className="pending-item">
                                    <div className="item-main">
                                        <span className={`badge badge-${item.change_type?.toLowerCase()}`}>{item.change_type}</span>
                                        <span className="pending-title">{item.entity_title || `Item ${item.entity_id}`}</span>
                                    </div>
                                    <span className="pending-type">{item.entity_type}</span>
                                    <span className="pending-author">@ {item.author_user_id}</span>
                                    <button className="btn-sm btn-info" onClick={() => navigate('/deltas')}>Review</button>
                                </div>
                            ))}
                        </div>
                    </section>
                )}

                <section className="dashboard-section pipeline-section">
                    <h2>🚀 Core Workflow Pipeline</h2>
                    <div className="pipeline-grid">
                        <div className="pipeline-step">
                            <div className="step-number">1</div>
                            <div className="step-info">
                                <h3>Capture (Upload)</h3>
                                <p>Sync local workspace changes to the central DB.</p>
                                <button className="btn-sm btn-primary" onClick={handleCommit}>Capture Now</button>
                            </div>
                        </div>
                        <div className="pipeline-connector">→</div>
                        <div className="pipeline-step">
                            <div className="step-number">2</div>
                            <div className="step-info">
                                <h3>Build Snapshot</h3>
                                <p>Bundle approved changes into a release package.</p>
                                <button className="btn-sm btn-secondary" onClick={() => navigate('/snapshots')}>Go to Build</button>
                            </div>
                        </div>
                        <div className="pipeline-connector">→</div>
                        <div className="pipeline-step">
                            <div className="step-number">3</div>
                            <div className="step-info">
                                <h3>Deploy (Promote)</h3>
                                <p>Push snapshots to Main Test or Live production.</p>
                                <button className="btn-sm btn-success" onClick={() => navigate('/promotions')}>Go to Deploy</button>
                            </div>
                        </div>
                    </div>
                </section>
            </div>
        </div>
    );
};

export default Dashboard;
