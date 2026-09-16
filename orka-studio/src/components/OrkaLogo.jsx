import React from 'react';

export function OrkaLogo({ size = 38, showWordmark = true }) {
  return (
    <div className="orka-brand-container">
      <div className="orka-logo-badge" style={{ width: size, height: size }}>
        <svg 
          viewBox="0 0 48 48" 
          width={size} 
          height={size} 
          fill="none" 
          xmlns="http://www.w3.org/2000/svg"
          className="orka-logo-svg"
        >
          <defs>
            <linearGradient id="orkaGradPrimary" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#38bdf8" />
              <stop offset="45%" stopColor="#818cf8" />
              <stop offset="100%" stopColor="#c084fc" />
            </linearGradient>
            <linearGradient id="orkaGradDark" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#000000" />
              <stop offset="100%" stopColor="#18181b" />
            </linearGradient>
          </defs>

          {/* Luminous Outer Glass Halo */}
          <circle 
            cx="24" 
            cy="24" 
            r="22" 
            className="orka-logo-halo" 
          />

          {/* Orbit Dynamic Sweep Ring */}
          <path
            d="M 37 14 C 40 18.5 41 23.5 39.5 28.5 C 37 36.5 29 42 20 41 C 11.5 40 5.5 32.5 6.2 24 C 6.8 16 13.5 9 22 8 C 24 7.8 26 8.2 28 9"
            stroke="url(#orkaGradPrimary)"
            strokeWidth="3"
            strokeLinecap="round"
            className="orka-orbit-stroke"
          />

          {/* Stylized Apex Orca Dorsal Fin */}
          <path
            d="M 15 32 C 16.5 24 21 17 27.5 9 C 29 7 31.2 8.5 30 11.2 C 28.5 15.5 26.5 21 28 25 C 29.5 29 33.5 31 34.5 35 C 35.2 37.8 32 39.5 28.5 38.5 C 22.5 37 17.5 35.5 15 32 Z"
            fill="url(#orkaGradPrimary)"
            className="orka-fin-fill"
          />

          {/* Apex Core Energy Beacon */}
          <circle 
            cx="22" 
            cy="20" 
            r="2.2" 
            fill="#ffffff" 
            className="orka-eye-beacon"
          />
        </svg>
      </div>

      {showWordmark && (
        <div className="orka-brand-text">
          <span className="logo-title">ORKA</span>
          <span className="logo-subtitle">AI RUNTIME</span>
        </div>
      )}
    </div>
  );
}
