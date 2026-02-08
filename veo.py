from pathlib import Path
import json


def build_motorboat_question_scenes() -> dict:
    scenes = [
        {
            "id": "scene_01",
            "start": 0.0,
            "end": 1.0,
            "duration": 1.0,
            "visual": "Wide aerial shot of a calm river flowing left to right; a small motorboat moves downstream.",
            "onscreen_text": {"text": "Physics Problem", "style": "fade_in"},
            "voiceover": "A motorboat is going downstream...",
            "camera": "Smooth follow forward along river course.",
            "transition": "push_forward",
            "sfx": {"ambience": "soft_river"},
            "environment": {"weather": "clear", "time": "day"},
        },
        {
            "id": "scene_02",
            "start": 1.0,
            "end": 2.0,
            "duration": 1.0,
            "visual": "Boat passes a floating wooden raft at a marked point labeled A on the riverbank.",
            "onscreen_text": {"text": "Boat overtakes a raft at point A"},
            "voiceover": "...and overtakes a raft at point A.",
            "camera": "Follow boat; slight pan to reveal label A.",
            "transition": "continuous_flow",
            "sfx": {"ambience": "soft_river"},
            "environment": {"markers": ["A"]},
        },
        {
            "id": "scene_03",
            "start": 2.0,
            "end": 3.2,
            "duration": 1.2,
            "visual": "Clock icon appears above the river; time ticks forward to 60 minutes; boat slows and turns around.",
            "onscreen_text": {"text": "After 60 minutes..."},
            "voiceover": "After sixty minutes, the boat turns back.",
            "camera": "Orbit slight then ease into boat rotation.",
            "transition": "rotate_then_reverse",
            "sfx": {"ambience": "soft_river"},
        },
        {
            "id": "scene_04",
            "start": 3.2,
            "end": 4.6,
            "duration": 1.4,
            "visual": "Boat moving upstream, approaching the raft again.",
            "onscreen_text": {"text": "Boat meets raft again"},
            "voiceover": "...and later passes the raft again...",
            "camera": "Gentle zoom to meeting point.",
            "transition": "ease_in_zoom",
            "sfx": {"ambience": "soft_river"},
        },
        {
            "id": "scene_05",
            "start": 4.6,
            "end": 5.8,
            "duration": 1.2,
            "visual": "River map overlay appears; distance marker shows 6.0 km from point A.",
            "onscreen_text": {"text": "Distance = 6.0 km from A", "style": "highlight"},
            "voiceover": "...at a distance of six kilometers from point A.",
            "camera": "Hold; overlay fades at end.",
            "transition": "overlay_fade",
            "sfx": {"ambience": "soft_river"},
        },
        {
            "id": "scene_06",
            "start": 5.8,
            "end": 7.0,
            "duration": 1.2,
            "visual": "Boat and raft freeze mid-frame; background slightly blurred.",
            "onscreen_text": {"text": "Engine power = constant"},
            "voiceover": "Assuming the engine power is constant...",
            "camera": "Subtle drift; text slides upward.",
            "transition": "text_slide_up",
            "sfx": {"ambience": "soft_river"},
        },
        {
            "id": "scene_07",
            "start": 7.0,
            "end": 8.0,
            "duration": 1.0,
            "visual": "Clean final frame with river background.",
            "onscreen_text": {"text": "Find the velocity of the river flow.", "style": "bold"},
            "voiceover": "...find the velocity of the river flow.",
            "camera": "Hold; subtle water motion.",
            "transition": "end_hold",
            "sfx": {"ambience": "soft_river"},
        },
    ]
    return {
        "title": "Motorboat and Raft — Question Setup",
        "notes": {
            "camera_flow": "continuous",
            "tone": "neutral_educational",
            "ambience": "soft_river",
            "duration_total": 8.0,
        },
        "scenes": scenes,
    }


def write_veo_storyboard(path: Path) -> None:
    data = build_motorboat_question_scenes()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def build_motorboat_question_scenes_long() -> dict:
    scenes = [
        {"id": "q1", "start": 0.0, "end": 3.0, "duration": 3.0, "visual": "Aerial wide of river; gentle water ripples; birds distant.", "onscreen_text": {"text": "Physics Problem"}, "voiceover": "A motorboat is going downstream along a calm river.", "camera": "Slow push forward, slight left to right pan.", "transition": "push_forward", "sfx": {"ambience": "soft_river"}, "environment": {"weather": "clear", "time": "day"}},
        {"id": "q2", "start": 3.0, "end": 6.0, "duration": 3.0, "visual": "Boat approaches and overtakes a wooden raft near a riverbank marker A.", "onscreen_text": {"text": "Boat overtakes raft at point A"}, "voiceover": "The boat overtakes a raft at point A.", "camera": "Follow boat; slow tilt to reveal label A.", "transition": "continuous_flow", "sfx": {"ambience": "soft_river"}, "environment": {"markers": ["A"]}},
        {"id": "q3", "start": 6.0, "end": 9.0, "duration": 3.0, "visual": "Clock overlay fades in; minutes tick by.", "onscreen_text": {"text": "Time passes: 60 min"}, "voiceover": "After sixty minutes of downstream travel, the boat turns around.", "camera": "Orbital ease then rotate the boat hull.", "transition": "rotate_then_reverse", "sfx": {"ambience": "soft_river"}},
        {"id": "q4", "start": 9.0, "end": 12.0, "duration": 3.0, "visual": "Boat now heads upstream; the raft continues downstream.", "onscreen_text": {"text": "Boat heads upstream"}, "voiceover": "The boat begins moving upstream, while the raft continues drifting.", "camera": "Smooth track following both, then refocus on boat.", "transition": "ease_in_zoom", "sfx": {"ambience": "soft_river"}},
        {"id": "q5", "start": 12.0, "end": 15.0, "duration": 3.0, "visual": "Meeting point approaches; subtle zoom.", "onscreen_text": {"text": "Boat meets raft again"}, "voiceover": "At some point, the boat meets the raft again.", "camera": "Gentle zoom; light parallax.", "transition": "ease_in_zoom", "sfx": {"ambience": "soft_river"}},
        {"id": "q6", "start": 15.0, "end": 18.0, "duration": 3.0, "visual": "Map overlay showing the distance from A along the river path.", "onscreen_text": {"text": "Distance from A: 6.0 km", "style": "highlight"}, "voiceover": "This meeting occurs six kilometers from point A.", "camera": "Hold; overlay fades out at end.", "transition": "overlay_fade", "sfx": {"ambience": "soft_river"}},
        {"id": "q7", "start": 18.0, "end": 21.0, "duration": 3.0, "visual": "Boat and raft freeze mid-frame; soft depth-of-field blur.", "onscreen_text": {"text": "Engine power = constant"}, "voiceover": "Assume the engine power is constant throughout.", "camera": "Subtle drift; text slides upward.", "transition": "text_slide_up", "sfx": {"ambience": "soft_river"}},
        {"id": "q8", "start": 21.0, "end": 24.0, "duration": 3.0, "visual": "Clean river frame; faint directional flow arrows appear.", "onscreen_text": {"text": "Find the river flow velocity"}, "voiceover": "Determine the velocity of the river flow.", "camera": "Hold; flow arrows animate gently.", "transition": "end_hold", "sfx": {"ambience": "soft_river"}},
        {"id": "q9", "start": 24.0, "end": 26.0, "duration": 2.0, "visual": "Text panel fades in for requirements.", "onscreen_text": {"text": "Given: overtakes at A; turn at 60 min; meet at 6 km"}, "voiceover": "Given the overtake at A, the one-hour turn, and a six-kilometer meeting point.", "camera": "Hold.", "transition": "text_fade"},
        {"id": "q10", "start": 26.0, "end": 28.0, "duration": 2.0, "visual": "Return to river view; gentle water motion.", "onscreen_text": {"text": "Question setup ends"}, "voiceover": "This completes the question setup.", "camera": "Hold.", "transition": "fade_out"}
    ]
    return {"title": "Motorboat and Raft — Question Setup (Extended)", "notes": {"camera_flow": "continuous", "tone": "neutral_educational", "ambience": "soft_river", "duration_total": 28.0}, "scenes": scenes}


def build_motorboat_solution_scenes() -> dict:
    scenes = [
        {"id": "s1", "start": 0.0, "end": 3.0, "duration": 3.0, "visual": "Clean river frame with diagram overlay.", "onscreen_text": {"text": "Let v be boat speed in still water; u be river flow speed."}, "voiceover": "Let v denote the boat speed in still water, and u the river flow speed.", "camera": "Subtle zoom.", "transition": "overlay_fade"},
        {"id": "s2", "start": 3.0, "end": 6.0, "duration": 3.0, "visual": "Vectors drawn: downstream speed v+u; raft speed u.", "onscreen_text": {"text": "Downstream: v+u; Raft: u"}, "voiceover": "Downstream, the boat moves at v plus u, while the raft drifts at speed u.", "camera": "Hold."},
        {"id": "s3", "start": 6.0, "end": 9.0, "duration": 3.0, "visual": "Time panel: first hour; separation at turn.", "onscreen_text": {"text": "Separation at turn = v × 60 min"}, "voiceover": "After sixty minutes, the boat turns. The separation between the boat and raft at that instant equals v times sixty minutes.", "camera": "Hold."},
        {"id": "s4", "start": 9.0, "end": 12.0, "duration": 3.0, "visual": "Relative motion arrows on return leg.", "onscreen_text": {"text": "Return relative speed: v"}, "voiceover": "On the return leg, their closing speed is v, since the boat moves upstream at v minus u and the raft at u.", "camera": "Hold."},
        {"id": "s5", "start": 12.0, "end": 15.0, "duration": 3.0, "visual": "Meeting time panel.", "onscreen_text": {"text": "Meeting time = separation / v = 60 min"}, "voiceover": "Thus, the time to meet equals separation over v, which is again sixty minutes.", "camera": "Hold."},
        {"id": "s6", "start": 15.0, "end": 18.0, "duration": 3.0, "visual": "Distance from A overlay.", "onscreen_text": {"text": "Distance from A = u × (60 + 60) min"}, "voiceover": "The meeting point distance from A equals the raft's drift over two hours, that is u times one hundred and twenty minutes.", "camera": "Hold."},
        {"id": "s7", "start": 18.0, "end": 21.0, "duration": 3.0, "visual": "Final value highlight.", "onscreen_text": {"text": "Given distance: 6.0 km = 2u hours ⇒ u = 3 km/h"}, "voiceover": "Given that this distance is six kilometers, we find u equals three kilometers per hour.", "camera": "Highlight.", "transition": "highlight"},
        {"id": "s8", "start": 21.0, "end": 24.0, "duration": 3.0, "visual": "Boat speed discussion panel.", "onscreen_text": {"text": "v remains undetermined from given data"}, "voiceover": "The boat speed v in still water cannot be determined from the given data.", "camera": "Hold."},
        {"id": "s9", "start": 24.0, "end": 28.0, "duration": 4.0, "visual": "Summary overlay.", "onscreen_text": {"text": "Result: river flow u = 3 km/h; v not determined"}, "voiceover": "Therefore, the river flow velocity is three kilometers per hour; the still water speed v is not fixed by this problem.", "camera": "Hold.", "transition": "fade_out"}
    ]
    return {"title": "Motorboat and Raft — Solution", "notes": {"camera_flow": "continuous", "tone": "neutral_educational", "ambience": "soft_river", "duration_total": 28.0}, "scenes": scenes}


def write_veo_question_long(path: Path) -> None:
    data = build_motorboat_question_scenes_long()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def write_veo_solution(path: Path) -> None:
    data = build_motorboat_solution_scenes()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
