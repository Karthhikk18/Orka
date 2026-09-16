import React from 'react';
import { Terminal, CheckCircle, AlertCircle, Clock, DollarSign } from 'lucide-react';

export function OutputViewer({ runDetails, lastEvent }) {
  if (!runDetails) {
    return (
      <div className="glass-panel" style={{ padding: '1.5rem', textAlign: 'center', color: 'var(--text-dim)' }}>
        Execution results will appear here once the Kernel processes your goal.
      </div>
    );
  }

  // Parse stdout metadata if available
  let stdoutContent = "";
  if (lastEvent && lastEvent.metadata_json) {
    try {
      const parsed = JSON.parse(lastEvent.metadata_json);
      stdoutContent = parsed.stdout || parsed.metadata_json || JSON.stringify(parsed, null, 2);
    } catch (e) {
      stdoutContent = lastEvent.metadata_json;
    }
  }

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Terminal size={18} color="var(--emerald-accent)" />
          <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.1rem', fontWeight: '700' }}>
            Kernel Execution Results & Telemetry
          </h3>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.85rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
            <Clock size={14} color="var(--cyan-accent)" /> {runDetails.duration_seconds}s
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.85rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
            <DollarSign size={14} color="var(--emerald-accent)" /> ${runDetails.cost_usd}
          </div>
          <span className={`status-pill status-${runDetails.status}`}>
            {runDetails.status}
          </span>
        </div>
      </div>

      {/* Developer Terminal Display */}
      <div
        style={{
          background: 'var(--code-bg)',
          border: '1px solid var(--code-border)',
          borderRadius: '14px',
          overflow: 'hidden',
          boxShadow: '0 8px 30px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.08)'
        }}
      >
        {/* Terminal Header Bar */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '8px 14px',
            background: 'rgba(255, 255, 255, 0.04)',
            borderBottom: '1px solid var(--code-border)'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <div style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#ef4444' }} />
            <div style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#f59e0b' }} />
            <div style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#10b981' }} />
            <span style={{ fontSize: '0.72rem', color: '#94a3b8', marginLeft: '8px', fontFamily: 'var(--font-mono)' }}>
              orka-runtime-stdout — bash
            </span>
          </div>
          <span style={{ fontSize: '0.7rem', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
            exit: 0
          </span>
        </div>

        <div style={{ padding: '1.25rem', fontFamily: 'var(--font-mono)', fontSize: '0.88rem', color: '#34d399', whiteSpace: 'pre-wrap', lineHeight: '1.5' }}>
          {stdoutContent || `Execution Goal Completed: "${runDetails.goal}"\nStatus: ${runDetails.status}\nDuration: ${runDetails.duration_seconds}s`}
        </div>
      </div>
    </div>
  );
}
