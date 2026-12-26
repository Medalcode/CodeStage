import "./index.css";
import { Composition, getInputProps } from "remotion";
import {
  CodeStageVerticalVideo,
  VerticalScript,
} from "./CodeStageVertical/CodeStageVerticalVideo";

const DEFAULT_VERTICAL_SCRIPT: VerticalScript = {
  title: "CodeStage",
  motor: "sqlite",
  scenes: [],
};

export const RemotionRoot: React.FC = () => {
  const inputProps: any = getInputProps();

  return (
    <Composition
      id="CodeStageVertical"
      component={CodeStageVerticalVideo}
      durationInFrames={1470}
      fps={30}
      width={1080}
      height={1920}
      calculateMetadata={({ props }) => {
        const script: VerticalScript =
          (props as any).script || inputProps.script || DEFAULT_VERTICAL_SCRIPT;
        const totalFrames = (script.scenes || []).reduce(
          (acc: number, scene: any) => acc + (scene.durationInFrames || 210),
          0
        );
        return {
          durationInFrames: totalFrames || 210,
          props: { script },
        };
      }}
      defaultProps={{ script: DEFAULT_VERTICAL_SCRIPT }}
    />
  );
};
