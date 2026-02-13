import { useState, useEffect } from 'react';
import { promotionsApi } from '../../api/promotions';
import { snapshotsApi } from '../../api/snapshots';
import { useAuth } from '../../context/AuthContext';
import DataTable from '../../components/DataTable/DataTable';
import '../PageStyles.css';

const PromotionsPage = () => {
    const [pendingReview, setPendingReview] = useState([]);
    const [readyForLive, setReadyForLive] = useState([]);
    const [history, setHistory] = useState([]);
    const [liveHistory, setLiveHistory] = useState([]);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState('pending');

    // ... rest of state

    const fetchLiveHistory = async () => {
        if (!isSuperAdmin()) return;
        setLoading(true);
        try {
            const data = await promotionsApi.liveHistory();
            setLiveHistory(data);
        } catch (error) {
            console.error('Failed to fetch live history:', error);
        } finally {
            setLoading(false);
        }
    };
    const [viewSnapshot, setViewSnapshot] = useState(null);
    const [snapshotDetail, setSnapshotDetail] = useState(null);
    const [detailLoading, setDetailLoading] = useState(false);

    const { isAdmin, isSuperAdmin, hasPrivilege } = useAuth();

    useEffect(() => {
        fetchData();
    }, [activeTab]);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [pending, ready, hist] = await Promise.all([
                promotionsApi.pendingReview(),
                isSuperAdmin() ? promotionsApi.readyForLive() : Promise.resolve([]),
                promotionsApi.history(),
            ]);
            setPendingReview(pending);
            setReadyForLive(ready);
            setHistory(hist);

            // If we're on the live tab, fetch that too
            if (activeTab === 'live' && isSuperAdmin()) {
                await fetchLiveHistory();
            }
        } catch (error) {
            console.error('Failed to fetch promotions:', error);
            // Don't show alert here to avoid spamming the user, but maybe show an inline error message
        } finally {
            setLoading(false);
        }
    };

    const handleViewDetails = async (snapshotId) => {
        setViewSnapshot(snapshotId);
        setDetailLoading(true);
        try {
            const detail = await snapshotsApi.get(snapshotId);
            setSnapshotDetail(detail);
        } catch (error) {
            console.error('Failed to fetch snapshot details:', error);
            alert('Failed to load snapshot details');
        } finally {
            setDetailLoading(false);
        }
    };

    const handleReview = async (snapshotId, action) => {
        const reason = action === 'reject' ? prompt('Enter rejection reason:') : null;
        if (action === 'reject' && !reason) return;
        try {
            await promotionsApi.review(snapshotId, action, reason);
            alert(`Release ${action}ed successfully!`);
            fetchData();
            setViewSnapshot(null);
        } catch (error) {
            alert('Review failed: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handlePromoteToMainTest = async (snapshotId) => {
        try {
            await promotionsApi.promoteToMainTest(snapshotId, true);
            alert('✅ Promoted to Main Test successfully!');
            fetchData();
            setViewSnapshot(null);
        } catch (error) {
            alert('Promotion failed: ' + (error.response?.data?.detail?.message || error.response?.data?.detail || error.message));
        }
    };

    const handlePromoteToLive = async (snapshotId) => {
        const code = prompt('⚠️ FINAL PRODUCTION DEPLOY: Enter confirmation code (PROMOTE_TO_LIVE) to push to LIVE:');
        if (!code) return; // User cancelled

        if (code !== 'PROMOTE_TO_LIVE') {
            alert('❌ Invalid confirmation code matching failed.');
            return;
        }

        try {
            setLoading(true);
            const res = await promotionsApi.promoteToLive(snapshotId, code);
            alert('🚀 SUCCESS: Snapshot has been promoted to LIVE production environment!');
            fetchData();
            setViewSnapshot(null);
        } catch (error) {
            const errorMsg = error.response?.data?.detail?.message || error.response?.data?.detail || error.message;
            alert('❌ Promotion to LIVE failed: ' + errorMsg);
        } finally {
            setLoading(false);
        }
    };

    const pendingColumns = [
        { header: 'Snapshot ID', accessor: 'id', render: (v) => <span title={v}>{v?.substring(0, 8)}...</span> },
        { header: 'Source Instance', accessor: 'source_instance_id' },
        { header: 'Created By', accessor: 'created_by_user_id' },
        { header: 'Delta Count', accessor: 'delta_count' },
        { header: 'Created', accessor: 'created_at', render: (v) => v ? new Date(v).toLocaleString() : '-' },
    ];

    const historyColumns = [
        { header: 'Snapshot ID', accessor: 'snapshot_id', render: (v) => <span title={v}>{v?.substring(0, 8)}...</span> },
        { header: 'Source', accessor: 'source_instance_id', render: (v) => v || '-' },
        { header: 'Target', accessor: 'target_instance_id', render: (v) => v || '-' },
        {
            header: 'Status',
            accessor: 'status',
            render: (value) => (
                <span className={`badge badge-${value?.toLowerCase()}`}>{value}</span>
            )
        },
        { header: 'Deployed By', accessor: 'deployed_by', render: (v) => v || '-' },
        { header: 'Deployed At', accessor: 'deployed_at', render: (v) => v ? new Date(v).toLocaleString() : '-' },
    ];

    const handleRollback = async (snapshotId) => {
        const code = prompt('⚠️ EMERGENCY ROLLBACK: Enter confirmation code (CONFIRM_ROLLBACK) to revert production to this state:');
        if (!code) return;

        if (code !== 'CONFIRM_ROLLBACK') {
            alert('❌ Invalid confirmation code.');
            return;
        }
        try {
            setLoading(true);
            await promotionsApi.rollback(snapshotId, code);
            alert('⏪ Production environment has been rolled back!');
            fetchData();
        } catch (error) {
            alert('Rollback failed: ' + (error.response?.data?.detail || error.message));
        } finally {
            setLoading(false);
        }
    };

    const renderHistoryActions = (row) => (
        <div className="table-actions">
            <button className="btn-sm btn-info" onClick={() => handleViewDetails(row.snapshot_id)}>
                🔍 Details
            </button>
            {isSuperAdmin() && row.status === 'DEPLOYED' && row.target_instance_id === 'live' && (
                <button className="btn-sm btn-outline-danger" onClick={() => handleRollback(row.snapshot_id)}>
                    ⏪ Rollback
                </button>
            )}
        </div>
    );

    const renderPendingActions = (snapshot) => (
        <div className="table-actions">
            <button className="btn-sm btn-info" onClick={() => handleViewDetails(snapshot.id)}>
                🔍 Details
            </button>
            {hasPrivilege('CONTENT_APPROVE') && (
                <>
                    <button className="btn-sm btn-success" onClick={() => handleReview(snapshot.id, 'approve')}>
                        Approve
                    </button>
                    <button className="btn-sm btn-danger" onClick={() => handleReview(snapshot.id, 'reject')}>
                        Reject
                    </button>
                </>
            )}
            <button className="btn-sm btn-primary" onClick={() => handlePromoteToMainTest(snapshot.id)}>
                → Main Test
            </button>
        </div>
    );

    const renderReadyActions = (snapshot) => (
        <div className="table-actions">
            <button className="btn-sm btn-info" onClick={() => handleViewDetails(snapshot.id)}>
                🔍 Details
            </button>
            {isSuperAdmin() && (
                <button className="btn-sm btn-success" onClick={() => handlePromoteToLive(snapshot.id)}>
                    🚀 Go Live
                </button>
            )}
        </div>
    );

    return (
        <div className="page">
            <header className="page-header">
                <div className="header-content">
                    <h1>🚀 Promotions</h1>
                    <p>Manage content promotion workflow and release gates</p>
                </div>
            </header>

            <div className="tabs">
                <button className={`tab ${activeTab === 'pending' ? 'active' : ''}`} onClick={() => setActiveTab('pending')}>
                    ⏳ Pending Review ({pendingReview.length})
                </button>
                {isSuperAdmin() && (
                    <button className={`tab ${activeTab === 'ready' ? 'active' : ''}`} onClick={() => setActiveTab('ready')}>
                        🚀 Ready for Live ({readyForLive.length})
                    </button>
                )}
                <button className={`tab ${activeTab === 'history' ? 'active' : ''}`} onClick={() => setActiveTab('history')}>
                    📋 Promotion Logs
                </button>
                {isSuperAdmin() && (
                    <button className={`tab ${activeTab === 'live' ? 'active' : ''}`} onClick={() => {
                        setActiveTab('live');
                        fetchLiveHistory();
                    }}>
                        🌍 Live History
                    </button>
                )}
            </div>

            {activeTab === 'pending' && (
                <DataTable
                    columns={pendingColumns}
                    data={pendingReview}
                    loading={loading}
                    emptyMessage="No snapshots pending review"
                    actions={renderPendingActions}
                />
            )}

            {activeTab === 'ready' && isSuperAdmin() && (
                <DataTable
                    columns={pendingColumns}
                    data={readyForLive}
                    loading={loading}
                    emptyMessage="No snapshots ready for live"
                    actions={renderReadyActions}
                />
            )}

            {activeTab === 'history' && (
                <DataTable
                    columns={historyColumns}
                    data={history}
                    loading={loading}
                    emptyMessage="No promotion history found"
                    actions={renderHistoryActions}
                />
            )}

            {activeTab === 'live' && isSuperAdmin() && (
                <DataTable
                    columns={[
                        { header: 'Snapshot ID', accessor: 'snapshot_id', render: (v) => <span className="mono">{v?.substring(0, 8)}</span> },
                        { header: 'Status', accessor: 'status', render: (v) => <span className={`badge badge-${v?.toLowerCase()}`}>{v}</span> },
                        { header: 'Deployed By', accessor: 'deployed_by' },
                        { header: 'Deployed At', accessor: 'deployed_at', render: (v) => new Date(v).toLocaleString() },
                    ]}
                    data={liveHistory}
                    loading={loading}
                    emptyMessage="No live deployments found"
                    actions={renderHistoryActions}
                />
            )}

            {/* Details Modal */}
            {viewSnapshot && (
                <div className="modal-overlay">
                    <div className="modal wide-modal">
                        <div className="modal-header">
                            <h2 className="modal-title">Promotion Review: {viewSnapshot.substring(0, 12)}</h2>
                            <button className="modal-close" onClick={() => setViewSnapshot(null)}>&times;</button>
                        </div>
                        <div className="modal-body">
                            {detailLoading ? (
                                <div className="loading-spinner">Fetching release details...</div>
                            ) : snapshotDetail ? (
                                <div className="promotion-review-content">
                                    <div className="detail-header-grid">
                                        <div className="header-item"><strong>Source:</strong> {snapshotDetail.source_instance_id}</div>
                                        <div className="header-item"><strong>User:</strong> {snapshotDetail.created_by_user_id}</div>
                                        <div className="header-item"><strong>Deltas:</strong> {snapshotDetail.delta_count} items</div>
                                        <div className="header-item"><strong>Status:</strong> {snapshotDetail.status}</div>
                                    </div>

                                    <div className="items-section">
                                        <h3>Included Changes</h3>
                                        <div className="snapshot-items-list">
                                            {snapshotDetail.items?.delta_ids?.map(id => (
                                                <div key={id} className="snapshot-item-card">Delta #{id}</div>
                                            ))}
                                        </div>
                                    </div>

                                    <div className="promotion-modal-actions">
                                        {activeTab === 'pending' && hasPrivilege('CONTENT_APPROVE') && (
                                            <>
                                                <button className="btn btn-success" onClick={() => handleReview(snapshotDetail.id, 'approve')}>Approve Release</button>
                                                <button className="btn btn-danger" onClick={() => handleReview(snapshotDetail.id, 'reject')}>Reject Release</button>
                                                <button className="btn btn-primary" onClick={() => handlePromoteToMainTest(snapshotDetail.id)}>Deploy to Main Test</button>
                                            </>
                                        )}
                                        {activeTab === 'ready' && isSuperAdmin() && (
                                            <button className="btn btn-success" onClick={() => handlePromoteToLive(snapshotDetail.id)}>🚀 Deploy to LIVE</button>
                                        )}
                                    </div>
                                </div>
                            ) : (
                                <p>Error loading release data.</p>
                            )}
                        </div>
                        <div className="modal-actions">
                            <button className="btn btn-secondary" onClick={() => setViewSnapshot(null)}>Close</button>
                        </div>
                    </div>
                </div>
            )}

            <style>{`
                .page-header { margin-bottom: 2rem; }
                .table-actions { display: flex; gap: 0.5rem; }
                .btn-sm { padding: 0.25rem 0.5rem; font-size: 0.75rem; border-radius: 4px; border: none; cursor: pointer; }
                .btn-info { background: #0ea5e9; color: white; }
                
                .badge-deployed { background: rgba(34, 197, 94, 0.2); color: #22c55e; }
                .badge-failed { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
                .badge-rolled_back { background: rgba(107, 114, 128, 0.2); color: #6b7280; }

                .wide-modal { max-width: 800px; width: 90%; }
                .detail-header-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; background: rgba(0,0,0,0.2); padding: 1rem; border-radius: 8px; margin-bottom: 1.5rem; }
                .items-section h3 { font-size: 1rem; color: #667eea; margin-bottom: 1rem; }
                .snapshot-items-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 0.5rem; }
                .snapshot-item-card { background: #1a1a2e; padding: 0.5rem; border-radius: 4px; font-family: monospace; font-size: 0.8rem; text-align: center; border: 1px solid #2d2d44; }
                .promotion-modal-actions { display: flex; gap: 1rem; margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #2d2d44; }
                .btn-secondary { background: #374151; color: white; }
            `}</style>
        </div>
    );
};

export default PromotionsPage;
