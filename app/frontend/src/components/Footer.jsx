import React from 'react';

export default function Footer() {
  return (
    <footer className="footer">
      <div style={{ maxWidth: '1240px', margin: '0 auto' }}>
        <p style={{ fontWeight: 600, color: 'var(--text-primary)', marginBottom: '4px' }}>
          NetraIntelliX — Explainable AI-Powered Diabetic Retinopathy Screening Platform
        </p>
        <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
          Research & Telemedicine Prototype designed for Rural / Primary Healthcare Workflows — SIH 2026.
          All AI screening recommendations require mandatory review by a certified ophthalmologist.
        </p>
      </div>
    </footer>
  );
}
