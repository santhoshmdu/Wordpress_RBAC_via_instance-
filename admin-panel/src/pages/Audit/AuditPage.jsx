import { useState, useEffect } from 'react';
import client from '../../api/client';
import DataTable from '../../components/DataTable/DataTable';
import '../PageStyles.css';

const AuditPage = () => {
    const [logs, setLogs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('');
    const [selectedLog, setSelectedLog] = useState(null);

    useEffect(() => {
        fetchLogs();
    }, []);

    const fetchLogs = async () => {
        try {
            const response = await client.get('/audit/', { params: { limit: 200 } });
            setLogs(response.data);
        } catch (error) {
            console.error('Failed to fetch audit logs:', error);
        } finally {
            setLoading(false);
        }
    };

    const columns = [
        {
            header: 'Event Type',
            accessor: 'event_type',
            render: (v) => <span className={`badge badge-event ${v.toLowerCase()}`}>{v}</span>
        },
        {
            header: 'Actor',
            accessor: 'actor_user_id',
            render: (v) => <span className="mono actor">{v || 'SYSTEM'}</span>
        },
        {
            header: 'Resource',
            accessor: 'resource_type',
            render: (type, row) => (
                <div className="resource-cell">
                    <span className="res-type">{type}</span>
                    {row.resource_id && <span className="res-id">{row.resource_id.substring(0, 12)}...</span>}
                </div>
            )
        },
        { header: 'IP Address', accessor: 'ip_address', render: (v) => <span className="mono">{v || '-'}</span> },
        { header: 'Timestamp', accessor: 'created_at', render: (v) => new Date(v).toLocaleString() },
    ];

    const filteredLogs = filter
        ? logs.filter(log =>
            log.event_type?.toLowerCase().includes(filter.toLowerCase()) ||
            log.actor_user_id?.toLowerCase().includes(filter.toLowerCase()) ||
            log.resource_type?.toLowerCase().includes(filter.toLowerCase())
        )
        : logs;

    return (
        <div className="page">
            <header className="page-header">
                <div className="header-content">
                    <h1>📋 System Audit Logs</h1>
                    <p>Track all administrative actions, security events, and promotion activities</p>
                </div>
            </header>

            <div className="page-actions">
                <input
                    type="text"
                    placeholder="Search logs by event, actor, or resource..."
                    value={filter}
                    onChange={(e) => setFilter(e.target.value)}
                    className="filter-input search-logs"
                />
                <button className="btn btn-secondary" onClick={fetchLogs}>🔄 Refresh</button>
            </div>

            <DataTable
                columns={columns}
                data={filteredLogs}
                loading={loading}
                emptyMessage="No matching audit records found"
                actions={(row) => (
                    <button className="btn-sm btn-info" onClick={() => setSelectedLog(row)}>
                        🔍 View Data
                    </button>
                )}
            />

            {selectedLog && (
                <div className="modal-overlay">
                    <div className="modal">
                        <div className="modal-header">
                            <h2 className="modal-title">Event Metadata: {selectedLog.event_type}</h2>
                            <button className="modal-close" onClick={() => setSelectedLog(null)}>&times;</button>
                        </div>
                        <div className="modal-body">
                            <pre className="metadata-pre">
                                {JSON.stringify(selectedLog.metadata || {}, null, 2)}
                            </pre>
                            <div className="log-meta-bottom">
                                <p><strong>IP:</strong> {selectedLog.ip_address}</p>
                                <p><strong>User Agent:</strong> {selectedLog.user_agent || 'N/A'}</p>
                            </div>
                        </div>
                        <div className="modal-actions">
                            <button className="btn btn-secondary" onClick={() => setSelectedLog(null)}>Close</button>
                        </div>
                    </div>
                </div>
            )}

            <style>{`
                .search-logs { width: 400px; flex-grow: 0; }
                .badge-event { background: rgba(102, 126, 234, 0.1); color: #667eea; border: 1px solid rgba(102, 126, 234, 0.2); }
                .actor { color: #a0a0b8; }
                .resource-cell { display: flex; flex-direction: column; gap: 2px; }
                .res-type { font-weight: 600; font-size: 0.8rem; color: #fff; }
                .res-id { font-size: 0.7rem; color: #667eea; font-family: monospace; }
                .metadata-pre { background: #000; padding: 1rem; border-radius: 8px; color: #22c55e; max-height: 400px; overflow: auto; border: 1px solid #2d2d44; }
                .log-meta-bottom { margin-top: 1rem; color: #a0a0b8; font-size: 0.85rem; }
            `}</style>
        </div>
    );
};

export default AuditPage;
