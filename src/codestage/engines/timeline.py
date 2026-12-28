"""Timeline Engine: cómputo determinista de frames (INV-5).

Mismo input (duraciones, fps, paddings) → mismo timeline. Funciones puras,
sin I/O ni dependencias de infraestructura.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

DEFAULT_FPS = 30
MIN_SEGMENT_FRAMES = 15
SCENE_PADDING_FRAMES = 8
OUTRO_PADDING_FRAMES = 18
EMPTY_SCENE_FRAMES = 90


@dataclass(frozen=True)
class SegmentTiming:
    text: str
    start_frame: int
    duration_frames: int
    duration_sec: float


@dataclass(frozen=True)
class SceneTiming:
    scene_id: str
    segments: list[SegmentTiming]
    duration_frames: int


@dataclass(frozen=True)
class Timeline:
    fps: int
    scenes: list[SceneTiming]

    @property
    def total_frames(self) -> int:
        return sum(scene.duration_frames for scene in self.scenes)


def compute_segment_frames(duration_sec: float, fps: int = DEFAULT_FPS) -> int:
    """Frames de un segmento: max(MIN_SEGMENT_FRAMES, ceil(duración * fps))."""
    return max(MIN_SEGMENT_FRAMES, math.ceil(duration_sec * fps))


def compute_scene_timing(
    scene_id: str,
    phrases: list[tuple[str, float]],
    fps: int = DEFAULT_FPS,
    is_last: bool = False,
) -> SceneTiming:
    """Timing determinista de una escena: frames secuenciales + padding de escena/outro."""
    if not phrases:
        return SceneTiming(scene_id=scene_id, segments=[], duration_frames=EMPTY_SCENE_FRAMES)

    padding = OUTRO_PADDING_FRAMES if is_last else SCENE_PADDING_FRAMES
    segments: list[SegmentTiming] = []
    cursor = 0
    for text, duration_sec in phrases:
        frames = compute_segment_frames(duration_sec, fps)
        segments.append(
            SegmentTiming(
                text=text,
                start_frame=cursor,
                duration_frames=frames,
                duration_sec=round(duration_sec, 3),
            )
        )
        cursor += frames
    return SceneTiming(scene_id=scene_id, segments=segments, duration_frames=cursor + padding)


def build_timeline(scene_timings: list[SceneTiming], fps: int = DEFAULT_FPS) -> Timeline:
    """Ensambla el timeline completo a partir de los timings de escena."""
    return Timeline(fps=fps, scenes=list(scene_timings))