import React, { useState } from 'react';
import { 
  Code2, DollarSign, Clock, Zap, Copy, Check, Download, 
  ShieldAlert, GitFork, AlertTriangle, Layers, Cpu
} from 'lucide-react';

export function DslInspector({ dsl, yamlDsl, simulation }) {
  const [activeTab, setActiveTab] = useState('yaml');
  const [copied, setCopied] = useState(false);

  // Fallback simple YAML serializer if yamlDsl not explicitly passed
  const formatYaml = (obj, indent = 0) => {
    if (!obj) return '';
    const spaces = '  '.repeat(indent);
    let out = '';
    for (const [k, v] of Object.entries(obj)) {
      if (v === null || v === undefined) continue;
      if (Array.isArray(v)) {
        out += `${spaces}${k}:\n`;
        for (const item of v) {
          if (typeof item === 'object') {
            const lines = formatYaml(item, indent + 2).trim().split('\n');
            out += `${spaces}  - ${lines[0]}\n`;
            for (let i = 1; i < lines.length; i++) {
              out += `${spaces}    ${lines[i]}\n`;
            }
          } else {
            out += `${spaces}  - ${item}\n`;
          }
        }
      } else if (typeof v === 'object') {
        out += `${spaces}${k}:\n${formatYaml(v, indent + 1)}`;
      } else {
        out += `${spaces}${k}: ${typeof v === 'string' && (v.includes(':') || v.includes('\n')) ? `"${v}"` : v}\n`;
      }
    }
    return out;
  };

  const currentYaml = yamlDsl || (dsl ? formatYaml(dsl) : '');
  const currentJson = dsl ? JSON.stringify(dsl, null, 2) : '';

  const handleCopy = () => {
    const textToCopy = activeTab === 'yaml' ? currentYaml : currentJson;
    if (!textToCopy) return;
    navigator.clipboard.writeText(textToCopy);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const text = activeTab === 'yaml' ? currentYaml : currentJson;
    if (!text) return;
    const blob = new Blob([text], { type: activeTab === 'yaml' ? 'text/yaml' : 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `orka_workflow.${activeTab}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const getRiskBadge = (score) => {
    if (score === undefined || score === null) return null;
    if (score <= 30) {
      return (
        <span style={{ color: 'var(--emerald-accent)', background: 'rgba(16, 185, 129, 0.16)', border: '1px solid rgba(16, 185, 129, 0.35)', padding: '3px 8px', borderRadius: '6px', fontSize: '0.72rem', fontWeight: '800' }}>
          Low Risk ({score}/100)
        </span>
      );
    }
    if (score <= 70) {
      return (
        <span style={{ color: 'var(--amber-accent)', background: 'rgba(245, 158, 11, 0.16)', border: '1px solid rgba(245, 158, 11, 0.35)', padding: '3px 8px', borderRadius: '6px', fontSize: '0.72rem', fontWeight: '800' }}>
          Medium Risk ({score}/100)
        </span>
      );
    }
    return (
      <span style={{ color: 'var(--rose-accent)', background: 'rgba(244, 63, 94, 0.16)', border: '1px solid rgba(244, 63, 94, 0.35)', padding: '3px 8px', borderRadius: '6px', fontSize: '0.72rem', fontWeight: '800' }}>
        High Risk ({score}/100)
      </span>
    );
  };

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem', height: '100%' }}>
      {/* Top Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Code2 size={18} color="var(--cyan-accent)" />
          <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.1rem', fontWeight: '700', color: 'var(--text-main)' }}>
            Compiled Orka DSL
          </h3>
          <span style={{ fontSize: '0.72rem', color: 'var(--cyan-accent)', background: 'rgba(6, 182, 212, 0.12)', padding: '2px 8px', borderRadius: '4px', border: '1px solid rgba(6, 182, 212, 0.3)', fontWeight: '700' }}>
            RFC-0001
          </span>
        </div>

        {/* Tab & Action Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div style={{ display: 'flex', background: 'var(--card-nested-bg)', backdropFilter: 'blur(12px)', WebkitBackdropFilter: 'blur(12px)', padding: '3px', borderRadius: '8px', border: '1px solid var(--glass-border)', gap: '2px' }}>
            <button
              type="button"
              onClick={() => setActiveTab('yaml')}
              style={{
                background: activeTab === 'yaml' ? 'linear-gradient(135deg, rgba(6, 182, 212, 0.9), rgba(14, 165, 233, 0.95))' : 'transparent',
                color: activeTab === 'yaml' ? '#04101e' : 'var(--text-muted)',
                border: activeTab === 'yaml' ? '1px solid rgba(255, 255, 255, 0.3)' : '1px solid transparent',
                padding: '4px 12px',
                borderRadius: '6px',
                fontSize: '0.74rem',
                fontWeight: '700',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                boxShadow: activeTab === 'yaml' ? '0 2px 8px rgba(6, 182, 212, 0.35)' : 'none'
              }}
            >
              YAML
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('json')}
              style={{
                background: activeTab === 'json' ? 'linear-gradient(135deg, rgba(6, 182, 212, 0.9), rgba(14, 165, 233, 0.95))' : 'transparent',
                color: activeTab === 'json' ? '#04101e' : 'var(--text-muted)',
                border: activeTab === 'json' ? '1px solid rgba(255, 255, 255, 0.3)' : '1px solid transparent',
                padding: '4px 12px',
                borderRadius: '6px',
                fontSize: '0.74rem',
                fontWeight: '700',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                boxShadow: activeTab === 'json' ? '0 2px 8px rgba(6, 182, 212, 0.35)' : 'none'
              }}
            >
              JSON
            </button>
          </div>

          <button
            type="button"
            onClick={handleCopy}
            disabled={!dsl}
            title="Copy DSL to clipboard"
            style={{
              background: 'var(--card-nested-bg)',
              backdropFilter: 'blur(12px)',
              WebkitBackdropFilter: 'blur(12px)',
              border: '1px solid var(--glass-border)',
              color: copied ? 'var(--emerald-accent)' : 'var(--text-main)',
              borderRadius: '8px',
              padding: '6px 12px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              fontSize: '0.76rem',
              fontWeight: '600',
              cursor: dsl ? 'pointer' : 'not-allowed',
              opacity: dsl ? 1 : 0.5,
              transition: 'all 0.2s ease',
              boxShadow: 'var(--card-nested-shadow)'
            }}
          >
            {copied ? <Check size={13} color="var(--emerald-accent)" /> : <Copy size={13} />}
            {copied ? 'Copied' : 'Copy'}
          </button>

          <button
            type="button"
            onClick={handleDownload}
            disabled={!dsl}
            title="Download specification file"
            style={{
              background: 'var(--card-nested-bg)',
              backdropFilter: 'blur(12px)',
              WebkitBackdropFilter: 'blur(12px)',
              border: '1px solid var(--glass-border)',
              color: 'var(--text-main)',
              borderRadius: '8px',
              padding: '6px 12px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              fontSize: '0.76rem',
              fontWeight: '600',
              cursor: dsl ? 'pointer' : 'not-allowed',
              opacity: dsl ? 1 : 0.5,
              transition: 'all 0.2s ease',
              boxShadow: 'var(--card-nested-shadow)'
            }}
          >
            <Download size={13} />
            Export
          </button>
        </div>
      </div>

      {/* Pre-Flight Simulation Telemetry Grid */}
      {simulation && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(110px, 1fr))', gap: '8px' }}>
            <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '10px 12px', boxShadow: 'var(--card-nested-shadow)' }}>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px', fontWeight: '600' }}>
                <Clock size={12} color="var(--cyan-accent)" /> Critical Latency
              </div>
              <div style={{ fontSize: '1.1rem', fontWeight: '800', fontFamily: 'var(--font-mono)', color: 'var(--text-main)', marginTop: '2px' }}>
                {simulation.estimated_duration_sec}s
              </div>
            </div>

            <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '10px 12px', boxShadow: 'var(--card-nested-shadow)' }}>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px', fontWeight: '600' }}>
                <DollarSign size={12} color="var(--emerald-accent)" /> Est. Cost
              </div>
              <div style={{ fontSize: '1.1rem', fontWeight: '800', fontFamily: 'var(--font-mono)', color: 'var(--text-main)', marginTop: '2px' }}>
                ${simulation.estimated_cost_usd}
              </div>
            </div>

            <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '10px 12px', boxShadow: 'var(--card-nested-shadow)' }}>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px', fontWeight: '600' }}>
                <Zap size={12} color="var(--amber-accent)" /> Complexity
              </div>
              <div style={{ fontSize: '1.1rem', fontWeight: '800', textTransform: 'capitalize', color: 'var(--text-main)', marginTop: '2px' }}>
                {simulation.complexity}
              </div>
            </div>

            <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '10px 12px', boxShadow: 'var(--card-nested-shadow)' }}>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px', fontWeight: '600' }}>
                <ShieldAlert size={12} color="var(--amber-accent)" /> Risk Score
              </div>
              <div style={{ marginTop: '4px' }}>
                {getRiskBadge(simulation.risk_score)}
              </div>
            </div>

            {simulation.estimated_tokens > 0 && (
              <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '10px 12px', boxShadow: 'var(--card-nested-shadow)' }}>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px', fontWeight: '600' }}>
                  <Cpu size={12} color="var(--primary-accent)" /> Tokens
                </div>
                <div style={{ fontSize: '1.1rem', fontWeight: '800', fontFamily: 'var(--font-mono)', color: 'var(--text-main)', marginTop: '2px' }}>
                  ~{simulation.estimated_tokens}
                </div>
              </div>
            )}
          </div>

          {/* Critical Path Sequential Breadcrumb */}
          {simulation.critical_path && simulation.critical_path.length > 0 && (
            <div style={{ background: 'var(--critical-path-bg)', border: '1px solid var(--critical-path-border)', borderRadius: '10px', padding: '8px 12px', display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--cyan-accent)', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '5px' }}>
                <GitFork size={13} /> Critical Path:
              </span>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                {simulation.critical_path.map((step, idx) => (
                  <React.Fragment key={idx}>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', padding: '3px 8px', borderRadius: '6px', color: 'var(--text-main)', fontWeight: '600' }}>
                      {step}
                    </span>
                    {idx < simulation.critical_path.length - 1 && (
                      <span style={{ color: 'var(--cyan-accent)', fontSize: '0.75rem', fontWeight: 'bold' }}>→</span>
                    )}
                  </React.Fragment>
                ))}
              </div>
            </div>
          )}

          {/* Failure Risk Diagnostics */}
          {simulation.failure_risks && simulation.failure_risks.length > 0 && (
            <div style={{ background: 'var(--risk-diag-bg)', border: '1px solid var(--risk-diag-border)', borderRadius: '10px', padding: '10px 14px' }}>
              <div style={{ fontSize: '0.75rem', color: 'var(--risk-diag-text)', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '4px' }}>
                <AlertTriangle size={13} /> Pre-Flight Risk Diagnostics ({simulation.failure_risks.length}):
              </div>
              <ul style={{ margin: 0, paddingLeft: '1.2rem', fontSize: '0.74rem', color: 'var(--text-muted)', lineHeight: '1.5' }}>
                {simulation.failure_risks.map((risk, rIdx) => (
                  <li key={rIdx}>{risk}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Code Editor / AST Terminal Viewer */}
      <div style={{ 
        flex: 1, 
        minHeight: '260px', 
        background: 'var(--code-bg)', 
        border: '1px solid var(--code-border)', 
        borderRadius: '14px', 
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column',
        boxShadow: '0 8px 24px rgba(0, 0, 0, 0.25)'
      }}>
        {/* Terminal Header Bar */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '8px 14px',
          background: 'rgba(255, 255, 255, 0.04)',
          borderBottom: '1px solid var(--code-border)'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <div style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#ef4444' }} />
            <div style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#f59e0b' }} />
            <div style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#10b981' }} />
            <span style={{ fontSize: '0.72rem', color: '#94a3b8', marginLeft: '8px', fontFamily: 'var(--font-mono)' }}>
              {activeTab === 'yaml' ? 'workflow.orka.yaml' : 'workflow.orka.json'}
            </span>
          </div>
          <span style={{ fontSize: '0.7rem', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
            UTF-8
          </span>
        </div>

        <div style={{ padding: '1.25rem', overflow: 'auto', flex: 1 }}>
          {dsl ? (
            <pre style={{ margin: 0, fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: activeTab === 'yaml' ? '#38bdf8' : '#c084fc', lineHeight: '1.5' }}>
              {activeTab === 'yaml' ? currentYaml : currentJson}
            </pre>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: '#64748b', fontSize: '0.85rem' }}>
              Submit a goal or paste YAML DSL to view compiled AST and simulation telemetry...
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
