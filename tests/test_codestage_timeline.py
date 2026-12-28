"""Pruebas del Timeline Engine (Seam C): determinismo y frames exactos.

Valores esperados calculados a mano desde la fórmula del contrato
(max(15, ceil(dur*fps)), padding escena=8 / outro=18), no recomputados por el código.
"""

from codestage.engines.timeline import (
    DEFAULT_FPS,
    OUTRO_PADDING_FRAMES,
    SCENE_PADDING_FRAMES,
    build_timeline,
    compute_scene_timing,
    compute_segment_frames,
)


def test_compute_segment_frames_usa_formula_documentada():
    assert compute_segment_frames(1.0, fps=30) == 30
    assert compute_segment_frames(2.0, fps=30) == 60
    assert compute_segment_frames(0.1, fps=30) == 15  # mínimo de 15 frames
    assert compute_segment_frames(0.5, fps=30) == 15  # ceil(15)=15


def test_compute_scene_timing_acumula_frames_y_padding_de_escena():
    timing = compute_scene_timing("s1", [("uno", 1.0), ("dos", 2.0)], fps=30, is_last=False)

    assert timing.scene_id == "s1"
    assert len(timing.segments) == 2
    assert timing.segments[0].start_frame == 0
    assert timing.segments[0].duration_frames == 30
    assert timing.segments[1].start_frame == 30
    assert timing.segments[1].duration_frames == 60
    assert timing.duration_frames == 90 + SCENE_PADDING_FRAMES  # 98


def test_compute_scene_timing_ultima_escena_usa_padding_de_outro():
    timing = compute_scene_timing("s7", [("cierre", 1.0)], fps=30, is_last=True)

    assert timing.duration_frames == 30 + OUTRO_PADDING_FRAMES  # 48


def test_compute_scene_timing_sin_frases_usa_duracion_por_defecto():
    timing = compute_scene_timing("s4", [], fps=30)

    assert timing.segments == []
    assert timing.duration_frames == 90


def test_timeline_es_determinista_mismo_input_mismo_output():
    frases = [("a", 1.5), ("b", 0.2)]
    t1 = compute_scene_timing("s1", frases, fps=DEFAULT_FPS)
    t2 = compute_scene_timing("s1", frases, fps=DEFAULT_FPS)

    assert t1 == t2


def test_build_timeline_suma_frames_totales():
    s1 = compute_scene_timing("s1", [("uno", 1.0)], fps=30)  # 30 + 8 = 38
    s2 = compute_scene_timing("s2", [("dos", 2.0)], fps=30, is_last=True)  # 60 + 18 = 78
    timeline = build_timeline([s1, s2], fps=30)

    assert timeline.fps == 30
    assert timeline.total_frames == 38 + 78  # 116