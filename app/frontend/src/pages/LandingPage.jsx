import React from 'react';
import { Eye, ShieldCheck, Activity, Users, ArrowRight, CheckCircle2, Sliders, Cpu } from 'lucide-react';

export default function LandingPage({ setActiveTab }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
      {/* Hero Banner */}
      <div className="card" style={{ background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)', color: 'white', padding: '48px 40px', borderRadius: '16px' }}>
        <div style={{ maxWidth: '800px' }}>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', padding: '4px 12px', background: 'rgba(2, 132, 199, 0.2)', color: '#38bdf8', borderRadius: '9999px', fontSize: '13px', fontWeight: 600, marginBottom: '20px' }}>
            <Cpu size={14} /> Telemedicine & Primary Care AI Prototype
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: '38px', fontWeight: 700, lineHeight: 1.2, marginBottom: '16px', letterSpacing: '-0.5px' }}>
            Explainable AI-Powered Diabetic Retinopathy Screening
          </h1>
          <p style={{ fontSize: '16px', color: '#94a3b8', lineHeight: 1.6, marginBottom: '32px' }}>
            A modular AI screening platform combining automated fundus image quality assessment, ResNet-18 severity grading (Levels 0–4), Grad-CAM visual explainability, and specialist human-in-the-loop validation.
          </p>

          <div style={{ display: 'flex', gap: '16px', flexWrap: 'wrap' }}>
            <button className="btn btn-primary" onClick={() => setActiveTab('screening')} style={{ padding: '12px 24px', fontSize: '15px' }}>
              Start Screening Now <ArrowRight size={18} />
            </button>
            <button className="btn btn-secondary" onClick={() => setActiveTab('history')} style={{ padding: '12px 24px', fontSize: '15px', background: 'transparent', color: 'white', borderColor: '#475569' }}>
              View Screening History
            </button>
          </div>
        </div>
      </div>

      {/* Feature Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '20px' }}>
        <div className="card">
          <div style={{ width: '40px', height: '40px', background: '#e0f2fe', color: '#0284c7', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyCenter: 'center', marginBottom: '16px' }}>
            <ShieldCheck size={22} />
          </div>
          <h3 style={{ fontSize: '16px', fontWeight: 700, marginBottom: '8px' }}>Quality Gatekeeper</h3>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
            Evaluates focus (Laplacian variance), illumination, and field-of-view coverage. Automatically rejects ungradable images with actionable recapture guidance.
          </p>
        </div>

        <div className="card">
          <div style={{ width: '40px', height: '40px', background: '#ecfdf5', color: '#059669', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyCenter: 'center', marginBottom: '16px' }}>
            <Activity size={22} />
          </div>
          <h3 style={{ fontSize: '16px', fontWeight: 700, marginBottom: '8px' }}>DR Severity Grading</h3>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
            Classifies DR into 5 ICDR levels (0: None to 4: Proliferative) with probability distribution and binary referable DR flags (Level 2+).
          </p>
        </div>

        <div className="card">
          <div style={{ width: '40px', height: '40px', background: '#faf5ff', color: '#9333ea', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyCenter: 'center', marginBottom: '16px' }}>
            <Eye size={22} />
          </div>
          <h3 style={{ fontSize: '16px', fontWeight: 700, marginBottom: '8px' }}>Grad-CAM Explainability</h3>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
            Provides visual heatmaps showing retinal regions that contributed to the AI recommendation, supporting clinician verification.
          </p>
        </div>

        <div className="card">
          <div style={{ width: '40px', height: '40px', background: '#fff7ed', color: '#ea580c', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyCenter: 'center', marginBottom: '16px' }}>
            <Users size={22} />
          </div>
          <h3 style={{ fontSize: '16px', fontWeight: 700, marginBottom: '8px' }}>Human-in-the-Loop</h3>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
            Designed strictly as a clinical decision support tool. Allows ophthalmologists to review, approve, or override AI screening results.
          </p>
        </div>
      </div>

      {/* Protocol Summary Card */}
      <div className="card" style={{ borderLeft: '4px solid var(--brand-accent)' }}>
        <h3 className="card-title"><CheckCircle2 size={18} color="var(--brand-accent)" /> Clinical Workflow Integrity</h3>
        <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
          NetraIntelliX adheres strictly to research and telemedicine prototype standards. The platform never guarantees clinical diagnosis or autonomous referral. All outputs are presented with confidence intervals, visual evidence, and mandatory specialist review steps.
        </p>
      </div>
    </div>
  );
}
