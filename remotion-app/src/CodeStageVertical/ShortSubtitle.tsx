import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";

export interface SubtitleSegment {
  text: string;
  startFrame: number;
  durationInFrames: number;
  audioFile?: string;
}

export interface ShortSubtitleProps {
  text: string;
  segments?: SubtitleSegment[];
}

function splitIntoChunks(text: string, maxChars = 48): string[] {
  const words = text.trim().split(/\s+/);
  const chunks: string[] = [];
  let current = "";

  for (const word of words) {
    if (!current) {
      current = word;
    } else if (current.length + 1 + word.length <= maxChars) {
      current += ` ${word}`;
    } else {
      chunks.push(current);
      current = word;
    }
  }
  if (current) {
    chunks.push(current);
  }
  return chunks.length > 0 ? chunks : [text];
}

export const ShortSubtitle: React.FC<ShortSubtitleProps> = ({ text, segments }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  let activeText = "";
  if (segments && segments.length > 0) {
    const active = segments.find(
      (s) => frame >= s.startFrame && frame < s.startFrame + s.durationInFrames
    );
    activeText = active ? active.text : segments[segments.length - 1].text;
  } else {
    const chunks = splitIntoChunks(text, 48);
    const framesPerChunk = Math.max(1, durationInFrames / chunks.length);
    const activeIdx = Math.min(chunks.length - 1, Math.floor(frame / framesPerChunk));
    activeText = chunks[activeIdx];
  }

  return (
    <div
      style={{
        position: "absolute",
        bottom: "250px",
        left: "64px",
        right: "88px",
        display: "flex",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          background: "rgba(15, 23, 42, 0.92)",
          border: "1px solid rgba(148, 163, 184, 0.35)",
          borderRadius: "16px",
          padding: "18px 28px",
          fontSize: "40px",
          fontWeight: 700,
          lineHeight: 1.3,
          color: "#f8fafc",
          textAlign: "center",
          fontFamily: "'Inter', system-ui, sans-serif",
          display: "-webkit-box",
          WebkitLineClamp: 2,
          WebkitBoxOrient: "vertical",
          overflow: "hidden",
        }}
      >
        {activeText}
      </div>
    </div>
  );
};
