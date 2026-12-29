import React from 'react';
import { Shield, Cpu, Database, AlertCircle, FileText } from 'lucide-react';

export default function AboutPage() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px', maxWidth: '1000px', margin: '0 auto' }}>
      <div className="card">
        <h2 className="card-title"><Shield size={22} color="var(--brand-accent)" /> System Architecture & Research Scope</h2>
        <p className="card-subtitle">
          Technical specifications, datasets, and operational disclaimers for the NetraIntelliX prototype.
        </p>

        <div style={{ display: 'grid', gap: '20px', marginTop: '16px' }}>
          <div style={{ background: '#f8fafc', padding: '18px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
            <h3 style={{ fontSize: '15px', fontWeight: 700, color: 'var(--brand-primary)', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Cpu size={18} /> Deep Learning Model & Preprocessing
            </h3>
            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
              The DR classification backbone utilizes a fine-tuned <strong>ResNet-18</strong> architecture outputting 5 class logits. Preprocessing includes black border removal, aspect ratio square padding, 224x224 spatial resizing, Contrast Limited Adaptive Histogram Equalization (CLAHE), and ImageNet channel normalization.
            </p>
          </div>

          <div style={{ background: '#f8fafc', padding: '18px', borderRadius: '10px', border: '1px solid var(--border-light)' }}>
            <h3 style={{ fontSize: '15px', fontWeight: 700, color: 'var(--brand-primary)', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Database size={18} /> Datasets & Training Split
            </h3>
            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
              Primary training was performed on the <strong>APTOS 2019 Blindness Detection</strong> dataset (3,662 labeled high-resolution fundus images) with an 80/20 train/validation split using weighted CrossEntropyLoss to address class imbalance. Architecture extension points are built-in for multi-dataset integration (IDRiD, DRIVE, Messidor-2).
            </p>
          </div>

          <div style={{ background: 'var(--status-warning-bg)', padding: '18px', borderRadius: '10px', border: '1px solid var(--status-warning-border)' }}>
            <h3 style={{ fontSize: '15px', fontWeight: 700, color: 'var(--status-warning-text)', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <AlertCircle size={18} /> Research Disclaimer & Limitations
            </h3>
            <ul style={{ fontSize: '13px', color: '#78350f', paddingLeft: '20px', lineHeight: 1.6 }}>
              <li>This platform is a <strong>research prototype</strong> designed for Smart India Hackathon (SIH 2026) demonstration.</li>
              <li>It does NOT constitute a certified medical device or autonomous diagnostic software.</li>
              <li>All screening findings MUST be verified by a qualified ophthalmologist prior to patient referral or clinical decision-making.</li>
              <li>Grad-CAM heatmaps highlight model activation regions; they do not replace diagnostic lesion segmentation.</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
