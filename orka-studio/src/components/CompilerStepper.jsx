import React from 'react';
import { CheckCircle2, Cpu, FileCode2, Layers, Loader2, PlayCircle } from 'lucide-react';

const STEPS = [
  { id: 'pending', label: 'Goal Received', icon: PlayCircle },
  { id: 'compiling', label: 'AST Compiler', icon: Cpu },
  { id: 'executing', label: 'Universal Graph Execution', icon: Layers },
  { id: 'completed', label: 'Outputs & Telemetry', icon: CheckCircle2 }
];

export function CompilerStepper({ currentStatus }) {
  const getStepState = (stepId, index) => {
    const statusOrder = ['pending', 'compiling', 'executing', 'completed'];
    const currentIdx = statusOrder.indexOf(currentStatus);
    
    if (currentStatus === 'failed') return 'failed';
    if (currentIdx > index) return 'completed';
    if (currentIdx === index) return 'active';
    return 'upcoming';
  };

  return (
    <div className="glass-panel" style={{ padding: '1.25rem 1.5rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        {STEPS.map((step, idx) => {
          const state = getStepState(step.id, idx);
          const Icon = step.icon;

          let badgeStyle = {
            background: 'var(--card-nested-bg)',
            color: 'var(--text-dim)',
            borderColor: 'var(--glass-border)',
            boxShadow: 'var(--card-nested-shadow), inset 0 1px 0 rgba(255,255,255,0.08)'
          };

          if (state === 'completed') {
            badgeStyle = {
              background: 'rgba(16, 185, 129, 0.15)',
              color: 'var(--emerald-accent)',
              borderColor: 'rgba(16, 185, 129, 0.4)',
              boxShadow: '0 0 16px rgba(16, 185, 129, 0.25), inset 0 1px 0 rgba(255,255,255,0.3)'
            };
          } else if (state === 'active') {
            badgeStyle = {
              background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.9), rgba(129, 140, 248, 0.95))',
              color: '#ffffff',
              borderColor: 'rgba(255, 255, 255, 0.5)',
              boxShadow: '0 0 20px rgba(99, 102, 241, 0.5), inset 0 1px 0 rgba(255,255,255,0.5)'
            };
          }

          return (
            <React.Fragment key={step.id}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div
                  className={state === 'active' ? 'pulse' : ''}
                  style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: '12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    border: '1px solid',
                    backdropFilter: 'blur(12px)',
                    WebkitBackdropFilter: 'blur(12px)',
                    transition: 'all 0.3s ease',
                    ...badgeStyle
                  }}
                >
                  {state === 'active' ? (
                    <Loader2 size={18} className="spin" style={{ animation: 'spin 1.5s linear infinite' }} />
                  ) : (
                    <Icon size={18} />
                  )}
                </div>
                <div>
                  <div style={{ fontSize: '0.85rem', fontWeight: '600', color: state === 'upcoming' ? 'var(--text-dim)' : 'var(--text-main)' }}>
                    {step.label}
                  </div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                    Step {idx + 1}
                  </div>
                </div>
              </div>

              {idx < STEPS.length - 1 && (
                <div
                  style={{
                    flex: 1,
                    height: '2px',
                    margin: '0 12px',
                    background: state === 'completed' ? 'var(--emerald-accent)' : 'var(--glass-border)',
                    transition: 'all 0.3s ease'
                  }}
                />
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
}
