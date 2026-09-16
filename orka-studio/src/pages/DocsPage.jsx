import React, { useState } from 'react';
import { 
  BookOpen, FileText, Server, Shield, Layers, 
  Cpu, CheckCircle2, Code2, ExternalLink 
} from 'lucide-react';

const DOC_SECTIONS = [
  { id: 'arch', label: 'Architecture & Pillars', icon: Server },
  { id: 'rfc0001', label: 'RFC-0001: Workflow DSL', icon: FileText },
  { id: 'slices', label: 'Verified Slice Roadmap', icon: CheckCircle2 },
  { id: 'api', label: 'API Reference', icon: Code2 }
];

export function DocsPage() {
  const [activeSection, setActiveSection] = useState('arch');

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Page Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <BookOpen size={24} color="var(--primary-accent)" />
            <h1 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.8rem', fontWeight: '700', color: 'var(--text-main)' }}>
              ORKA Platform Documentation
            </h1>
          </div>
          <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            Formal technical specifications, architecture blueprints, RFC standards, and API documentation.
          </p>
        </div>

        <a
          href="file:///c:/Users/karth/OneDrive/Desktop/ORKA/VISION.md"
          target="_blank"
          rel="noreferrer"
          className="btn-clotra-secondary"
          style={{ padding: '6px 14px', fontSize: '0.8rem' }}
        >
          Open VISION.md <ExternalLink size={13} />
        </a>
      </div>

      {/* Docs Layout */}
      <div style={{ display: 'grid', gridTemplateColumns: '260px 1fr', gap: '2rem' }}>
        {/* Navigation Sidebar */}
        <div className="glass-panel" style={{ padding: '1rem', height: 'fit-content', display: 'flex', flexDirection: 'column', gap: '6px' }}>
          <span style={{ fontSize: '0.74rem', fontWeight: '700', color: 'var(--text-dim)', padding: '6px 10px', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            Documentation Hub
          </span>
          {DOC_SECTIONS.map((sec) => {
            const Icon = sec.icon;
            const isActive = activeSection === sec.id;
            return (
              <button
                key={sec.id}
                type="button"
                onClick={() => setActiveSection(sec.id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px',
                  padding: '10px 14px',
                  borderRadius: '10px',
                  border: isActive ? '1px solid var(--primary-accent)' : '1px solid transparent',
                  background: isActive ? 'var(--card-nested-bg)' : 'transparent',
                  color: isActive ? 'var(--text-main)' : 'var(--text-muted)',
                  fontWeight: isActive ? '700' : '500',
                  fontSize: '0.85rem',
                  cursor: 'pointer',
                  textAlign: 'left',
                  transition: 'all 0.2s ease',
                  boxShadow: isActive ? 'var(--card-nested-shadow)' : 'none'
                }}
              >
                <Icon size={16} color={isActive ? 'var(--primary-accent)' : 'inherit'} />
                {sec.label}
              </button>
            );
          })}
        </div>

        {/* Content Viewer */}
        <div className="glass-panel" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {activeSection === 'arch' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div style={{ borderBottom: '1px solid var(--glass-border)', paddingBottom: '1rem' }}>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '700', color: 'var(--text-main)' }}>
                  ORKA: Strategic Architecture & Core Pillars
                </h2>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', marginTop: '4px' }}>
                  "ORKA is a self-optimizing AI runtime that compiles, executes, monitors, and continuously improves AI workflows across models, agents, and infrastructure."
                </p>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1rem' }}>
                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '12px', padding: '14px' }}>
                  <div style={{ fontWeight: '700', color: 'var(--primary-accent)', fontSize: '0.9rem', marginBottom: '4px' }}>1. Workflow Compiler</div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: '1.45' }}>
                    Compiles natural language goals or declarative YAML into strongly validated DAGs with pre-flight cycle detection.
                  </div>
                </div>

                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '12px', padding: '14px' }}>
                  <div style={{ fontWeight: '700', color: 'var(--cyan-accent)', fontSize: '0.9rem', marginBottom: '4px' }}>2. Model Router</div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: '1.45' }}>
                    Dynamic model selection balancing Cost, Latency, and SLA matrices with automatic fallback resiliency.
                  </div>
                </div>

                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '12px', padding: '14px' }}>
                  <div style={{ fontWeight: '700', color: 'var(--secondary-accent)', fontSize: '0.9rem', marginBottom: '4px' }}>3. Multi-Agent Teams</div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: '1.45' }}>
                    Coordinated LangGraph multi-agent teams with autonomous decomposition, sandbox code execution, and QA signoff.
                  </div>
                </div>

                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '12px', padding: '14px' }}>
                  <div style={{ fontWeight: '700', color: 'var(--emerald-accent)', fontSize: '0.9rem', marginBottom: '4px' }}>4. Event Sourcing & Broker</div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: '1.45' }}>
                    Monotonic append-only event store with Redpanda wire-compatible broker and time-travel replay.
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeSection === 'rfc0001' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div style={{ borderBottom: '1px solid var(--glass-border)', paddingBottom: '1rem' }}>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '700', color: 'var(--text-main)' }}>
                  RFC-0001: Workflow DSL Specification
                </h2>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', marginTop: '4px' }}>
                  Standard declarative schema for defining high-assurance, multi-step agentic workflows.
                </p>
              </div>

              <div style={{ background: 'var(--code-bg)', border: '1px solid var(--code-border)', borderRadius: '12px', padding: '1.25rem', fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: 'var(--code-text)', overflowX: 'auto', lineHeight: '1.5' }}>
{`version: "orka/v1alpha1"
metadata:
  id: "wf_example_pipeline"
  name: "Production Microservice Deploy"
policies:
  max_budget_usd: 5.00
  timeout_seconds: 600
  sandbox_required: true
tasks:
  - id: "clone_source"
    name: "Clone Git Source"
    capability: "git_operation"
    params: { repo: "orka/service", branch: "main" }
    retry: { max_attempts: 3, backoff_seconds: 5.0 }
    depends_on: []
  - id: "run_tests"
    name: "Execute Pytest Suites"
    capability: "run_tests"
    params: { min_coverage: 85 }
    depends_on: ["clone_source"]
  - id: "deploy_k8s"
    name: "Rolling Deploy to Kubernetes"
    capability: "deploy_kubernetes"
    params: { cluster: "prod-us-east" }
    depends_on: ["run_tests"]`}
              </div>
            </div>
          )}

          {activeSection === 'slices' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div style={{ borderBottom: '1px solid var(--glass-border)', paddingBottom: '1rem' }}>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '700', color: 'var(--text-main)' }}>
                  Vertical Slice Roadmap Status
                </h2>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', marginTop: '4px' }}>
                  Self-contained vertical slices delivering end-to-end operational capabilities at each development milestone.
                </p>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {[
                  { slice: 'Slice 0', name: 'System Architecture & Blueprints', status: 'Complete', desc: 'C4 diagrams, ADRs, RFC-0001, Threat Model, Vision Thesis.' },
                  { slice: 'Slice 1', name: 'The Kernel (Goal -> AST -> Execute)', status: 'Complete', desc: 'AOT intent compiler, universal node schema, sandbox execution.' },
                  { slice: 'Slice 2', name: 'Multi-Agent Core', status: 'Complete', desc: 'LangGraph team: Planner, Coder, QA Inspector with scoring.' },
                  { slice: 'Slice 3', name: 'Workflow DSL & Pre-Flight Simulator', status: 'Complete', desc: 'RFC-0001 YAML parsing, critical path latency, risk diagnostics.' },
                  { slice: 'Slice 4', name: 'Event Sourcing & Message Broker', status: 'Complete', desc: 'Redpanda event topics, Temporal state checkpoints, time-travel replay engine.' },
                  { slice: 'Slice 5', name: 'Triple Memory Engine', status: 'Complete', desc: 'Redis context cache + PostgreSQL ACID records + Neo4j DAG lineage + Qdrant semantic vectors.' },
                  { slice: 'Slice 6', name: 'Intelligent Model Router', status: 'Next Up', desc: 'Dynamic model selection engine based on Cost/SLA matrices.' },
                  { slice: 'Slice 7', name: 'Distributed Inference Mesh', status: 'Planned', desc: 'Ray Core + vLLM cluster distributed worker scheduling.' }
                ].map((s, idx) => (
                  <div key={idx} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '10px 14px' }}>
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span style={{ fontWeight: '700', fontSize: '0.88rem', color: 'var(--text-main)' }}>{s.slice}: {s.name}</span>
                        <span style={{ fontSize: '0.7rem', padding: '2px 8px', borderRadius: '9999px', background: s.status === 'Complete' ? 'rgba(16, 185, 129, 0.15)' : 'rgba(99, 102, 241, 0.15)', color: s.status === 'Complete' ? 'var(--emerald-accent)' : 'var(--primary-accent)', fontWeight: '700' }}>
                          {s.status}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '2px' }}>{s.desc}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeSection === 'api' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div style={{ borderBottom: '1px solid var(--glass-border)', paddingBottom: '1rem' }}>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '700', color: 'var(--text-main)' }}>
                  ORKA Core REST API Reference
                </h2>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', marginTop: '4px' }}>
                  FastAPI service exposed on port 8000 with OpenAPI Swagger specifications.
                </p>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                    <span style={{ background: 'rgba(16, 185, 129, 0.2)', color: 'var(--emerald-accent)', fontSize: '0.72rem', fontWeight: '800', padding: '2px 8px', borderRadius: '4px', fontFamily: 'var(--font-mono)' }}>POST</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-main)' }}>/api/v1/memory/semantic/search</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Performs cosine similarity vector search over indexed solution traces and documentation.</div>
                </div>

                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                    <span style={{ background: 'rgba(16, 185, 129, 0.2)', color: 'var(--emerald-accent)', fontSize: '0.72rem', fontWeight: '800', padding: '2px 8px', borderRadius: '4px', fontFamily: 'var(--font-mono)' }}>POST</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-main)' }}>/api/v1/memory/semantic/index</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Indexes code snippets and logs into the 128-dimensional dense vector store.</div>
                </div>

                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                    <span style={{ background: 'rgba(56, 189, 248, 0.2)', color: 'var(--cyan-accent)', fontSize: '0.72rem', fontWeight: '800', padding: '2px 8px', borderRadius: '4px', fontFamily: 'var(--font-mono)' }}>GET</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-main)' }}>/api/v1/memory/graph/{'{run_id}'}</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Fetches Neo4j-compatible topological execution DAG and artifact lineage.</div>
                </div>

                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                    <span style={{ background: 'rgba(56, 189, 248, 0.2)', color: 'var(--cyan-accent)', fontSize: '0.72rem', fontWeight: '800', padding: '2px 8px', borderRadius: '4px', fontFamily: 'var(--font-mono)' }}>GET</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-main)' }}>/api/v1/memory/snapshot/{'{run_id}'}</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Retrieves unified 4-tier snapshot (Session, Relational, Graph, Semantic) for a workflow run.</div>
                </div>

                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                    <span style={{ background: 'rgba(16, 185, 129, 0.2)', color: 'var(--emerald-accent)', fontSize: '0.72rem', fontWeight: '800', padding: '2px 8px', borderRadius: '4px', fontFamily: 'var(--font-mono)' }}>POST</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-main)' }}>/api/v1/runs/simulate</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Executes pre-flight critical path, latency, and cost simulation on workflow DSL.</div>
                </div>

                <div style={{ background: 'var(--card-nested-bg)', border: '1px solid var(--card-nested-border)', borderRadius: '10px', padding: '12px 16px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                    <span style={{ background: 'rgba(56, 189, 248, 0.2)', color: 'var(--cyan-accent)', fontSize: '0.72rem', fontWeight: '800', padding: '2px 8px', borderRadius: '4px', fontFamily: 'var(--font-mono)' }}>GET</span>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-main)' }}>/</span>
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Gateway status and API version.</div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
