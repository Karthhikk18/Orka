import React from 'react';
import { Compass, Code, ShieldCheck, CheckCircle2, Layers } from 'lucide-react';

export function AgentTeamViewer({ agentTurns, isRunning }) {
  const plannerTurn = agentTurns.find((t) => t.role === 'planner');
  const coderTurn = agentTurns.find((t) => t.role === 'coder');
  const qaTurn = agentTurns.find((t) => t.role === 'qa');

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Layers size={20} color="var(--secondary-accent)" />
          <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: '1.2rem', fontWeight: '700', color: 'var(--text-main)' }}>
            Multi-Agent Team Collaboration
          </h3>
        </div>
        <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)', fontWeight: '500' }}>
          Slice 2: LangGraph Team Architecture
        </span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1.25rem' }}>
        {/* Card 1: Planner Agent */}
        <div
          style={{
            background: 'var(--agent-planner-bg)',
            backdropFilter: 'blur(16px)',
            WebkitBackdropFilter: 'blur(16px)',
            border: plannerTurn ? '1px solid var(--cyan-accent)' : '1px solid var(--agent-planner-border)',
            borderRadius: '16px',
            padding: '1.35rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            boxShadow: plannerTurn ? '0 8px 24px rgba(6, 182, 212, 0.2), inset 0 1px 0 rgba(255,255,255,0.2)' : '0 4px 16px rgba(0,0,0,0.15), inset 0 1px 0 rgba(255,255,255,0.1)',
            transition: 'all 0.3s ease'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Compass size={18} color="var(--cyan-accent)" />
              <span style={{ fontWeight: '700', fontSize: '0.95rem', color: 'var(--text-main)' }}>Planner Agent</span>
            </div>
            <span
              style={{
                fontSize: '0.7rem',
                padding: '3px 10px',
                borderRadius: '6px',
                background: 'rgba(6, 182, 212, 0.18)',
                color: 'var(--cyan-accent)',
                fontWeight: '700',
                letterSpacing: '0.5px',
                border: '1px solid rgba(6, 182, 212, 0.35)'
              }}
            >
              {plannerTurn ? 'DECOMPOSED' : isRunning ? 'PLANNING...' : 'IDLE'}
            </span>
          </div>

          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Goal decomposition & subtask dependency DAG mapping.
          </div>

          {plannerTurn ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              {plannerTurn.artifacts?.subtasks?.map((st) => (
                <div
                  key={st.step}
                  style={{
                    background: 'var(--card-nested-bg)',
                    backdropFilter: 'blur(8px)',
                    border: '1px solid var(--card-nested-border)',
                    borderRadius: '8px',
                    padding: '8px 10px',
                    fontSize: '0.78rem',
                    boxShadow: 'var(--card-nested-shadow)'
                  }}
                >
                  <div style={{ fontWeight: '600', color: 'var(--text-main)' }}>
                    Step {st.step}: {st.title}
                  </div>
                  <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem', marginTop: '2px' }}>{st.description}</div>
                </div>
              ))}
            </div>
          ) : (
            <div style={{ color: 'var(--text-dim)', fontSize: '0.8rem', fontStyle: 'italic', marginTop: 'auto' }}>
              Waiting for execution launch...
            </div>
          )}
        </div>

        {/* Card 2: Coder / Engineer Agent */}
        <div
          style={{
            background: 'var(--agent-coder-bg)',
            backdropFilter: 'blur(16px)',
            WebkitBackdropFilter: 'blur(16px)',
            border: coderTurn ? '1px solid var(--secondary-accent)' : '1px solid var(--agent-coder-border)',
            borderRadius: '16px',
            padding: '1.35rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            boxShadow: coderTurn ? '0 8px 24px rgba(168, 85, 247, 0.2), inset 0 1px 0 rgba(255,255,255,0.2)' : '0 4px 16px rgba(0,0,0,0.15), inset 0 1px 0 rgba(255,255,255,0.1)',
            transition: 'all 0.3s ease'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Code size={18} color="var(--secondary-accent)" />
              <span style={{ fontWeight: '700', fontSize: '0.95rem', color: 'var(--text-main)' }}>Engineer Agent</span>
            </div>
            <span
              style={{
                fontSize: '0.7rem',
                padding: '3px 10px',
                borderRadius: '6px',
                background: 'rgba(168, 85, 247, 0.18)',
                color: 'var(--secondary-accent)',
                fontWeight: '700',
                letterSpacing: '0.5px',
                border: '1px solid rgba(168, 85, 247, 0.35)'
              }}
            >
              {coderTurn ? 'SYNTHESIZED' : isRunning ? 'CODING...' : 'IDLE'}
            </span>
          </div>

          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Synthesizes & executes code in isolated execution sandbox.
          </div>

          {coderTurn ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              <pre
                style={{
                  background: 'var(--code-bg)',
                  backdropFilter: 'blur(10px)',
                  border: '1px solid var(--code-border)',
                  borderRadius: '8px',
                  padding: '10px',
                  fontFamily: 'var(--font-mono)',
                  fontSize: '0.74rem',
                  color: '#c084fc',
                  overflowX: 'auto',
                  maxHeight: '120px',
                  lineHeight: '1.45',
                  boxShadow: 'inset 0 2px 6px rgba(0, 0, 0, 0.4)'
                }}
              >
                {coderTurn.artifacts?.generated_code}
              </pre>
            </div>
          ) : (
            <div style={{ color: 'var(--text-dim)', fontSize: '0.8rem', fontStyle: 'italic', marginTop: 'auto' }}>
              Awaiting Planner input...
            </div>
          )}
        </div>

        {/* Card 3: QA Inspector Agent */}
        <div
          style={{
            background: 'var(--agent-qa-bg)',
            backdropFilter: 'blur(16px)',
            WebkitBackdropFilter: 'blur(16px)',
            border: qaTurn ? '1px solid var(--emerald-accent)' : '1px solid var(--agent-qa-border)',
            borderRadius: '16px',
            padding: '1.35rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            boxShadow: qaTurn ? '0 8px 24px rgba(16, 185, 129, 0.2), inset 0 1px 0 rgba(255,255,255,0.2)' : '0 4px 16px rgba(0,0,0,0.15), inset 0 1px 0 rgba(255,255,255,0.1)',
            transition: 'all 0.3s ease'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <ShieldCheck size={18} color="var(--emerald-accent)" />
              <span style={{ fontWeight: '700', fontSize: '0.95rem', color: 'var(--text-main)' }}>QA Inspector</span>
            </div>
            <span
              style={{
                fontSize: '0.7rem',
                padding: '3px 10px',
                borderRadius: '6px',
                background: 'rgba(16, 185, 129, 0.15)',
                color: 'var(--emerald-accent)',
                fontWeight: '700',
                letterSpacing: '0.5px',
                border: '1px solid rgba(16, 185, 129, 0.35)'
              }}
            >
              {qaTurn ? `${qaTurn.artifacts?.verdict}` : isRunning ? 'REVIEWING...' : 'IDLE'}
            </span>
          </div>

          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Evaluates outputs, checks policies, & scores quality.
          </div>

          {qaTurn ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: 'var(--card-nested-bg)', backdropFilter: 'blur(8px)', padding: '8px 12px', borderRadius: '10px', border: '1px solid var(--card-nested-border)', boxShadow: 'var(--card-nested-shadow)' }}>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: '600' }}>QA Score:</span>
                <span style={{ fontSize: '1.2rem', fontWeight: '800', fontFamily: 'var(--font-mono)', color: 'var(--emerald-accent)' }}>
                  {qaTurn.artifacts?.qa_score}/100
                </span>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                {qaTurn.artifacts?.review_notes?.map((note, idx) => (
                  <div key={idx} style={{ fontSize: '0.74rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <CheckCircle2 size={13} color="var(--emerald-accent)" /> {note}
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div style={{ color: 'var(--text-dim)', fontSize: '0.8rem', fontStyle: 'italic', marginTop: 'auto' }}>
              Awaiting Coder output...
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
