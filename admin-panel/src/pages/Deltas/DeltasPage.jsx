import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { deltasApi } from '../../api/deltas';
import { workspaceApi } from '../../api/workspace';
import { useAuth } from '../../context/AuthContext';
import DataTable from '../../components/DataTable/DataTable';
import '../PageStyles.css';

const DeltasPage = () => {
    const navigate = useNavigate();
    const [deltas, setDeltas] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedDeltas, setSelectedDeltas] = useState([]);
    const [viewDelta, setViewDelta] = useState(null);
    const [deltaDetail, setDeltaDetail] = useState(null);
    const [detailLoading, setDetailLoading] = useState(false);
    const [activeTab, setActiveTab] = useState('PENDING');
    const [actionLoading, setActionLoading] = useState(null);

    const { hasPrivilege, isAdmin } = useAuth();

    useEffect(() => {
        fetchDeltas();
    }, [activeTab]);

    const fetchDeltas = async () => {
        setLoading(true);
        try {
            const params = activeTab === 'ALL' ? {} : { status: activeTab };
            const data = await deltasApi.listAll(params);
            setDeltas(data.deltas || data);
        } catch (error) {
            console.error('Failed to fetch deltas:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleCaptureChanges = async () => {
        setActionLoading('capture');
        try {
            const res = await workspaceApi.commit();
            alert(res.data?.message || res.message || 'Changes captured successfully!');
            fetchDeltas();
        } catch (error) {
            alert('Failed to capture changes: ' + (error.response?.data?.detail || error.message));
        } finally {
            setActionLoading(null);
        }
    };

    const handleViewDetails = async (delta) => {
        setViewDelta(delta);
        setDetailLoading(true);
        try {
            const detail = await deltasApi.getDetail(delta.instance_id, delta.id);
            setDeltaDetail(detail);
        } catch (error) {
            console.error('Failed to fetch delta details:', error);
            alert('Could not fetch delta details');
        } finally {
            setDetailLoading(false);
        }
    };

    const handleApprove = async (deltaId) => {
        try {
            await deltasApi.approve(deltaId);
            fetchDeltas();
            if (viewDelta?.id === deltaId) setViewDelta(null);
        } catch (error) {
            alert('Failed to approve delta: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleReject = async (deltaId, reason = null) => {
        const rejectReason = reason || prompt('Enter rejection reason:');
        if (!rejectReason && reason === null) return;
        try {
            await deltasApi.reject(deltaId, rejectReason);
            fetchDeltas();
            if (viewDelta?.id === deltaId) setViewDelta(null);
        } catch (error) {
            alert('Failed to reject delta: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleDelete = async (deltaId) => {
        if (!confirm('Are you sure you want to PERMANENTLY delete this delta record?')) return;
        try {
            await deltasApi.delete(deltaId);
            fetchDeltas();
            if (viewDelta?.id === deltaId) setViewDelta(null);
        } catch (error) {
            alert('Failed to delete delta: ' + (error.response?.data?.detail || error.message));
        }
    };

    const handleBulkApprove = async () => {
        if (selectedDeltas.length === 0) return;
        try {
            await deltasApi.bulkApprove(selectedDeltas);
            setSelectedDeltas([]);
            fetchDeltas();
            alert(`Approved ${selectedDeltas.length} changes!`);
        } catch (error) {
            console.error('Failed to bulk approve:', error);
            alert('Bulk approval failed');
        }
    };

    const columns = [
        { header: 'Instance', accessor: 'instance_id', render: (v) => <span className="instance-tag">{v}</span> },
        {
            header: 'Entity / Content',
            accessor: 'entity_type',
            render: (type, row) => (
                <div className="entity-cell">
                    <span className={`badge badge-entity`}>{type}</span>
                    <span className="entity-name">{row.entity_title || row.entity_id}</span>
                </div>
            )
        },
        {
            header: 'Change',
            accessor: 'change_type',
            render: (value) => (
                <span className={`badge badge-${value?.toLowerCase()}`}>{value}</span>
            )
        },
        { header: 'Author', accessor: 'author_user_id', render: (v) => <span className="author-tag">@ {v}</span> },
        {
            header: 'Status',
            accessor: 'status',
            render: (value) => (
                <span className={`badge badge-${value?.toLowerCase() || 'pending'}`}>{value || 'PENDING'}</span>
            )
        },
        { header: 'Created', accessor: 'created_at', render: (v) => v ? new Date(v).toLocaleString([], { dateStyle: 'short', timeStyle: 'short' }) : '-' },
    ];

    const renderActions = (delta) => (
        <div className="table-actions">
            <button className="btn-sm btn-info" onClick={() => handleViewDetails(delta)}>
                🔍 View
            </button>
            {(!delta.status || delta.status === 'PENDING') && isAdmin() && (
                <>
                    <button className="btn-sm btn-success" onClick={() => handleApprove(delta.id)}>
                        Approve
                    </button>
                    <button className="btn-sm btn-danger" onClick={() => handleReject(delta.id)}>
                        Reject
                    </button>
                </>
            )}
            {hasPrivilege('ELEVATED_ADMIN') && (
                <button className="btn-sm btn-outline-danger" onClick={() => handleDelete(delta.id)} title="Delete Record">
                    🗑️
                </button>
            )}
        </div>
    );

    return (
        <div className="page">
            <header className="page-header">
                <div className="header-content">
                    <h1>📝 Deltas</h1>
                    <p>Track and manage granular content changes awaiting review</p>
                </div>
                <div className="header-actions" style={{ display: 'flex', gap: '1rem' }}>
                    <button
                        className="btn btn-outline-primary"
                        onClick={handleCaptureChanges}
                        disabled={actionLoading === 'capture'}
                    >
                        {actionLoading === 'capture' ? '⏳ Scanning...' : '📥 Capture Workspace Changes'}
                    </button>
                    {isAdmin() && selectedDeltas.length > 0 && activeTab === 'PENDING' && (
                        <button className="btn btn-success animate-in" onClick={handleBulkApprove}>
                            ✅ Bulk Approve ({selectedDeltas.length})
                        </button>
                    )}
                </div>
            </header>

            <div className="tabs">
                <button className={`tab ${activeTab === 'PENDING' ? 'active' : ''}`} onClick={() => setActiveTab('PENDING')}>
                    ⏳ Pending Review
                </button>
                <button className={`tab ${activeTab === 'APPROVED' ? 'active' : ''}`} onClick={() => setActiveTab('APPROVED')}>
                    ✅ Approved
                </button>
                <button className={`tab ${activeTab === 'REJECTED' ? 'active' : ''}`} onClick={() => setActiveTab('REJECTED')}>
                    ❌ Rejected
                </button>
                <button className={`tab ${activeTab === 'ALL' ? 'active' : ''}`} onClick={() => setActiveTab('ALL')}>
                    🗂️ All History
                </button>
            </div>

            <DataTable
                columns={columns}
                data={deltas}
                loading={loading}
                emptyMessage={`No ${activeTab.toLowerCase()} deltas found`}
                actions={renderActions}
                selectable={isAdmin() && activeTab === 'PENDING'}
                onSelectionChange={setSelectedDeltas}
                selectedRows={selectedDeltas}
            />

            {viewDelta && (
                <div className="modal-overlay">
                    <div className="modal wide-modal">
                        <div className="modal-header">
                            <h2 className="modal-title">Delta Details #{viewDelta.id}</h2>
                            <button className="modal-close" onClick={() => { setViewDelta(null); setDeltaDetail(null); }}>&times;</button>
                        </div>
                        <div className="modal-body overflow-body">
                            {detailLoading ? (
                                <div className="loading-spinner">Loading delta content...</div>
                            ) : deltaDetail ? (
                                <div className="delta-detail-content-v2">
                                    <div className="detail-meta-grid">
                                        <div className="meta-item">
                                            <label>Instance ID</label>
                                            <span className="instance-tag">{deltaDetail.instance_id}</span>
                                        </div>
                                        <div className="meta-item">
                                            <label>Status</label>
                                            <span className={`badge badge-${(deltaDetail.status || 'pending').toLowerCase()}`}>{deltaDetail.status || 'PENDING'}</span>
                                        </div>
                                        <div className="meta-item">
                                            <label>Change Type</label>
                                            <span className={`badge badge-${deltaDetail.change_type.toLowerCase()}`}>{deltaDetail.change_type}</span>
                                        </div>
                                        <div className="meta-item">
                                            <label>Author</label>
                                            <span className="author-tag">@ {deltaDetail.author_user_id}</span>
                                        </div>
                                        <div className="meta-item">
                                            <label>Entity</label>
                                            <span>{deltaDetail.entity_type}: {deltaDetail.entity_id}</span>
                                        </div>
                                        <div className="meta-item">
                                            <label>Timestamp</label>
                                            <span>{new Date(deltaDetail.created_at).toLocaleString()}</span>
                                        </div>
                                    </div>

                                    <div className="diff-viewer-container">
                                        <div className="diff-header">
                                            <h4>📄 Content Diff</h4>
                                            <span className="diff-hint">Structured JSON review</span>
                                        </div>
                                        <pre className="diff-view">
                                            {JSON.stringify(deltaDetail.diff_content || deltaDetail.new_content, null, 2)}
                                        </pre>
                                    </div>

                                    {deltaDetail.status === 'REJECTED' && (
                                        <div className="reason-alert">
                                            <strong>Rejection Reason:</strong> {deltaDetail.diff_content?.rejection_reason || 'No reason provided'}
                                        </div>
                                    )}
                                </div>
                            ) : (
                                <p>Failed to load details.</p>
                            )}
                        </div>
                        <div className="modal-actions">
                            <div className="left-actions">
                                {(!deltaDetail?.status || deltaDetail?.status === 'PENDING') && isAdmin() && (
                                    <>
                                        <button className="btn btn-success" onClick={() => handleApprove(deltaDetail.id)}>✅ Approve</button>
                                        <button className="btn btn-danger" onClick={() => handleReject(deltaDetail.id)}>❌ Reject</button>
                                    </>
                                )}
                            </div>
                            <button className="btn btn-secondary" onClick={() => { setViewDelta(null); setDeltaDetail(null); }}>Close</button>
                        </div>
                    </div>
                </div>
            )}

            <style>{`
                .page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 2rem; }
                .instance-tag { background: #1e293b; padding: 0.2rem 0.5rem; border-radius: 4px; border: 1px solid #334155; font-size: 0.8rem; font-family: monospace; }
                .author-tag { color: #667eea; font-weight: 500; font-size: 0.9rem; }
                .entity-cell { display: flex; align-items: center; gap: 0.8rem; }
                .badge-entity { background: rgba(102, 126, 234, 0.1); color: #667eea; border: 1px solid rgba(102, 126, 234, 0.2); }
                .entity-name { font-weight: 500; color: #e2e8f0; }

                .tabs { display: flex; gap: 1rem; margin-bottom: 2rem; border-bottom: 1px solid #1e1e2e; padding-bottom: 1rem; }
                .tab { background: transparent; border: none; color: #a0a0b8; padding: 0.5rem 1rem; cursor: pointer; transition: 0.2s; border-radius: 6px; font-weight: 500; }
                .tab:hover { background: rgba(255,255,255,0.05); color: #fff; }
                .tab.active { background: #667eea; color: #fff; box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3); }

                .wide-modal { max-width: 900px; width: 95%; max-height: 90vh; display: flex; flex-direction: column; }
                .overflow-body { overflow-y: auto; flex-grow: 1; }
                
                .detail-meta-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.2rem; margin-bottom: 2rem; background: rgba(0,0,0,0.3); padding: 1.2rem; border-radius: 12px; }
                .meta-item { display: flex; flex-direction: column; gap: 0.4rem; }
                .meta-item label { font-size: 0.65rem; text-transform: uppercase; color: #71717a; font-weight: 600; letter-spacing: 0.05em; }
                
                .diff-viewer-container { background: #0a0a0a; border: 1px solid #1a1a2e; border-radius: 12px; overflow: hidden; }
                .diff-header { padding: 0.8rem 1.2rem; background: #161625; border-bottom: 1px solid #1a1a2e; display: flex; justify-content: space-between; align-items: center; }
                .diff-header h4 { margin: 0; font-size: 0.9rem; color: #667eea; }
                .diff-hint { font-size: 0.7rem; color: #71717a; }
                .diff-view { padding: 1.2rem; margin: 0; color: #d1d1d1; max-height: 400px; overflow-y: auto; font-size: 0.85rem; line-height: 1.6; }

                .reason-alert { margin-top: 1.5rem; padding: 1rem; background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.2); border-radius: 8px; color: #ef4444; font-size: 0.9rem; }

                .animate-in { animation: slideIn 0.3s ease-out; }
                @keyframes slideIn { from { transform: translateY(-10px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }

                /* Common status badge colors */
                .badge-create { background: rgba(34, 197, 94, 0.2); color: #22c55e; }
                .badge-update { background: rgba(59, 130, 246, 0.2); color: #3b82f6; }
                .badge-delete { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
                .badge-approved { background: rgba(34, 197, 94, 0.2); color: #22c55e; }
                .badge-rejected { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
                .badge-pending { background: rgba(156, 163, 175, 0.2); color: #9ca3af; }
            `}</style>
        </div>
    );
};

export default DeltasPage;
