import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface SqlEditorProps {
  filename: string;
  codeLines: string[];
  variant?: "bad" | "good" | "neutral";
}

const SQL_KEYWORDS = new Set([
  "SELECT",
  "FROM",
  "WHERE",
  "JOIN",
  "INNER",
  "LEFT",
  "RIGHT",
  "FULL",
  "ON",
  "AS",
  "AND",
  "OR",
  "NOT",
  "IN",
  "EXISTS",
  "SUM",
  "COUNT",
  "AVG",
  "MIN",
  "MAX",
  "GROUP",
  "ORDER",
  "BY",
  "HAVING",
  "DISTINCT",
  "CASE",
  "WHEN",
  "THEN",
  "ELSE",
  "END",
  "BETWEEN",
  "IS",
  "NULL",
]);

function renderSqlLine(line: string): React.ReactNode {
  const trimmed = line.trimStart();
  if (trimmed.startsWith("--")) {
    return <span style={{ color: "#64748b" }}>{line}</span>;
  }

  // Tokenize preserving whitespace, strings, numbers, punctuation and words
  const tokens = line.split(/(\s+|'[^']*'|"[^"]*"|[(),.=<>!]+|\b\w+\b)/g).filter(Boolean);
  return tokens.map((tok, i) => {
    if (tok.startsWith("'") || tok.startsWith('"')) {
      return (
        <span key={i} style={{ color: "#4ade80" }}>
          {tok}
        </span>
      );
    }
    if (/^\d+(\.\d+)?$/.test(tok)) {
      return (
        <span key={i} style={{ color: "#fbbf24" }}>
          {tok}
        </span>
      );
    }
    if (SQL_KEYWORDS.has(tok.toUpperCase())) {
      return (
        <span key={i} style={{ color: "#38bdf8", fontWeight: 700 }}>
          {tok}
        </span>
      );
    }
    return (
      <span key={i} style={{ color: "#f1f5f9" }}>
        {tok}
      </span>
    );
  });
}

export const SqlEditor: React.FC<SqlEditorProps> = ({
  filename,
  codeLines,
  variant = "neutral",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 120 } });
  const visibleLines = Math.min(codeLines.length, Math.floor(frame / 5) + 1);

  const accent =
    variant === "bad" ? "#ef4444" : variant === "good" ? "#10b981" : "#6366f1";
  const badgeText =
    variant === "bad" ? "CONSULTA MALA" : variant === "good" ? "CORREGIDA" : "SQL";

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
        fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
      }}
    >
      {/* Header bar */}
      <div
        style={{
          background: "#1e293b",
          padding: "20px 28px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          borderBottom: "1px solid rgba(255,255,255,0.08)",
        }}
      >
        <span style={{ color: "#e2e8f0", fontSize: "26px", fontWeight: 600 }}>
          {filename}
        </span>
        <span
          style={{
            background: accent,
            color: "#ffffff",
            fontSize: "20px",
            fontWeight: 800,
            padding: "6px 14px",
            borderRadius: "8px",
            letterSpacing: "0.06em",
            fontFamily: "'Inter', system-ui, sans-serif",
          }}
        >
          {badgeText}
        </span>
      </div>

      {/* Code body */}
      <div
        style={{
          padding: "36px 28px",
          fontSize: "34px",
          lineHeight: 1.55,
          display: "flex",
          flexDirection: "column",
          gap: "6px",
        }}
      >
        {codeLines.slice(0, visibleLines).map((line, idx) => (
          <div key={idx} style={{ display: "flex", gap: "20px", alignItems: "flex-start" }}>
            <span
              style={{
                color: "#475569",
                width: "40px",
                textAlign: "right",
                userSelect: "none",
                flexShrink: 0,
              }}
            >
              {idx + 1}
            </span>
            <span style={{ whiteSpace: "pre-wrap", wordBreak: "break-word" }}>
              {renderSqlLine(line || " ")}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};
