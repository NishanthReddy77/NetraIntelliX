import React, { useState, useEffect } from 'react';
import { Search, Filter, RefreshCw, FileText, ArrowRight } from 'lucide-react';

export default function HistoryPage({ onSelectResult }) {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [qualityFilter, setQualityFilter] = useState('');
  const [referableFilter, setReferableFilter] = useState('');

  const fetchHistory = async () => {
    setLoading(true);
    try {
      let url = '/api/history?';
      if (searchTerm) url += `search=${encodeURIComponent(searchTerm)}&`;
      if (qualityFilter) url += `quality=${encodeURIComponent(qualityFilter)}&`;
      if (referableFilter !== '') url += `referable=${referableFilter}&`;

      const response = await fetch(url);
      if (!response.ok) throw new Error('Failed to fetch history');
      const data = await response.json();
      setHistory(data.history || []);
      setLoading(false);
    } catch (err) {
      setLoading(false);
      console.error(err);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, [qualityFilter, referableFilter]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchHistory();
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="card">
        <h2 className="card-title">Screening Audit History</h2>
        <p className="card-subtitle">
          Search and review previously performed retinal screening records and specialist review logs.
        </p>

        {/* Search & Filter Bar */}
        <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginBottom: '20px' }}>
          <div style={{ flex: 1, minWidth: '240px', position: 'relative' }}>
            <input
              type="text"
              placeholder="Search by Screening ID or Image ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ width: '100%', padding: '10px 12px 10px 36px', borderRadius: '8px', border: '1px solid var(--border-light)', fontSize: '14px' }}
            />
            <Search size={16} color="var(--text-muted)" style={{ position: 'absolute', left: '12px', top: '12px' }} />
          </div>

          <select
            value={qualityFilter}
            onChange={(e) => setQualityFilter(e.target.value)}
            style={{ padding: '10px 16px', borderRadius: '8px', border: '1px solid var(--border-light)', fontSize: '14px' }}
          >
            <option value="">All Quality Statuses</option>
            <option value="GRADEABLE">Gradeable Only</option>
            <option value="BORDERLINE">Borderline Only</option>
            <option value="UNUSABLE">Unusable Only</option>
          </select>

          <select
            value={referableFilter}
            onChange={(e) => setReferableFilter(e.target.value)}
            style={{ padding: '10px 16px', borderRadius: '8px', border: '1px solid var(--border-light)', fontSize: '14px' }}
          >
            <option value="">All Referable Statuses</option>
            <option value="true">Referable DR (Level 2+)</option>
            <option value="false">Non-Referable DR (Level 0-1)</option>
          </select>

          <button className="btn btn-secondary" type="button" onClick={fetchHistory}>
            <RefreshCw size={16} /> Refresh
          </button>
        </form>

        {/* History Table */}
        {loading ? (
          <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>Loading history...</div>
        ) : history.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
            No screening records found matching current criteria.
          </div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px', textAlign: 'left' }}>
              <thead>
                <tr style={{ background: '#f8fafc', borderBottom: '2px solid var(--border-light)', color: 'var(--text-muted)' }}>
                  <th style={{ padding: '12px' }}>Screening ID</th>
                  <th style={{ padding: '12px' }}>Date / Time</th>
                  <th style={{ padding: '12px' }}>Quality</th>
                  <th style={{ padding: '12px' }}>DR Severity</th>
                  <th style={{ padding: '12px' }}>Confidence</th>
                  <th style={{ padding: '12px' }}>Referable</th>
                  <th style={{ padding: '12px' }}>Review Status</th>
                  <th style={{ padding: '12px' }}>Action</th>
                </tr>
              </thead>
              <tbody>
                {history.map((item) => {
                  const q = item.quality?.status || 'N/A';
                  const pred = item.prediction;
                  const rev = item.review;
                  return (
                    <tr key={item.screening_id} style={{ borderBottom: '1px solid var(--border-light)' }}>
                      <td style={{ padding: '12px', fontWeight: 600 }}>{item.screening_id}</td>
                      <td style={{ padding: '12px', color: 'var(--text-muted)' }}>{new Date(item.timestamp).toLocaleString()}</td>
                      <td style={{ padding: '12px' }}>
                        <span className={`badge badge-${q.toLowerCase()}`}>{q}</span>
                      </td>
                      <td style={{ padding: '12px', fontWeight: 600 }}>
                        {pred ? `Level ${pred.level} (${pred.severity})` : 'N/A'}
                      </td>
                      <td style={{ padding: '12px' }}>{pred ? pred.confidence_pct : 'N/A'}</td>
                      <td style={{ padding: '12px' }}>
                        {pred ? (
                          <span className={`badge badge-referable-${pred.referable ? 'yes' : 'no'}`}>
                            {pred.referable_label}
                          </span>
                        ) : 'N/A'}
                      </td>
                      <td style={{ padding: '12px' }}>
                        <span style={{ fontWeight: 600, color: rev?.status === 'APPROVED' ? '#059669' : rev?.status === 'OVERRIDDEN' ? '#b45309' : 'var(--text-muted)' }}>
                          {rev?.status || 'PENDING'}
                        </span>
                      </td>
                      <td style={{ padding: '12px' }}>
                        <button
                          className="btn btn-secondary"
                          style={{ padding: '4px 10px', fontSize: '12px' }}
                          onClick={() => onSelectResult(item)}
                        >
                          View Result
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
