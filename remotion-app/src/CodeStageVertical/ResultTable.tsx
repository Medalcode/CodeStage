import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface ResultTableProps {
  title: string;
  headers: string[];
  rows: Array<Array<string | number>>;
  variant?: "bad" | "good" | "neutral";
}

export const ResultTable: React.FC<ResultTableProps> = ({
  title,
  headers,
  rows,
  variant = "neutral",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 120 } });
  const accent =
    variant === "bad" ? "#ef4444" : variant === "good" ? "#10b981" : "#6366f1";
  const singleValue = headers.length === 1 && rows.length === 1;

  return (
    <div
      style={{
        width: "100%",
        background: "#0f172a",
        borderRadius: "22px",
        border: `2px solid ${accent}`,
        overflow: "hidden",
        transform: `translateY(${(1 - enter) * 24}px)`,
        opacity: interpolate(frame, [0, 8], [0, 1], { extrapolateRight: "clamp" }),
        fontFamily: "'Inter', system-ui, sans-serif",
      }}
    >
      <div
        style={{
          background: "#1e293b",
          padding: "22px 30px",
          borderBottom: "1px solid rgba(255,255,255,0.08)",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
        }}
      >
        <span style={{ color: "#f8fafc", fontSize: "30px", fontWeight: 700 }}>
          {title}
        </span>
        <span style={{ color: accent, fontSize: "24px", fontWeight: 700, fontFamily: "'JetBrains Mono', monospace" }}>
          {rows.length} {rows.length === 1 ? "fila" : "filas"}
        </span>
      </div>

      <div style={{ padding: singleValue ? "64px 36px" : "32px 28px" }}>
        {singleValue ? (
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: "16px" }}>
            <span style={{ fontSize: "32px", color: "#94a3b8", fontWeight: 600, fontFamily: "'JetBrains Mono', monospace" }}>
              {headers[0]}
            </span>
            <span
              style={{
                fontSize: "120px",
                fontWeight: 900,
                color: variant === "bad" ? "#f87171" : variant === "good" ? "#34d399" : "#f8fafc",
                fontFamily: "'JetBrains Mono', monospace",
                lineHeight: 1,
              }}
            >
              {String(rows[0][0])}
            </span>
          </div>
        ) : (
          <table
            style={{
              width: "100%",
              borderCollapse: "collapse",
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: "32px",
            }}
          >
            <thead>
              <tr style={{ background: "#1e293b" }}>
                {headers.map((h, i) => (
                  <th
                    key={i}
                    style={{
                      padding: "20px 22px",
                      textAlign: "left",
                      color: "#93c5fd",
                      fontWeight: 700,
                      borderBottom: `2px solid ${accent}`,
                    }}
                  >
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((row, rIdx) => (
                <tr
                  key={rIdx}
                  style={{
                    background: rIdx % 2 === 0 ? "#0f172a" : "#131c31",
                    borderBottom: "1px solid rgba(255,255,255,0.08)",
                  }}
                >
                  {row.map((cell, cIdx) => (
                    <td
                      key={cIdx}
                      style={{
                        padding: "20px 22px",
                        color: "#f8fafc",
                        fontWeight: 500,
                      }}
                    >
                      {String(cell)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
