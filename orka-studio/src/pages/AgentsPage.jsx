import React from 'react';
import { Users, Play, Eye, Sparkles, Compass, Code, ShieldCheck } from 'lucide-react';
import { AgentTeamViewer } from '../components/AgentTeamViewer';
import { EventFeed } from '../components/EventFeed';
import { OutputViewer } from '../components/OutputViewer';

const MULTIAGENT_PRESETS = [
  "Build python revenue projection calculator and test metrics",
  "Synthesize and validate quarterly financial forecasting microservice",
  "Construct resilient retry loop with automated error remediation"
];

export function AgentsPage({
  goal,
  setGoal,
  onExecute,
  isRunning,
  agentTurns,
  events,
  runDetails,
  lastEvent
}) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Page Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Users size={24} color="var(--secondary-accent)" />
            <h1 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.8rem', fontWeight: '700', color: 'var(--text-main)' }}>
              Multi-Agent Collaboration
            </h1>
          </div>
          <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            LangGraph Team Architecture: Planner goal decomposition, Engineer code generation, and QA policy inspector.
          </p>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--secondary-accent)', background: 'var(--card-nested-bg)', padding: '5px 12px', borderRadius: '9999px', border: '1px solid var(--glass-border)', fontWeight: '700' }}>
            Slice 2 Verified Team
          </span>
        </div>
      </div>

      {/* Multi-Agent Objective Input Console */}
      <div className="glass-panel" style={{ padding: '1.75rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <label style={{ fontSize: '0.9rem', fontWeight: '700', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Users size={18} color="var(--secondary-accent)" />
            Multi-Agent Team Mission:
          </label>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
            Coordinated 3-Agent Pipeline
          </span>
        </div>

        <textarea
          className="input-goal"
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          placeholder="e.g. Build python revenue projection calculator and test metrics..."
          disabled={isRunning}
          style={{ minHeight: '90px' }}
        />

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.78rem', color: 'var(--text-dim)', fontWeight: '600' }}>
              Team Presets:
            </span>
            {MULTIAGENT_PRESETS.map((sg, idx) => (
              <button
                key={idx}
                type="button"
                className="sample-goal-btn"
                onClick={() => setGoal(sg)}
                disabled={isRunning}
              >
                {sg}
              </button>
            ))}
          </div>

          <button
            className="btn-clotra-primary"
            onClick={onExecute}
            disabled={isRunning || !goal.trim()}
          >
            <Play size={16} fill="currentColor" />
            {isRunning ? 'Agents Collaborating...' : 'Launch Agent Team'}
          </button>
        </div>
      </div>

      {/* Interactive Agent Team Viewer */}
      <AgentTeamViewer agentTurns={agentTurns} isRunning={isRunning} />

      {/* 2-Column Inspector: Output & Trace Stream */}
      <div className="main-grid">
        <OutputViewer runDetails={runDetails} lastEvent={lastEvent} />
        <EventFeed events={events} />
      </div>
    </div>
  );
}
