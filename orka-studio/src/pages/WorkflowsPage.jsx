import React, { useState } from 'react';
import { FileCode2, Play, Eye, Sparkles, CheckCircle2, AlertTriangle, GitFork } from 'lucide-react';
import { DslInspector } from '../components/DslInspector';
import { OutputViewer } from '../components/OutputViewer';

const WORKFLOW_TEMPLATES = {
  "Production CI/CD Deploy": `version: "orka/v1alpha1"
metadata:
  id: "wf_cicd_k8s"
  name: "Production CI/CD Deploy"
policies:
  max_budget_usd: 5.00
  timeout_seconds: 600
  sandbox_required: true
tasks:
  - id: "clone_repo"
    name: "Clone Git Source"
    capability: "git_operation"
    params: { repo: "orka/service", branch: "main" }
    retry: { max_attempts: 3, backoff_seconds: 5 }
    depends_on: []
  - id: "run_tests"
    name: "Execute Pytest Suites"
    capability: "run_tests"
    params: { min_coverage: 85 }
    depends_on: ["clone_repo"]
  - id: "build_image"
    name: "Build Container Image"
    capability: "build_container"
    params: { dockerfile: "./Dockerfile" }
    depends_on: ["run_tests"]
  - id: "deploy_prod"
    name: "Rolling Deploy to Kubernetes"
    capability: "deploy_kubernetes"
    params: { cluster: "prod-us-east" }
    depends_on: ["build_image"]`,

  "Parallel Data Aggregator": `version: "orka/v1alpha1"
metadata:
  id: "wf_aggregator"
  name: "Parallel Data Aggregator"
policies:
  max_budget_usd: 2.00
  timeout_seconds: 300
  sandbox_required: true
tasks:
  - id: "fetch_billing"
    name: "Fetch Billing API"
    capability: "http_request"
    params: { endpoint: "/api/billing" }
    retry: { max_attempts: 2, backoff_seconds: 2 }
    depends_on: []
  - id: "fetch_usage"
    name: "Fetch Usage API"
    capability: "http_request"
    params: { endpoint: "/api/usage" }
    retry: { max_attempts: 2, backoff_seconds: 2 }
    depends_on: []
  - id: "aggregate_metrics"
    name: "Python Aggregation & Report"
    capability: "python_code"
    params: { code: "print('Aggregated billing & usage stats')" }
    depends_on: ["fetch_billing", "fetch_usage"]`,

  "Gated Approval Release": `version: "orka/v1alpha1"
metadata:
  id: "wf_approval_gate"
  name: "Gated Production Release"
policies:
  max_budget_usd: 10.00
  timeout_seconds: 1200
  sandbox_required: true
tasks:
  - id: "security_scan"
    name: "Vulnerability Scan"
    capability: "execute_shell"
    params: { cmd: "trivy fs ." }
    depends_on: []
  - id: "human_signoff"
    name: "Security Lead Signoff"
    capability: "human_approval"
    params: { approver: "security@orka.ai" }
    depends_on: ["security_scan"]
  - id: "deploy_cluster"
    name: "Deploy Canary Pods"
    capability: "deploy_kubernetes"
    params: { canary_percent: 10 }
    depends_on: ["human_signoff"]`
};

export function WorkflowsPage({ 
  yamlInput, 
  setYamlInput, 
  onSimulate, 
  onExecute, 
  isRunning, 
  compiledDsl, 
  yamlDsl, 
  simulation, 
  runDetails, 
  lastEvent 
}) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Page Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <FileCode2 size={24} color="var(--primary-accent)" />
            <h1 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.8rem', fontWeight: '700', color: 'var(--text-main)' }}>
              Workflow Studio & DSL Builder
            </h1>
          </div>
          <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            RFC-0001 standard: Declarative YAML pipelines, Kahn cycle DAG validation, and pre-flight simulation.
          </p>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--primary-accent)', background: 'var(--card-nested-bg)', padding: '5px 12px', borderRadius: '9999px', border: '1px solid var(--glass-border)', fontWeight: '700' }}>
            RFC-0001 Compliant
          </span>
        </div>
      </div>

      {/* Editor & Telemetry Grid */}
      <div className="main-grid">
        {/* Left Column: Editor & Controls */}
        <div className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px' }}>
            <span style={{ fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-main)' }}>
              Pipeline Specification (.orka.yaml)
            </span>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', fontWeight: '600' }}>Templates:</span>
              {Object.keys(WORKFLOW_TEMPLATES).map((name, idx) => (
                <button
                  key={idx}
                  type="button"
                  className="sample-goal-btn"
                  onClick={() => setYamlInput(WORKFLOW_TEMPLATES[name])}
                  disabled={isRunning}
                  style={{ fontSize: '0.74rem', padding: '4px 10px' }}
                >
                  {name}
                </button>
              ))}
            </div>
          </div>

          <textarea
            className="input-goal"
            value={yamlInput}
            onChange={(e) => setYamlInput(e.target.value)}
            disabled={isRunning}
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.85rem',
              lineHeight: '1.45',
              minHeight: '380px',
              color: 'var(--text-main)'
            }}
            placeholder="Paste or write RFC-0001 YAML workflow spec here..."
          />

          {/* Action Buttons */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: '12px', marginTop: 'auto' }}>
            <button
              type="button"
              className="btn-clotra-secondary"
              onClick={onSimulate}
              disabled={isRunning || !yamlInput.trim()}
            >
              <Eye size={16} /> Pre-Flight Simulation
            </button>

            <button
              className="btn-clotra-primary"
              onClick={onExecute}
              disabled={isRunning || !yamlInput.trim()}
            >
              <Play size={16} fill="currentColor" />
              {isRunning ? 'Executing Pipeline...' : 'Execute Workflow'}
            </button>
          </div>
        </div>

        {/* Right Column: Pre-Flight Simulation & AST Inspector */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <DslInspector dsl={compiledDsl} yamlDsl={yamlDsl} simulation={simulation} />
        </div>
      </div>

      {/* Output Viewer when run finishes */}
      {runDetails && (
        <OutputViewer runDetails={runDetails} lastEvent={lastEvent} />
      )}
    </div>
  );
}
