import React, { useState } from 'react';
import { ShieldAlert, CheckCircle2, AlertTriangle, FileText, ArrowLeft, UserCheck, Eye, Download } from 'lucide-react';

export default function ResultPage({ result, onBack, onReviewSubmitted }) {
  const [reviewerId, setReviewerId] = useState('');
  const [reviewStatus, setReviewStatus] = useState('APPROVED');
  const [overrideLevel, setOverrideLevel] = useState(result?.prediction?.level || 0);
  const [comments, setComments] = useState('');
  const [isSubmittingReview, setIsSubmittingReview] = useState(false);
  const [reviewSuccessMsg, setReviewSuccessMsg] = useState(null);

  if (!result) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '48px' }}>
        <p>No screening result available.</p>
        <button className="btn btn-primary" onClick={onBack} style={{ marginTop: '16px' }}>Back to Screening</button>
      </div>
    );
  }

  const { screening_id, quality, prediction, explainability, lesion_evidence, review } = result;

  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    if (!reviewerId.trim()) {
      alert('Please enter a Specialist / Reviewer ID.');
      return;
    }

    setIsSubmittingReview(true);
    try {
      const response = await fetch(`/api/review/${screening_id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          reviewer_id: reviewerId,
          status: reviewStatus,
          override_level: reviewStatus === 'OVERRIDDEN' ? parseInt(overrideLevel) : null,
          comments: comments,
        }),
      });

      if (!response.ok) throw new Error('Failed to submit review');
      const data = await response.json();
      setIsSubmittingReview(false);
      setReviewSuccessMsg('Specialist review successfully submitted and recorded.');
      if (onReviewSubmitted) onReviewSubmitted(data.review);
    } catch (err) {
      setIsSubmittingReview(false);
      alert('Error submitting review: ' + err.message);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px', maxWidth: '1050px', margin: '0 auto' }}>
      {/* Top Header Bar */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <button className="btn btn-secondary" onClick={onBack} style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <ArrowLeft size={16} /> Perform New Screening
        </button>
        <div style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
          Screening ID: <strong>{screening_id}</strong>
        </div>
      </div>

      {/* 1. Quality Assessment Banner */}
      <div className="card">
        <h3 className="card-title">1. Image Quality Gatekeeper</h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '20px', alignItems: 'center', marginTop: '12px' }}>
          <div>
            <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '4px' }}>QUALITY STATUS</div>
            <span className={`badge badge-${quality?.status?.toLowerCase()}`}>
              {quality?.status}
            </span>
            <div style={{ fontSize: '13px', color: 'var(--text-secondary)', marginTop: '8px' }}>
              Quality Score: <strong>{quality?.score} / 100</strong>
            </div>
          </div>
          <div style={{ background: '#f8fafc', padding: '14px', borderRadius: '8px', fontSize: '13px', border: '1px solid var(--border-light)' }}>
            <p style={{ fontWeight: 600, color: 'var(--text-primary)', marginBottom: '4px' }}>Assessment Feedback:</p>
            <p style={{ color: 'var(--text-secondary)' }}>{quality?.message}</p>
            <div style={{ display: 'flex', gap: '16px', marginTop: '8px', fontSize: '12px', color: 'var(--text-muted)' }}>
              <span>Focus Score: <strong>{quality?.focus_score}</strong></span>
              <span>Brightness: <strong>{quality?.brightness_score}</strong></span>
              <span>FOV Coverage: <strong>{(quality?.fov_score * 100).toFixed(1)}%</strong></span>
            </div>
          </div>
        </div>
      </div>

      {/* Rejection Notice if UNUSABLE */}
      {quality?.status === 'UNUSABLE' && (
        <div className="card" style={{ background: 'var(--status-danger-bg)', borderColor: 'var(--status-danger-border)' }}>
          <div style={{ display: 'flex', gap: '12px', alignItems: 'flex-start' }}>
            <AlertTriangle size={24} color="var(--status-danger-text)" />
            <div>
              <h3 style={{ fontSize: '16px', fontWeight: 700, color: 'var(--status-danger-text)', marginBottom: '4px' }}>
                Screening Terminated: Image Unusable
              </h3>
              <p style={{ fontSize: '13px', color: '#7f1d1d', lineHeight: 1.5 }}>
                AI screening cannot be performed on images flagged as UNUSABLE to prevent unreliable recommendations. Please follow the recapture guidance above and upload a replacement image.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* 2. DR Classification Result Card */}
      {prediction && (
        <div className="card" style={{ borderTop: '4px solid var(--brand-accent)' }}>
          <h3 className="card-title">2. AI Screening Assessment</h3>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginTop: '16px' }}>
            {/* DR Level */}
            <div style={{ background: '#f8fafc', padding: '16px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
              <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>PREDICTED DR LEVEL</div>
              <div style={{ fontSize: '32px', fontWeight: 800, color: 'var(--brand-primary)', margin: '4px 0' }}>
                Level {prediction.level}
              </div>
              <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--brand-accent)' }}>
                {prediction.severity}
              </div>
            </div>

            {/* Confidence */}
            <div style={{ background: '#f8fafc', padding: '16px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
              <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>MODEL CONFIDENCE</div>
              <div style={{ fontSize: '32px', fontWeight: 800, color: 'var(--brand-primary)', margin: '4px 0' }}>
                {prediction.confidence_pct}
              </div>
              <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                Probability distribution computed across 5 classes
              </div>
            </div>

            {/* Referable DR */}
            <div style={{ background: '#f8fafc', padding: '16px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
              <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>REFERABLE DR FLAG</div>
              <div style={{ marginTop: '8px' }}>
                <span className={`badge badge-referable-${prediction.referable ? 'yes' : 'no'}`} style={{ fontSize: '16px', padding: '6px 16px' }}>
                  {prediction.referable ? 'REFERABLE (YES)' : 'NON-REFERABLE (NO)'}
                </span>
              </div>
              <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '8px' }}>
                Level 2+ requires ophthalmologist referral
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 3. Grad-CAM Explainability Section */}
      {explainability && (
        <div className="card">
          <h3 className="card-title"><Eye size={20} color="var(--brand-accent)" /> 3. Explainable Visual Evidence — Grad-CAM</h3>
          <p className="card-subtitle">
            Side-by-side comparison of preprocessed fundus image and Grad-CAM activation heatmap showing regions contributing to model output.
          </p>

          <div style={{ textAlign: 'center', marginTop: '16px' }}>
            <img
              src={`/static/results/${explainability.session_id}_combined.jpg`}
              alt="Grad-CAM Visualization"
              style={{ maxWidth: '100%', borderRadius: '10px', border: '1px solid var(--border-light)', boxShadow: 'var(--shadow-sm)' }}
              onError={(e) => { e.target.src = '/static/results/gradcam_result.jpg'; }}
            />
            <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '8px' }}>
              Left: Preprocessed Retinal Image | Right: Grad-CAM Heatmap overlay (Target Layer: ResNet-18 layer4)
            </p>
          </div>
        </div>
      )}

      {/* 4. Specialist Human-in-the-Loop Review Form */}
      {prediction && (
        <div className="card" style={{ background: '#f8fafc', border: '1px solid var(--border-strong)' }}>
          <h3 className="card-title"><UserCheck size={20} color="var(--brand-accent)" /> 4. Specialist Review & Validation (Human-in-the-Loop)</h3>
          <p className="card-subtitle">
            Ophthalmologist review workflow. Approve the AI recommendation or record an official clinical override.
          </p>

          {reviewSuccessMsg && (
            <div style={{ background: 'var(--status-success-bg)', border: '1px solid var(--status-success-border)', color: 'var(--status-success-text)', padding: '12px', borderRadius: '8px', fontSize: '13px', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <CheckCircle2 size={18} /> {reviewSuccessMsg}
            </div>
          )}

          <form onSubmit={handleReviewSubmit} style={{ display: 'grid', gap: '16px', marginTop: '12px' }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
              <div>
                <label style={{ fontSize: '13px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Specialist / Reviewer ID *</label>
                <input
                  type="text"
                  placeholder="e.g. OPHTH-8042"
                  value={reviewerId}
                  onChange={(e) => setReviewerId(e.target.value)}
                  style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid var(--border-light)', fontSize: '14px' }}
                  required
                />
              </div>

              <div>
                <label style={{ fontSize: '13px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Review Decision *</label>
                <select
                  value={reviewStatus}
                  onChange={(e) => setReviewStatus(e.target.value)}
                  style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid var(--border-light)', fontSize: '14px' }}
                >
                  <option value="APPROVED">Approve AI Recommendation</option>
                  <option value="OVERRIDDEN">Override AI DR Severity</option>
                </select>
              </div>
            </div>

            {reviewStatus === 'OVERRIDDEN' && (
              <div>
                <label style={{ fontSize: '13px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Override DR Level (0–4)</label>
                <select
                  value={overrideLevel}
                  onChange={(e) => setOverrideLevel(e.target.value)}
                  style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid var(--border-light)', fontSize: '14px' }}
                >
                  <option value="0">Level 0: No Diabetic Retinopathy</option>
                  <option value="1">Level 1: Mild Diabetic Retinopathy</option>
                  <option value="2">Level 2: Moderate Diabetic Retinopathy</option>
                  <option value="3">Level 3: Severe Diabetic Retinopathy</option>
                  <option value="4">Level 4: Proliferative Diabetic Retinopathy</option>
                </select>
              </div>
            )}

            <div>
              <label style={{ fontSize: '13px', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Clinical Notes & Commentary</label>
              <textarea
                rows="3"
                placeholder="Add notes regarding optic disc, macula, or specific lesion findings..."
                value={comments}
                onChange={(e) => setComments(e.target.value)}
                style={{ width: '100%', padding: '10px', borderRadius: '6px', border: '1px solid var(--border-light)', fontSize: '14px', fontFamily: 'inherit' }}
              />
            </div>

            <div>
              <button className="btn btn-primary" type="submit" disabled={isSubmittingReview}>
                {isSubmittingReview ? 'Submitting Review...' : 'Record Specialist Review'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* 5. Report Action Buttons */}
      <div className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px' }}>
        <div>
          <h4 style={{ fontSize: '15px', fontWeight: 700 }}>Generate Official Screening Report</h4>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>Download full self-contained HTML report with embedded visual evidence.</p>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <a
            href={`/api/report/${screening_id}`}
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-secondary"
            style={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}
          >
            <FileText size={18} /> View HTML Report
          </a>
        </div>
      </div>
    </div>
  );
}
