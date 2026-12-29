import React, { useState, useRef } from 'react';
import { UploadCloud, FileImage, AlertTriangle, Loader2, ArrowRight, CheckCircle2 } from 'lucide-react';

export default function ScreeningPage({ onScreeningComplete }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const handleFileSelect = (file) => {
    if (!file) return;
    setError(null);

    const validTypes = ['image/png', 'image/jpeg', 'image/jpg'];
    if (!validTypes.includes(file.type)) {
      setError('Please upload a valid PNG, JPG, or JPEG retinal image.');
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError('File size exceeds maximum allowed limit of 10MB.');
      return;
    }

    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    setIsProcessing(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await fetch('/api/screen', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || 'Screening analysis failed.');
      }

      const result = await response.json();
      setIsProcessing(false);
      onScreeningComplete(result);
    } catch (err) {
      setIsProcessing(false);
      setError(err.message || 'Screening could not be completed. Please check backend connection.');
    }
  };

  return (
    <div style={{ maxWidth: '900px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '24px' }}>
      <div className="card">
        <h2 className="card-title">Fundus Image Screening Workspace</h2>
        <p className="card-subtitle">
          Upload a high-resolution retinal fundus image for automated quality assessment, severity grading, and Grad-CAM explainability.
        </p>

        {/* Upload Dropzone */}
        {!selectedFile ? (
          <div
            className="drop-zone"
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              type="file"
              ref={fileInputRef}
              style={{ display: 'none' }}
              accept="image/png, image/jpeg, image/jpg"
              onChange={(e) => e.target.files && handleFileSelect(e.target.files[0])}
            />
            <div style={{ width: '56px', height: '56px', background: '#e0f2fe', color: '#0284c7', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 16px' }}>
              <UploadCloud size={28} />
            </div>
            <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '4px' }}>
              Drag & Drop Retinal Image Here
            </h3>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', marginBottom: '16px' }}>
              Supported Formats: PNG, JPG, JPEG (Max size: 10MB)
            </p>
            <button className="btn btn-secondary" onClick={(e) => { e.stopPropagation(); fileInputRef.current?.click(); }}>
              Browse File
            </button>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            {/* Image Preview Card */}
            <div style={{ background: '#f8fafc', border: '1px solid var(--border-light)', borderRadius: '12px', padding: '20px', display: 'flex', gap: '24px', alignItems: 'center' }}>
              <img
                src={previewUrl}
                alt="Retinal Preview"
                style={{ width: '160px', height: '160px', objectFit: 'cover', borderRadius: '8px', border: '1px solid var(--border-light)' }}
              />
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                  <FileImage size={18} color="var(--brand-accent)" />
                  <span style={{ fontSize: '15px', fontWeight: 700 }}>{selectedFile.name}</span>
                </div>
                <div style={{ fontSize: '13px', color: 'var(--text-muted)', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginBottom: '16px' }}>
                  <div>File Size: <strong>{(selectedFile.size / 1024 / 1024).toFixed(2)} MB</strong></div>
                  <div>Format: <strong>{selectedFile.type.split('/')[1].toUpperCase()}</strong></div>
                  <div>Status: <span style={{ color: '#059669', fontWeight: 600 }}>Ready for Analysis</span></div>
                </div>
                <div style={{ display: 'flex', gap: '12px' }}>
                  <button
                    className="btn btn-primary"
                    disabled={isProcessing}
                    onClick={handleAnalyze}
                  >
                    {isProcessing ? (
                      <>
                        <Loader2 size={18} className="spin" style={{ animation: 'spin 1s linear infinite' }} />
                        Analyzing Retina...
                      </>
                    ) : (
                      <>
                        Analyze Retina <ArrowRight size={18} />
                      </>
                    )}
                  </button>
                  <button
                    className="btn btn-secondary"
                    disabled={isProcessing}
                    onClick={() => { setSelectedFile(null); setPreviewUrl(null); }}
                  >
                    Choose Different Image
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Error Alert */}
        {error && (
          <div style={{ marginTop: '20px', background: 'var(--status-danger-bg)', border: '1px solid var(--status-danger-border)', color: 'var(--status-danger-text)', padding: '14px', borderRadius: '8px', display: 'flex', alignItems: 'center', gap: '12px', fontSize: '14px' }}>
            <AlertTriangle size={20} />
            <span>{error}</span>
          </div>
        )}
      </div>

      {/* Workflow Guidance Card */}
      <div className="card" style={{ background: '#f1f5f9', border: 'none' }}>
        <h4 style={{ fontSize: '14px', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '8px' }}>
          Screening Protocol Notice
        </h4>
        <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
          The image will pass through an automated Quality Gatekeeper. If blurred, dark, or overexposed, it will be flagged as UNUSABLE with specific recapture instructions. Valid images proceed directly to ResNet-18 DR severity grading and Grad-CAM visual evidence generation.
        </p>
      </div>

      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}
