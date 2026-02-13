import { useState, useEffect } from 'react';
import { snapshotsApi } from '../../api/snapshots';
import { instancesApi } from '../../api/instances';
import { deltasApi } from '../../api/deltas';
import { promotionsApi } from '../../api/promotions';
import { useAuth } from '../../context/AuthContext';
import DataTable from '../../components/DataTable/DataTable';
import '../PageStyles.css';

const SnapshotsPage = () => {
    const [snapshots, setSnapshots] = useState([]);
    const [instances, setInstances] = useState([]);
    const [loading, setLoading] = useState(true);
    const [modalOpen, setModalOpen] = useState(false);
    const [buildModalOpen, setBuildModalOpen] = useState(false);
    const [selectedSnapshot, setSelectedSnapshot] = useState(null);
    const [snapshotDetail, setSnapshotDetail] = useState(null);
    const [snapshotDiff, setSnapshotDiff] = useState(null);
    const [detailLoading, setDetailLoading] = useState(false);

    // Build Snapshot State
    const [buildData, setBuildData] = useState({
        instance_id: '',
        description: '',
        delta_ids: []
    });
    const [pendingDeltas, setPendingDeltas] = useState([]);
    const [deltasLoading, setDeltasLoading] = useState(false);

    const { hasPrivilege, isAdmin } = useAuth();

    useEffect(() => {
        fetchSnapshots();
        fetchInstances();
    }, []);

    const fetchSnapshots = async () => {
        setLoading(true);
        try {
            const data = await snapshotsApi.list();
            setSnapshots(data.snapshots || data);
        } catch (error) {
            console.error('Failed to fetch snapshots:', error);
        } finally {
            setLoading(false);
        }
    };

    const fetchInstances = async () => {
        try {
            const data = await instancesApi.list('USER_WORKSPACE');
            setInstances(data.instances || data);
        } catch (error) {
            console.error('Failed to fetch instances:', error);
        }
    };

    const fetchPendingDeltas = async (instanceId) => {
        if (!instanceId) {
            setPendingDeltas([]);
            return;
        }
        setDeltasLoading(true);
        try {
            const data = await deltasApi.listByInstance(instanceId, { status: 'APPROVED' });
            // Only include deltas that aren't already in a snapshot
            const unsnapshotted = (data.deltas || data).filter(d => !d.included_in_snapshot_id);
            setPendingDeltas(unsnapshotted);
        } catch (error) {
            console.error('Failed to fetch deltas:', error);
        } finally {
            setDeltasLoading(false);
        }
    };

    const handleViewDetails = async (snapshot) => {
        setSelectedSnapshot(snapshot);
        setModalOpen(true);
        setDetailLoading(true);
        setSnapshotDiff(null); // Clear previous diff
        try {
            const [detail, diff] = await Promise.all([
                snapshotsApi.get(snapshot.id),
                snapshotsApi.getDiff(snapshot.id).catch(() => null)
            ]);
            setSnapshotDetail(detail);
            setSnapshotDiff(diff);
        } catch (error) {
            console.error('Failed to fetch snapshot details:', error);
        } finally {
            setDetailLoading(false);
        }
    };

    const handleValidate = async (snapshotId) => {
        try {
            const result = await snapshotsApi.validate(snapshotId);
            alert(result.valid ? '✅ Snapshot is valid!' : `❌ Validation Failed: ${result.issues?.join(', ')}`);
            fetchSnapshots();
        } catch (error) {
            alert('Validation error: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleBuildSnapshot = async (e) => {
        e.preventDefault();
        try {
            await snapshotsApi.build(buildData.instance_id, {
                description: buildData.description,
                delta_ids: buildData.delta_ids.length > 0 ? buildData.delta_ids : null
            });
            alert('✅ Snapshot built successfully!');
            fetchSnapshots();
            setBuildModalOpen(false);
            setBuildData({ instance_id: '', description: '', delta_ids: [] });
            setPendingDeltas([]);
        } catch (error) {
            alert('Build failed: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handlePromote = async (snapshotId) => {
        try {
            await promotionsApi.promoteToMainTest(snapshotId, true);
            alert('🚀 Snapshot promoted to Main Test!');
            fetchSnapshots();
            setModalOpen(false);
        } catch (error) {
            alert('Promotion failed: ' + (error.response?.data?.detail || error.message));
        }
    };

    const toggleDelta = (deltaId) => {
        setBuildData(prev => {
            const ids = prev.delta_ids.includes(deltaId)
                ? prev.delta_ids.filter(id => id !== deltaId)
                : [...prev.delta_ids, deltaId];
            return { ...prev, delta_ids: ids };
        });
    };

    const columns = [
        { header: 'ID', accessor: 'id', render: (v) => <span title={v} className="mono">{v?.substring(0, 8)}...</span> },
        { header: 'Source', accessor: 'source_instance_id' },
        {
            header: 'Target',
            accessor: 'target_instance_id',
            render: (v) => v ? <span className="instance-badge">{v}</span> : '-'
        },
        {
            header: 'Status',
            accessor: 'status',
            render: (value) => (
                <span className={`badge badge-${value?.toLowerCase()}`}>{value}</span>
            )
        },
        {
            header: 'Promotion',
            accessor: 'promotion_status',
            render: (value) => (
                <span className={`badge badge-${value?.toLowerCase()}`}>{value}</span>
            )
        },
        { header: 'Deltas', accessor: 'delta_count', render: (v) => <span className="count-bubble">{v}</span> },
        { header: 'Created', accessor: 'created_at', render: (v) => v ? new Date(v).toLocaleString([], { dateStyle: 'short', timeStyle: 'short' }) : '-' },
    ];

    const handleReviewSnapshot = async (snapshotId, action) => {
        try {
            await promotionsApi.review(snapshotId, action);
            alert(`Release ${action}ed!`);
            fetchSnapshots();
        } catch (error) {
            alert('Review failed: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleQuickPromote = async (snapshotId) => {
        try {
            // First approve, then promote
            await promotionsApi.review(snapshotId, 'approve');
            await promotionsApi.promoteToMainTest(snapshotId, true);
            alert('✅ Snapshot approved and promoted to Main Test!');
            fetchSnapshots();
        } catch (error) {
            alert('Quick promote failed: ' + (error.response?.data?.detail || error.message));
        }
    };

    const renderActions = (snapshot) => (
        <div className="table-actions">
            <button className="btn-sm btn-info" onClick={() => handleViewDetails(snapshot)}>
                🔍 Details
            </button>
            <button className="btn-sm btn-primary" onClick={() => handleValidate(snapshot.id)}>
                🛡️ Validate
            </button>

            {snapshot.promotion_status === 'PENDING' && hasPrivilege('CONTENT_APPROVE') && (
                <>
                    <button className="btn-sm btn-success" onClick={() => handleReviewSnapshot(snapshot.id, 'approve')}>
                        ✅ Approve
                    </button>
                    {hasPrivilege('CONTENT_DEPLOY') && (
                        <button className="btn-sm btn-purple" onClick={() => handleQuickPromote(snapshot.id)}>
                            ⚡ Approve & Promote
                        </button>
                    )}
                </>
            )}

            {snapshot.promotion_status === 'APPROVED' && hasPrivilege('CONTENT_DEPLOY') && (
                <button className="btn-sm btn-success" onClick={() => handlePromote(snapshot.id)}>
                    🚀 Promote
                </button>
            )}
        </div>
    );

    return (
        <div className="page">
            <header className="page-header">
                <div className="header-content">
                    <h1>📸 Snapshots</h1>
                    <p>Build, validate, and manage content release packages</p>
                </div>
                {hasPrivilege('CONTENT_PUBLISH') && (
                    <button className="btn btn-primary" onClick={() => setBuildModalOpen(true)}>
                        🛠️ Build Snapshot
                    </button>
                )}
            </header>

            <DataTable
                columns={columns}
                data={snapshots}
                loading={loading}
                emptyMessage="No snapshots found"
                actions={isAdmin() ? renderActions : null}
            />

            {/* Build Modal */}
            {buildModalOpen && (
                <div className="modal-overlay">
                    <div className="modal wide-modal">
                        <div className="modal-header">
                            <h2 className="modal-title">Build New Snapshot</h2>
                            <button className="modal-close" onClick={() => setBuildModalOpen(false)}>&times;</button>
                        </div>
                        <form onSubmit={handleBuildSnapshot}>
                            <div className="modal-body">
                                <div className="form-group">
                                    <label>Source Instance</label>
                                    <select
                                        value={buildData.instance_id}
                                        onChange={e => {
                                            const val = e.target.value;
                                            setBuildData({ ...buildData, instance_id: val, delta_ids: [] });
                                            fetchPendingDeltas(val);
                                        }}
                                        required
                                    >
                                        <option value="">Select instance...</option>
                                        {instances.map(i => (
                                            <option key={i.id} value={i.id}>{i.id} ({i.base_url})</option>
                                        ))}
                                    </select>
                                </div>
                                <div className="form-group">
                                    <label>Snapshot Description</label>
                                    <input
                                        type="text"
                                        value={buildData.description}
                                        onChange={e => setBuildData({ ...buildData, description: e.target.value })}
                                        placeholder="e.g., Q4 Homepage Updates"
                                        required
                                    />
                                </div>

                                <div className="form-group">
                                    <label>Deltas to Bundle (Select specific items or leave empty for all approved)</label>
                                    <div className="deltas-picker-container">
                                        {deltasLoading ? (
                                            <div className="loading-spinner small">Scanning for approved deltas...</div>
                                        ) : buildData.instance_id ? (
                                            pendingDeltas.length > 0 ? (
                                                <div className="deltas-picker">
                                                    {pendingDeltas.map(d => (
                                                        <label key={d.id} className={`delta-checkbox ${buildData.delta_ids.includes(d.id) ? 'selected' : ''}`}>
                                                            <input
                                                                type="checkbox"
                                                                checked={buildData.delta_ids.includes(d.id)}
                                                                onChange={() => toggleDelta(d.id)}
                                                            />
                                                            <div className="delta-info">
                                                                <div className="delta-top">
                                                                    <span className="delta-id">#{d.id}</span>
                                                                    <span className={`badge badge-${d.change_type.toLowerCase()}`}>{d.change_type}</span>
                                                                    <span className="delta-entity">{d.entity_type}: {d.entity_title || d.entity_id}</span>
                                                                </div>
                                                                <div className="delta-meta">
                                                                    By {d.author_user_id} on {new Date(d.created_at).toLocaleDateString()}
                                                                </div>
                                                            </div>
                                                        </label>
                                                    ))}
                                                </div>
                                            ) : (
                                                <div className="no-deltas-msg">
                                                    <p>⚠️ No <strong>Approved</strong> deltas found for this instance.</p>
                                                    <p className="hint">Changes must be approved in the <strong>Deltas</strong> tab before they can be bundled.</p>
                                                </div>
                                            )
                                        ) : (
                                            <div className="no-deltas-msg">
                                                <p>Please select a source instance above to see available changes.</p>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            </div>

                            <div className="modal-actions">
                                <button type="button" className="btn btn-secondary" onClick={() => setBuildModalOpen(false)}>Cancel</button>
                                <button type="submit" className="btn btn-primary" disabled={buildData.instance_id && pendingDeltas.length === 0}>
                                    📦 Build Release Package
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Details Modal */}
            {modalOpen && selectedSnapshot && (
                <div className="modal-overlay">
                    <div className="modal wide-modal">
                        <div className="modal-header">
                            <h2 className="modal-title">Snapshot Details</h2>
                            <button className="modal-close" onClick={() => { setModalOpen(false); setSnapshotDiff(null); }}>&times;</button>
                        </div>
                        <div className="modal-body overflow-body">
                            {detailLoading ? (
                                <div className="loading-spinner">Loading snapshot content...</div>
                            ) : snapshotDetail ? (
                                <div className="snapshot-content-v2">
                                    <div className="detail-header-grid">
                                        <div className="header-item">
                                            <label>ID</label>
                                            <span className="mono">{snapshotDetail.id}</span>
                                        </div>
                                        <div className="header-item">
                                            <label>Status</label>
                                            <span className={`badge badge-${snapshotDetail.status.toLowerCase()}`}>{snapshotDetail.status}</span>
                                        </div>
                                        <div className="header-item">
                                            <label>Promotion</label>
                                            <span className={`badge badge-${snapshotDetail.promotion_status.toLowerCase()}`}>{snapshotDetail.promotion_status}</span>
                                        </div>
                                        <div className="header-item">
                                            <label>Source</label>
                                            <span className="instance-badge">{snapshotDetail.source_instance_id}</span>
                                        </div>
                                        <div className="header-item">
                                            <label>Author</label>
                                            <span>{snapshotDetail.created_by_user_id}</span>
                                        </div>
                                        <div className="header-item">
                                            <label>Date</label>
                                            <span>{new Date(snapshotDetail.created_at).toLocaleString()}</span>
                                        </div>
                                    </div>

                                    <div className="content-tabs">
                                        <div className="tab-section">
                                            <h3>📦 Included Deltas ({snapshotDetail.delta_count})</h3>
                                            <div className="snapshot-items-grid">
                                                {snapshotDetail.items?.delta_ids?.map(id => (
                                                    <div key={id} className="snapshot-item-pill">Delta #{id}</div>
                                                ))}
                                                {snapshotDetail.delta_count === 0 && <p>No deltas in this snapshot.</p>}
                                            </div>
                                        </div>

                                        {snapshotDiff && (
                                            <div className="tab-section">
                                                <h3>🔍 Quick Content Diff</h3>
                                                <div className="mini-diff-view">
                                                    <pre>{JSON.stringify(snapshotDiff.deltas || snapshotDiff, null, 2)}</pre>
                                                </div>
                                            </div>
                                        )}

                                        {snapshotDetail.rejection_reason && (
                                            <div className="rejection-box">
                                                <h4>Rejection Reason</h4>
                                                <p>{snapshotDetail.rejection_reason}</p>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ) : (
                                <p>Failed to load snapshot details.</p>
                            )}
                        </div>
                        <div className="modal-actions">
                            <div className="left-actions">
                                {snapshotDetail?.promotion_status === 'APPROVED' && (
                                    <button className="btn btn-success" onClick={() => handlePromote(snapshotDetail.id)}>
                                        🚀 Promote to Main Test
                                    </button>
                                )}
                                <button className="btn btn-outline-primary" onClick={() => handleValidate(snapshotDetail.id)}>
                                    🛡️ Re-Validate
                                </button>
                            </div>
                            <button className="btn btn-secondary" onClick={() => { setModalOpen(false); setSnapshotDiff(null); }}>Close</button>
                        </div>
                    </div>
                </div>
            )}

            <style>{`
                .page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 2rem; }
                .mono { font-family: 'Fira Code', 'Courier New', monospace; font-size: 0.9em; color: #667eea; }
                .instance-badge { background: #1e293b; padding: 0.2rem 0.5rem; border-radius: 4px; border: 1px solid #334155; font-size: 0.85rem; }
                .count-bubble { background: #3b82f6; color: white; padding: 0.1rem 0.4rem; border-radius: 10px; font-size: 0.75rem; font-weight: bold; }
                
                .table-actions { display: flex; gap: 0.4rem; }
                .btn-sm { padding: 0.3rem 0.6rem; font-size: 0.75rem; border-radius: 6px; }
                
                .wide-modal { max-width: 900px; width: 95%; max-height: 90vh; display: flex; flex-direction: column; }
                .overflow-body { overflow-y: auto; flex-grow: 1; }
                
                .deltas-picker-container { margin-top: 0.5rem; background: #0a0a14; border: 1px solid #2d2d44; border-radius: 8px; min-height: 100px; }
                .deltas-picker { max-height: 350px; overflow-y: auto; padding: 0.5rem; }
                .delta-checkbox { display: flex; align-items: center; gap: 1rem; padding: 0.75rem; border-radius: 6px; cursor: pointer; transition: 0.2s; border: 1px solid transparent; margin-bottom: 0.5rem; }
                .delta-checkbox:hover { background: rgba(102, 126, 234, 0.1); }
                .delta-checkbox.selected { background: rgba(102, 126, 234, 0.15); border-color: #667eea; }
                .delta-checkbox input { width: 1.2rem; height: 1.2rem; cursor: pointer; }
                
                .delta-info { display: flex; flex-direction: column; gap: 0.2rem; flex-grow: 1; }
                .delta-top { display: flex; align-items: center; gap: 0.8rem; }
                .delta-id { font-weight: bold; color: #a0a0b8; font-family: monospace; }
                .delta-entity { font-weight: 500; font-size: 0.9rem; }
                .delta-meta { font-size: 0.75rem; color: #71717a; }
                
                .no-deltas-msg { padding: 2.5rem; text-align: center; color: #a0a0b8; }
                .no-deltas-msg .hint { font-size: 0.85rem; margin-top: 0.5rem; color: #71717a; }
                
                .detail-header-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5rem; background: rgba(0,0,0,0.3); padding: 1.2rem; border-radius: 12px; margin-bottom: 2rem; }
                .header-item { display: flex; flex-direction: column; gap: 0.4rem; }
                .header-item label { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.05em; color: #71717a; font-weight: 600; }
                
                .snapshot-items-grid { display: flex; flex-wrap: wrap; gap: 0.6rem; }
                .snapshot-item-pill { background: #1e1e2e; padding: 0.4rem 0.8rem; border-radius: 6px; border: 1px solid #2d2d44; font-family: monospace; font-size: 0.85rem; }
                
                .mini-diff-view { margin-top: 1rem; background: #050505; border: 1px solid #1a1a2e; border-radius: 8px; padding: 1rem; }
                .mini-diff-view pre { font-size: 0.8rem; color: #d1d1d1; max-height: 250px; overflow-y: auto; }
                
                .modal-actions { display: flex; justify-content: space-between; align-items: center; }
                .left-actions { display: flex; gap: 1rem; }
                .btn-outline-primary { background: transparent; border: 1px solid #6366f1; color: #6366f1; }
                .btn-outline-primary:hover { background: rgba(99, 102, 241, 0.1); }

                /* Existing styles, potentially updated or new ones */
                .badge-created { background: rgba(59, 130, 246, 0.2); color: #3b82f6; }
                .badge-deploying { background: rgba(251, 191, 36, 0.2); color: #fbbf24; }
                .badge-deployed { background: rgba(34, 197, 94, 0.2); color: #22c55e; }
                .badge-failed { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
                .badge-pending { background: rgba(251, 191, 36, 0.2); color: #fbbf24; }
                .badge-approved { background: rgba(34, 197, 94, 0.2); color: #22c55e; }
                .badge-rejected { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
                .badge-promoted { background: rgba(139, 92, 246, 0.2); color: #8b5cf6; }
                .badge-create { background: rgba(59, 130, 246, 0.2); color: #3b82f6; }
                .badge-update { background: rgba(251, 191, 36, 0.2); color: #fbbf24; }
                .badge-delete { background: rgba(239, 68, 68, 0.2); color: #ef4444; }

                .loading-spinner.small { font-size: 0.9rem; padding: 1rem; }
                .loading-spinner { padding: 3rem; text-align: center; color: #a0a0b8; }
                .btn-secondary { background: #374151; color: white; }
                .btn-success { background: #22c55e; color: white; }
                .btn-purple { background: #8b5cf6; color: white; }
                .btn-purple:hover { background: #7c3aed; }
            `}</style>
        </div>
    );
};

export default SnapshotsPage;
