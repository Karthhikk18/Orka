import React from 'react';
import { 
  GitBranch, Terminal, Cpu, Database, Cloud, 
  ShieldCheck, Server, Zap, CheckCircle2, ArrowRight,
  Layers, Code2, RefreshCw, Activity
} from 'lucide-react';

const DOCK_ITEMS = [
  { icon: GitBranch, label: 'Git Ops', page: 'workflows', desc: 'git_operation' },
  { icon: Terminal, label: 'Shell Sandbox', page: 'engine', desc: 'execute_shell' },
  { icon: Cpu, label: 'Python AST', page: 'engine', desc: 'python_code' },
  { icon: Database, label: 'Event Sourcing', page: 'engine', desc: 'event_store' },
  { icon: CheckCircle2, label: 'Universal Runtime', page: 'engine', desc: 'orka_kernel_ast', isCenter: true },
  { icon: Cloud, label: 'Kubernetes', page: 'workflows', desc: 'deploy_kubernetes' },
  { icon: Server, label: 'Temporal Engine', page: 'workflows', desc: 'durable_workflows' },
  { icon: ShieldCheck, label: 'Security Policy', page: 'agents', desc: 'human_approval' },
  { icon: Zap, label: 'Multi-Agent Team', page: 'agents', desc: 'langgraph_team' }
];

export function HomePage({ onNavigate, currentStatus }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '3rem' }}>
      {/* Clotra-Style Hero Showcase */}
      <section className="clotra-hero">
        <div className="clotra-hero-badge">
          <span className="clotra-badge-tag">2026</span>
          <span className="clotra-badge-text">Next-Gen Agentic Runtime • Slice 4 Verified</span>
        </div>

        <h1 className="clotra-hero-title">
          Driven by intelligence<br />
          <span>Defined by innovation</span>
        </h1>

        <p className="clotra-hero-subtitle">
          Creating latest solutions that redefine software execution.<br />
          Self-optimizing multi-agent runtime with formal AST verification and time-travel replay.
        </p>

        {/* Primary and Secondary Action Pills matching reference picture */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px', marginTop: '0.5rem', flexWrap: 'wrap', justifyContent: 'center' }}>
          <button
            type="button"
            className="btn-clotra-primary"
            onClick={() => onNavigate('workflows')}
          >
            Launch Workflows <ArrowRight size={16} />
          </button>
          
          <button
            type="button"
            className="btn-clotra-secondary"
            onClick={() => onNavigate('engine')}
          >
            Explore Engine
          </button>
        </div>

        {/* Capability Dock along the Horizon Arch */}
        <div className="clotra-arch-dock">
          {DOCK_ITEMS.map((item, idx) => {
            const Icon = item.icon;
            return (
              <div
                key={idx}
                className="clotra-dock-item"
                title={`${item.label} (${item.desc}) — Click to open ${item.page}`}
                onClick={() => onNavigate(item.page)}
              >
                <Icon size={18} />
              </div>
            );
          })}
        </div>
      </section>

      {/* Feature Pillars Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
        <div 
          className="glass-panel" 
          style={{ padding: '1.75rem', cursor: 'pointer', display: 'flex', flexDirection: 'column', gap: '1rem' }}
          onClick={() => onNavigate('workflows')}
        >
          <div style={{ width: '42px', height: '42px', borderRadius: '12px', background: 'rgba(99, 102, 241, 0.15)', border: '1px solid rgba(99, 102, 241, 0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--primary-accent)' }}>
            <Code2 size={22} />
          </div>
          <div>
            <h3 style={{ fontSize: '1.15rem', fontWeight: '700', color: 'var(--text-main)', marginBottom: '6px' }}>
              Workflow DSL Studio
            </h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: '1.5' }}>
              Declarative RFC-0001 YAML specification with Kahn cycle-detected DAGs and pre-flight simulation telemetry.
            </p>
          </div>
          <div style={{ marginTop: 'auto', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.8rem', fontWeight: '700', color: 'var(--primary-accent)' }}>
            Open Studio <ArrowRight size={14} />
          </div>
        </div>

        <div 
          className="glass-panel" 
          style={{ padding: '1.75rem', cursor: 'pointer', display: 'flex', flexDirection: 'column', gap: '1rem' }}
          onClick={() => onNavigate('engine')}
        >
          <div style={{ width: '42px', height: '42px', borderRadius: '12px', background: 'rgba(56, 189, 248, 0.15)', border: '1px solid rgba(56, 189, 248, 0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--cyan-accent)' }}>
            <Cpu size={22} />
          </div>
          <div>
            <h3 style={{ fontSize: '1.15rem', fontWeight: '700', color: 'var(--text-main)', marginBottom: '6px' }}>
              Universal Kernel Engine
            </h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: '1.5' }}>
              Ahead-of-time goal intent compilation with sandboxed Python, Shell, K8s, and Git execution nodes.
            </p>
          </div>
          <div style={{ marginTop: 'auto', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.8rem', fontWeight: '700', color: 'var(--cyan-accent)' }}>
            Open Engine <ArrowRight size={14} />
          </div>
        </div>

        <div 
          className="glass-panel" 
          style={{ padding: '1.75rem', cursor: 'pointer', display: 'flex', flexDirection: 'column', gap: '1rem' }}
          onClick={() => onNavigate('agents')}
        >
          <div style={{ width: '42px', height: '42px', borderRadius: '12px', background: 'rgba(168, 85, 247, 0.15)', border: '1px solid rgba(168, 85, 247, 0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--secondary-accent)' }}>
            <Layers size={22} />
          </div>
          <div>
            <h3 style={{ fontSize: '1.15rem', fontWeight: '700', color: 'var(--text-main)', marginBottom: '6px' }}>
              Multi-Agent Collaboration
            </h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: '1.5' }}>
              LangGraph team architecture: Planner decomposition, Engineer code generation, and QA Inspector validation.
            </p>
          </div>
          <div style={{ marginTop: 'auto', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.8rem', fontWeight: '700', color: 'var(--secondary-accent)' }}>
            View Agent Team <ArrowRight size={14} />
          </div>
        </div>

        <div 
          className="glass-panel" 
          style={{ padding: '1.75rem', cursor: 'pointer', display: 'flex', flexDirection: 'column', gap: '1rem' }}
          onClick={() => onNavigate('docs')}
        >
          <div style={{ width: '42px', height: '42px', borderRadius: '12px', background: 'rgba(52, 211, 153, 0.15)', border: '1px solid rgba(52, 211, 153, 0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--emerald-accent)' }}>
            <Activity size={22} />
          </div>
          <div>
            <h3 style={{ fontSize: '1.15rem', fontWeight: '700', color: 'var(--text-main)', marginBottom: '6px' }}>
              Architecture & Docs
            </h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: '1.5' }}>
              C4 architecture blueprints, RFC specifications, threat models, and architectural decision records (ADRs).
            </p>
          </div>
          <div style={{ marginTop: 'auto', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.8rem', fontWeight: '700', color: 'var(--emerald-accent)' }}>
            Read Docs <ArrowRight size={14} />
          </div>
        </div>
      </div>
    </div>
  );
}
