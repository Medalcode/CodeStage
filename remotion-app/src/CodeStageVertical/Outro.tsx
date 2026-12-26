import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface OutroProps {
  title: string;
  experiencia?: string;
}

export const Outro: React.FC<OutroProps> = ({ title, experiencia }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 110 } });
  const hasExperiencia = Boolean(experiencia && experiencia.trim().length > 0);

  return (
    <div
      style={{
        width: "100%",
        display: "flex",
        flexDirection: "column",
        gap: "36px",
        transform: `translateY(${(1 - enter) * 24}px)`,
        opacity: interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" }),
        fontFamily: "'Inter', system-ui, sans-serif",
      }}
    >
      <div
        style={{
          fontSize: "28px",
          fontWeight: 800,
          color: "#38bdf8",
          letterSpacing: "0.08em",
          textTransform: "uppercase",
        }}
      >
        Regla práctica
      </div>

      <div
        style={{
          fontSize: "58px",
          fontWeight: 900,
          lineHeight: 1.2,
          color: "#f8fafc",
          letterSpacing: "-0.02em",
        }}
      >
        {title}
      </div>

      {hasExperiencia && (
        <div
          style={{
            marginTop: "12px",
            borderLeft: "4px solid #10b981",
            padding: "20px 28px",
            background: "rgba(16, 185, 129, 0.1)",
            borderRadius: "0 16px 16px 0",
            fontSize: "34px",
            lineHeight: 1.4,
            color: "#e2e8f0",
            fontStyle: "italic",
          }}
        >
          “{experiencia!.trim()}”
        </div>
      )}
    </div>
  );
};
