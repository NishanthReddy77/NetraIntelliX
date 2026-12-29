import React from 'react';
import { Eye, Shield, Activity, Clock, FileText, Info } from 'lucide-react';

export default function Header({ activeTab, setActiveTab }) {
  const navItems = [
    { id: 'landing', label: 'Overview', icon: Info },
    { id: 'screening', label: 'Start Screening', icon: Eye },
    { id: 'history', label: 'Screening History', icon: Clock },
    { id: 'metrics', label: 'Model Metrics', icon: Activity },
    { id: 'about', label: 'About & Protocol', icon: Shield },
  ];

  return (
    <header className="navbar">
      <div className="navbar-container">
        <div className="nav-brand" style={{ cursor: 'pointer' }} onClick={() => setActiveTab('landing')}>
          <div className="brand-icon">
            <Eye size={22} />
          </div>
          <div>
            <span className="brand-name">NetraIntelliX</span>
            <span className="brand-badge" style={{ marginLeft: '8px' }}>SIH 2026 Prototype</span>
          </div>
        </div>

        <nav className="nav-links">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`nav-link ${isActive ? 'active' : ''}`}
                style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
              >
                <Icon size={16} />
                {item.label}
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
