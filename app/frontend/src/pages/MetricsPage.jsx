import React, { useState, useEffect } from 'react';
import { Activity, BarChart2, ShieldCheck, CheckCircle2 } from 'lucide-react';

export default function MetricsPage() {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/api/metrics')
      .then((res) => res.json())
      .then((data) => {
        setMetrics(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return <div className="card" style={{ textAlign: 'center', padding: '48px' }}>Loading evaluation metrics...</div>;
  }

  if (!metrics) {
    return <div className="card" style={{ textAlign: 'center', padding: '48px' }}>Failed to load evaluation metrics.</div>;
  }

  const { overall_accuracy, macro_metrics, referable_dr_metrics, per_class_metrics } = metrics;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="card">
        <h2 className="card-title"><Activity size={22} color="var(--brand-accent)" /> Model Performance Metrics</h2>
        <p className="card-subtitle">
          Prototype performance metrics evaluated against validation dataset. (ResNet-18 trained on APTOS 2019 dataset).
        </p>

        {/* Top Summary Cards */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginTop: '16px' }}>
          <div style={{ background: '#f8fafc', padding: '16px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
            <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>OVERALL ACCURACY</div>
            <div style={{ fontSize: '32px', fontWeight: 800, color: 'var(--brand-primary)', margin: '4px 0' }}>
              {(overall_accuracy * 100).toFixed(2)}%
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>5-class severity accuracy</div>
          </div>

          <div style={{ background: '#f8fafc', padding: '16px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
            <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>REFERABLE SENSITIVITY</div>
            <div style={{ fontSize: '32px', fontWeight: 800, color: '#059669', margin: '4px 0' }}>
              {(referable_dr_metrics?.sensitivity * 100).toFixed(2)}%
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>True Positive Rate for Level 2+</div>
          </div>

          <div style={{ background: '#f8fafc', padding: '16px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
            <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>REFERABLE SPECIFICITY</div>
            <div style={{ fontSize: '32px', fontWeight: 800, color: '#0284c7', margin: '4px 0' }}>
              {(referable_dr_metrics?.specificity * 100).toFixed(2)}%
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>True Negative Rate for Level 0-1</div>
          </div>

          <div style={{ background: '#f8fafc', padding: '16px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
            <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>MACRO F1 SCORE</div>
            <div style={{ fontSize: '32px', fontWeight: 800, color: 'var(--brand-primary)', margin: '4px 0' }}>
              {(macro_metrics?.f1_score * 100).toFixed(2)}%
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Unweighted mean F1</div>
          </div>
        </div>
      </div>

      {/* Confusion Matrix Visualization */}
      <div className="card">
        <h3 className="card-title"><BarChart2 size={20} color="var(--brand-accent)" /> Confusion Matrix & Per-Class Performance</h3>
        <p className="card-subtitle">Detailed breakdown across all 5 Diabetic Retinopathy severity levels.</p>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px', marginTop: '16px' }}>
          <div>
            <img
              src="/static/results/confusion_matrix.png"
              alt="Confusion Matrix"
              style={{ width: '100%', borderRadius: '8px', border: '1px solid var(--border-light)' }}
            />
          </div>

          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px', textAlign: 'left' }}>
              <thead>
                <tr style={{ background: '#f8fafc', borderBottom: '2px solid var(--border-light)' }}>
                  <th style={{ padding: '8px' }}>Class / Severity</th>
                  <th style={{ padding: '8px' }}>Precision</th>
                  <th style={{ padding: '8px' }}>Recall</th>
                  <th style={{ padding: '8px' }}>F1-Score</th>
                </tr>
              </thead>
              <tbody>
                {per_class_metrics && Object.entries(per_class_metrics).map(([key, val]) => (
                  <tr key={key} style={{ borderBottom: '1px solid var(--border-light)' }}>
                    <td style={{ padding: '8px', fontWeight: 600 }}>{key.replace('class_', '')}</td>
                    <td style={{ padding: '8px' }}>{(val.precision * 100).toFixed(1)}%</td>
                    <td style={{ padding: '8px' }}>{(val.recall * 100).toFixed(1)}%</td>
                    <td style={{ padding: '8px', fontWeight: 600 }}>{(val.f1_score * 100).toFixed(1)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
