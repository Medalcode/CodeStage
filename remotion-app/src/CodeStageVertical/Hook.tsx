import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface HookProps {
  title: string;
  realLabel: string;
  realValue: string;
  fakeLabel: string;
  fakeValue: string;
}

export const Hook: React.FC<HookProps> = ({
  title,
  realLabel,
  realValue,
  fakeLabel,
  fakeValue,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const fakePop = spring({ frame: frame - 8, fps, config: { damping: 12, stiffness: 140 } });
  const opacity = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });

  return (
    <div
      style={{
        width: "100%",
        display: "flex",
        flexDirection: "column",
        gap: "44px",
        opacity,
        transform: `translateY(${(1 - enter) * 28}px)`,
        fontFamily: "'Inter', system-ui, sans-serif",
      }}
    >
      <div
        style={{
          fontSize: "48px",
          fontWeight: 800,
          lineHeight: 1.15,
          color: "#f8fafc",
          letterSpacing: "-0.02em",
        }}
      >
        {title}
      </div>

      <div
        style={{
          background: "rgba(16, 185, 129, 0.14)",
          border: "2px solid #10b981",
          borderRadius: "24px",
          padding: "40px 44px",
          display: "flex",
          flexDirection: "column",
          gap: "12px",
        }}
      >
        <span style={{ fontSize: "28px", fontWeight: 700, color: "#6ee7b7", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          {realLabel}
        </span>
        <span style={{ fontSize: "108px", fontWeight: 900, color: "#ecfdf5", fontFamily: "'JetBrains Mono', monospace", lineHeight: 1 }}>
          {realValue}
        </span>
      </div>

      <div
        style={{
          background: "rgba(239, 68, 68, 0.14)",
          border: "2px solid #ef4444",
          borderRadius: "24px",
          padding: "40px 44px",
          display: "flex",
          flexDirection: "column",
          gap: "12px",
          transform: `scale(${interpolate(fakePop, [0, 1], [0.92, 1])})`,
        }}
      >
        <span style={{ fontSize: "28px", fontWeight: 700, color: "#fca5a5", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          {fakeLabel}
        </span>
        <span style={{ fontSize: "108px", fontWeight: 900, color: "#fef2f2", fontFamily: "'JetBrains Mono', monospace", lineHeight: 1 }}>
          {fakeValue}
        </span>
      </div>
    </div>
  );
};
