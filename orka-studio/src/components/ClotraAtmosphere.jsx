import React from 'react';
import { CheckCircle2 } from 'lucide-react';

export function ClotraAtmosphere({ onCenterPulseClick }) {
  return (
    <div className="clotra-atmosphere" aria-hidden="true">
      {/* Left Fan-Ray Mesh Flare */}
      <div className="clotra-ray-mesh-left" />

      {/* Right Fan-Ray Mesh Flare */}
      <div className="clotra-ray-mesh-right" />

      {/* Luminous Curved Celestial Horizon Arch */}
      <div className="clotra-horizon-arch" />

      {/* Concentric Pulse Ripple Rings in Bottom Center */}
      <div className="clotra-target-ripple">
        <div className="clotra-target-ripple-inner">
          <button
            type="button"
            className="clotra-target-center-button"
            onClick={onCenterPulseClick}
            title="ORKA Self-Optimizing Runtime Core"
          >
            <CheckCircle2 size={24} />
          </button>
        </div>
      </div>
    </div>
  );
}
