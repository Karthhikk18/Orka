import React from 'react';
import { Cpu, Terminal, Play, Eye, Activity, RotateCcw } from 'lucide-react';
import { CompilerStepper } from '../components/CompilerStepper';
import { EventFeed } from '../components/EventFeed';
import { OutputViewer } from '../components/OutputViewer';

const ENGINE_GOALS = [
  "Calculate server uptime metrics and ping stats",
  "Check system memory and disk utilization",
  "Deploy microservice container to k8s cluster"
];

export function EnginePage({ 
  goal, 
  setGoal, 
  onSimulate, 
  onExecute, 
  isRunning, 
  currentStatus, 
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
            <Cpu size={24} color="var(--cyan-accent)" />
            <h1 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.8rem', fontWeight: '700', color: 'var(--text-main)' }}>
              Universal Kernel Engine
            </h1>
          </div>
          <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            AOT Goal Intent Compiler, Universal Node Scheduler, and Monotonic Event Store.
          </p>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--cyan-accent)', background: 'var(--card-nested-bg)', padding: '5px 12px', borderRadius: '9999px', border: '1px solid var(--glass-border)', fontWeight: '700' }}>
            Slice 1 & 4 Operational
          </span>
        </div>
      </div>

      {/* Goal Intent Input Console */}
      <div className="glass-panel" style={{ padding: '1.75rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <label style={{ fontSize: '0.9rem', fontWeight: '700', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Terminal size={18} color="var(--primary-accent)" />
            Target Execution Objective / Intent:
          </label>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
            Kernel AOT Analyzer
          </span>
        </div>

        <textarea
          className="input-goal"
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          placeholder="e.g. Calculate server uptime metrics and ping stats..."
          disabled={isRunning}
          style={{ minHeight: '90px' }}
        />

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.78rem', color: 'var(--text-dim)', fontWeight: '600' }}>
              Goal Presets:
            </span>
            {ENGINE_GOALS.map((sg, idx) => (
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

          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <button
              type="button"
              className="btn-clotra-secondary"
              onClick={onSimulate}
              disabled={isRunning || !goal.trim()}
            >
              <Eye size={16} /> Pre-Flight Simulation
            </button>

            <button
              className="btn-clotra-primary"
              onClick={onExecute}
              disabled={isRunning || !goal.trim()}
            >
              <Play size={16} fill="currentColor" />
              {isRunning ? 'Compiling & Executing...' : 'Execute on Kernel'}
            </button>
          </div>
        </div>
      </div>

      {/* Compiler Execution Stepper */}
      <CompilerStepper currentStatus={currentStatus} />

      {/* 2-Column Terminal Output & Event Stream */}
      <div className="main-grid">
        <OutputViewer runDetails={runDetails} lastEvent={lastEvent} />
        <EventFeed events={events} />
      </div>
    </div>
  );
}
