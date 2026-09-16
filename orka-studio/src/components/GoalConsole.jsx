import React from 'react';
import { Play, Sparkles, Terminal, Users, Cpu, FileCode2, Eye } from 'lucide-react';

const SUGGESTED_GOALS = [
  "Build python revenue projection calculator and test metrics",
  "Check server ping & system memory uptime",
  "Deploy microservice container to k8s cluster"
];

const SAMPLE_YAML_TEMPLATES = {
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

export function GoalConsole({ 
  goal, 
  setGoal, 
  onSubmit, 
  onSimulate, 
  isRunning, 
  executionMode, 
  setExecutionMode,
  yamlInput,
  setYamlInput
}) {
  const isYaml = executionMode === 'yamldsl';

  return (
    <div id="execution-console" className="glass-panel" style={{ padding: '1.75rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Terminal size={20} color="var(--primary-accent)" />
          <h2 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.25rem', fontWeight: '700', color: 'var(--text-main)' }}>
            Execution Console
          </h2>
        </div>

        {/* 3-Way Execution Mode Switcher */}
        <div className="mode-switcher-container">
          <button
            type="button"
            className={`mode-switch-btn ${executionMode === 'kernel' ? 'active' : ''}`}
            onClick={() => setExecutionMode('kernel')}
            disabled={isRunning}
          >
            <Cpu size={14} /> Kernel AST
          </button>

          <button
            type="button"
            className={`mode-switch-btn ${executionMode === 'multiagent' ? 'active' : ''}`}
            onClick={() => setExecutionMode('multiagent')}
            disabled={isRunning}
          >
            <Users size={14} /> Multi-Agent Team
          </button>

          <button
            type="button"
            className={`mode-switch-btn ${executionMode === 'yamldsl' ? 'active' : ''}`}
            onClick={() => {
              setExecutionMode('yamldsl');
              if (!yamlInput) {
                setYamlInput(SAMPLE_YAML_TEMPLATES["Production CI/CD Deploy"]);
              }
            }}
            disabled={isRunning}
          >
            <FileCode2 size={14} /> YAML DSL (RFC-0001)
          </button>
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {/* Input Area */}
        {isYaml ? (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
              <label style={{ fontSize: '0.82rem', fontWeight: '600', color: 'var(--text-muted)' }}>
                Orka Declarative Workflow DSL Specification:
              </label>
              <span style={{ fontSize: '0.75rem', color: 'var(--cyan-accent)', fontFamily: 'var(--font-mono)' }}>
                RFC-0001 Standard
              </span>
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
                minHeight: '170px',
                color: 'var(--text-main)'
              }}
              placeholder="Paste RFC-0001 YAML workflow spec here..."
            />
          </div>
        ) : (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
              <label style={{ fontSize: '0.82rem', fontWeight: '600', color: 'var(--text-muted)' }}>
                Target Objective / Natural Language Goal:
              </label>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>
                AOT Intent Analysis & Compiler
              </span>
            </div>
            <textarea
              className="input-goal"
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
              placeholder="e.g. Deploy microservice container to k8s cluster..."
              disabled={isRunning}
            />
          </div>
        )}

        {/* Footer with Preset Chips & Actions */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
          {/* Preset Buttons */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.78rem', color: 'var(--text-dim)', fontWeight: '600' }}>
              Presets:
            </span>
            {isYaml ? (
              Object.keys(SAMPLE_YAML_TEMPLATES).map((name, idx) => (
                <button
                  key={idx}
                  type="button"
                  className="sample-goal-btn"
                  onClick={() => setYamlInput(SAMPLE_YAML_TEMPLATES[name])}
                  disabled={isRunning}
                >
                  {name}
                </button>
              ))
            ) : (
              SUGGESTED_GOALS.map((sg, idx) => (
                <button
                  key={idx}
                  type="button"
                  className="sample-goal-btn"
                  onClick={() => setGoal(sg)}
                  disabled={isRunning}
                >
                  {sg}
                </button>
              ))
            )}
          </div>

          {/* Action Buttons */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            {/* Dry-run Simulator Button */}
            <button
              type="button"
              className="btn-clotra-secondary"
              onClick={onSimulate}
              disabled={isRunning || (isYaml ? !yamlInput.trim() : !goal.trim())}
            >
              <Eye size={16} />
              Pre-Flight Simulation
            </button>

            {/* Launch / Execute Button */}
            <button
              className="btn-clotra-primary"
              onClick={onSubmit}
              disabled={isRunning || (isYaml ? !yamlInput.trim() : !goal.trim())}
            >
              <Play size={16} fill="currentColor" />
              {isRunning
                ? 'Processing...'
                : executionMode === 'multiagent'
                ? 'Launch Agent Team'
                : isYaml
                ? 'Execute YAML Workflow'
                : 'Execute Goal'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

