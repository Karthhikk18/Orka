import React from 'react';
import { Activity, ArrowRight } from 'lucide-react';

export function EventFeed({ events }) {
  const getEventBadge = (type) => {
    switch (type) {
      case 'WorkflowCreated':
        return { bg: 'rgba(99, 102, 241, 0.16)', color: 'var(--primary-accent)', text: 'INIT' };
      case 'CompilationStarted':
      case 'CompilationCompleted':
        return { bg: 'rgba(6, 182, 212, 0.16)', color: 'var(--cyan-accent)', text: 'COMPILER' };
      case 'TaskExecuted':
        return { bg: 'rgba(168, 85, 247, 0.16)', color: 'var(--secondary-accent)', text: 'EXECUTE' };
      case 'PlannerDecomposedGoal':
        return { bg: 'rgba(6, 182, 212, 0.16)', color: 'var(--cyan-accent)', text: 'PLANNER' };
      case 'CoderGeneratedCode':
        return { bg: 'rgba(168, 85, 247, 0.16)', color: 'var(--secondary-accent)', text: 'CODER' };
      case 'QAValidatedOutput':
        return { bg: 'rgba(16, 185, 129, 0.16)', color: 'var(--emerald-accent)', text: 'QA' };
      case 'WorkflowCompleted':
        return { bg: 'rgba(16, 185, 129, 0.16)', color: 'var(--emerald-accent)', text: 'DONE' };
      default:
        return { bg: 'rgba(99, 102, 241, 0.12)', color: 'var(--primary-accent)', text: 'EVENT' };
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem', height: '100%' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Activity size={18} color="var(--primary-accent)" />
          <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.1rem', fontWeight: '700', color: 'var(--text-main)' }}>
            Event Store Trace Stream
          </h3>
        </div>
        <span style={{ fontSize: '0.78rem', color: 'var(--text-dim)', fontWeight: '600' }}>
          {events.length} Events Recorded
        </span>
      </div>

      <div style={{ flex: 1, minHeight: '260px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '10px' }}>
        {events.length === 0 ? (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'var(--text-dim)', fontSize: '0.85rem' }}>
            No trace events yet. Trigger a goal execution...
          </div>
        ) : (
          events.map((evt, idx) => {
            const badge = getEventBadge(evt.event_type);
            const timeStr = new Date(evt.created_at || Date.now()).toLocaleTimeString();

            return (
              <div
                key={evt.id || idx}
                style={{
                  background: 'var(--card-nested-bg)',
                  backdropFilter: 'blur(10px)',
                  WebkitBackdropFilter: 'blur(10px)',
                  border: '1px solid var(--card-nested-border)',
                  borderRadius: '12px',
                  padding: '12px 14px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '6px',
                  boxShadow: 'var(--card-nested-shadow)',
                  transition: 'all 0.25s ease'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span
                      style={{
                        padding: '3px 8px',
                        borderRadius: '6px',
                        fontSize: '0.72rem',
                        fontWeight: '800',
                        fontFamily: 'var(--font-mono)',
                        background: badge.bg,
                        color: badge.color,
                        letterSpacing: '0.5px'
                      }}
                    >
                      {badge.text}
                    </span>
                    <span style={{ fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-main)' }}>
                      {evt.event_type}
                    </span>
                  </div>
                  <span style={{ fontSize: '0.74rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                    {timeStr}
                  </span>
                </div>

                <div style={{ fontSize: '0.84rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '6px', lineHeight: '1.4' }}>
                  <ArrowRight size={13} color="var(--primary-accent)" style={{ flexShrink: 0 }} />
                  <span>{evt.message}</span>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
