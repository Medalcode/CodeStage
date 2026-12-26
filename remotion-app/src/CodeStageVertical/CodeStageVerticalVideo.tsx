import React from "react";
import { AbsoluteFill, Audio, Sequence, Series, staticFile } from "remotion";
import { Hook } from "./Hook";
import { SqlEditor } from "./SqlEditor";
import { ResultTable } from "./ResultTable";
import { Outro } from "./Outro";
import { ShortSubtitle, SubtitleSegment } from "./ShortSubtitle";

export interface VerticalScene {
  id: string;
  type: "hook" | "sql_editor" | "result_table" | "outro";
  durationInFrames?: number;
  speechText?: string;
  audioFile?: string;
  segments?: SubtitleSegment[];
  title?: string;
  realLabel?: string;
  realValue?: string;
  fakeLabel?: string;
  fakeValue?: string;
  filename?: string;
  variant?: "bad" | "good" | "neutral";
  codeLines?: string[];
  headers?: string[];
  rows?: Array<Array<string | number>>;
  experiencia?: string;
}

export interface VerticalScript {
  slug?: string;
  title: string;
  motor?: string;
  scenes: VerticalScene[];
}

export const CodeStageVerticalVideo: React.FC<{
  script: VerticalScript;
}> = ({ script }) => {
  const scenes = script?.scenes || [];

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(180deg, #0b1120 0%, #0f172a 100%)",
        color: "#f8fafc",
      }}
    >
      {/* Top branding strip inside safe zone */}
      <div
        style={{
          position: "absolute",
          top: "120px",
          left: "64px",
          right: "88px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: "24px",
          color: "#94a3b8",
        }}
      >
        <span style={{ fontWeight: 700, color: "#38bdf8" }}>CodeStage</span>
        {script?.motor && (
          <span
            style={{
              border: "1px solid rgba(148,163,184,0.35)",
              borderRadius: "8px",
              padding: "4px 12px",
              textTransform: "uppercase",
              fontSize: "20px",
            }}
          >
            {script.motor}
          </span>
        )}
      </div>

      <Series>
        {scenes.map((scene) => {
          const duration = scene.durationInFrames || 210;
          let content: React.ReactNode = null;

          if (scene.type === "hook") {
            content = (
              <Hook
                title={scene.title || script.title}
                realLabel={scene.realLabel || "Real"}
                realValue={scene.realValue || ""}
                fakeLabel={scene.fakeLabel || "Consulta mala"}
                fakeValue={scene.fakeValue || ""}
              />
            );
          } else if (scene.type === "sql_editor") {
            content = (
              <SqlEditor
                filename={scene.filename || "consulta.sql"}
                codeLines={scene.codeLines || []}
                variant={scene.variant}
              />
            );
          } else if (scene.type === "result_table") {
            content = (
              <ResultTable
                title={scene.title || "Resultado"}
                headers={scene.headers || []}
                rows={scene.rows || []}
                variant={scene.variant}
              />
            );
          } else if (scene.type === "outro") {
            content = (
              <Outro
                title={scene.title || script.title}
                experiencia={scene.experiencia}
              />
            );
          }

          return (
            <Series.Sequence key={scene.id} durationInFrames={duration}>
              <div
                style={{
                  position: "absolute",
                  top: "190px",
                  bottom: "390px",
                  left: "64px",
                  right: "88px",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                {scene.segments && scene.segments.length > 0
                  ? scene.segments.map((seg, idx) =>
                      seg.audioFile ? (
                        <Sequence
                          key={`${scene.id}-seg-${idx}`}
                          from={seg.startFrame}
                          durationInFrames={seg.durationInFrames}
                        >
                          <Audio src={staticFile(`audio/${seg.audioFile}`)} />
                        </Sequence>
                      ) : null
                    )
                  : scene.audioFile && (
                      <Audio src={staticFile(`audio/${scene.audioFile}`)} />
                    )}
                {content}
              </div>

              {(scene.speechText || (scene.segments && scene.segments.length > 0)) && (
                <ShortSubtitle
                  text={scene.speechText || ""}
                  segments={scene.segments}
                />
              )}
            </Series.Sequence>
          );
        })}
      </Series>
    </AbsoluteFill>
  );
};
