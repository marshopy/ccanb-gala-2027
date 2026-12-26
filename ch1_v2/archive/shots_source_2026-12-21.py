"""Single source of truth for the v2 shot list (Yi's script, 2026-12-21). Run to rewrite shots.csv.

Columns: shot, scene, kind, speaker, cut_s, gen_s, cast, en, zh, frame, prompt
kind: BR = picture only, VO = picture + Grandpa narration (narration is a separate audio track),
      DLG = on-camera line with lip-sync, TITLE = made in the edit.
Tokens in prompts: {GRANDPA} {ALICE} (character refs + description), {VOICE_GRANDPA} {VOICE_ALICE}, {WORLD}, {STYLE}.
"""
import csv, os

SHOTS = [
    # --- Scene 1 · The First Drop (0:00-0:35)
    ("S01", 1, "BR", "", 5, 5, "", "", "", "黑场·一滴水从黑暗中落下，砸在干裂的大地上，泛起光的涟漪",
     "Extreme close-up in total darkness. A single crystal-clear drop of water falls slowly through the black void, catching a faint glint of light, and lands on dry, cracked, barren earth; a ring of soft silver light ripples outward from the impact. Slow motion. Sound: one clear, echoing water drop, then silence. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S02", 1, "VO", "GP", 8, 8, "",
     "Before all else, water awakened. A single drop fell from the heavens upon the barren earth.",
     "万物之中，水最先醒来。它从九天而落，砸向干涸的荒原。",
     "俯视缓升·光的涟漪扩散，化作远山的轮廓",
     "Top-down view, slowly rising. Circular ripples of soft silver light spread across a dark, barren plain; as they spread, the rings rise and turn into the glowing outlines of distant mountain ranges under a deep blue night sky. Mysterious, ancient, poetic. Slow, continuous camera rise. Sound: low atmospheric hum, faint wind. Photorealistic with a painterly feel, 16:9. No people, no music, no text."),
    ("S03", 1, "VO", "GP", 7, 8, "ALICE",
     "Its echo became the first heartbeat of the mountains and rivers.",
     "那一响，是山河的第一次心跳。",
     "全景·石柱林立的远古大地，白裙小女孩捧灯从右侧入画",
     "Wide shot of {WORLD}. From the right, {ALICE} walks slowly into frame alone, holding her glowing lantern in both hands; the lantern is the only warm light in the scene and falls softly on her face and dress. She takes a few slow steps, looking around in wonder. Moonlight-blue rim light. Static camera. Sound: soft wind and her quiet footsteps. Nobody speaks. {STYLE}"),
    ("S04", 1, "BR", "", 3, 4, "ALICE", "", "",
     "中近景·女孩停步，侧耳倾听，远处第一声鼓",
     "Medium close-up among the stone pillars of {WORLD}. {ALICE} stops, tilts her head and lifts one hand beside her ear, listening carefully; lantern glow on her face, mist behind her. One deep, distant drumbeat sounds and she blinks in surprise. Static camera. Nobody speaks. {STYLE}"),
    ("S05", 1, "DLG", "GD", 4, 6, "ALICE",
     "Grandpa, listen! Are the mountains and rivers speaking?",
     "爷爷，你听，那是山河在说话吗？",
     "近景·女孩抬头望向画外，惊奇",
     "Close-up. {ALICE} looks up and slightly to the left of camera, as if toward a voice in the sky, eyes wide with wonder, and says: \"Grandpa, listen! Are the mountains and rivers speaking?\" Speak in {VOICE_ALICE}, with precise lip-sync, excited, wondering tone, natural pace. Only she speaks. Deep, slow drumbeats far away under her line. Warm lantern light on her face, blue mist behind. Static camera. {STYLE}"),
    ("S06", 1, "VO", "GP", 8, 8, "",
     "No, my child. That is the earth beating its drum, awakening the ancient power that lies within.",
     "不，孩子，那是大地在击鼓，它在唤醒沉睡的力量。",
     "远景·远山随鼓声脉动发光，尘雾一圈圈震开",
     "Wide shot at night. Far across a misty plain, dark mountain silhouettes pulse with a faint amber glow in time with deep, slow drumbeats, like a heartbeat inside the earth; with each beat, fine dust and mist ripple outward across the ground and small stones tremble. Slow push-in. Sound: deep, distant Chinese drum beats about three seconds apart, coming slowly closer. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    # --- Scene 2 · The Awakening Rivers (0:35-1:05)
    ("S07", 2, "VO", "GP", 7, 8, "",
     "The drums awakened the mountains. Ice and snow began to melt,",
     "鼓声唤醒了山川，冰雪开始消融，",
     "航拍·雪山晨光，冰凌融化滴落，细流淌过岩石",
     "Aerial shot at first light. Majestic snow-covered peaks in western China glow pale gold; then close views of ice cracking and melting, bright drops falling from icicles, thin trickles of meltwater running over dark rock. Slow, majestic camera moves. Sound: dripping water, cracking ice, a soft drum pulse. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S08", 2, "VO", "GP", 7, 8, "",
     "gathering into mighty rivers that have flowed through the heart of Chinese civilization for thousands of years.",
     "汇聚成大河，在华夏儿女的血脉里流淌了千年。",
     "航拍·溪流汇成大河，黄河穿过黄土高原",
     "Aerial shot gliding forward. Small mountain streams merge into a wide, powerful river, which becomes the broad golden-brown Yellow River winding through layered loess hills under warm late-afternoon sun. Expansive and vibrant. Slow, continuous forward glide. Sound: rushing water. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S09", 2, "VO", "GP", 7, 8, "ALICE",
     "Gentle as a spring breeze, yet powerful enough to nourish all life,",
     "它温柔时，如春风拂面；澎湃时，哺育万物。",
     "中景·女孩放下灯，蹲在白纱河边用手拂水",
     "Medium shot in {WORLD}. A river of flowing white silk winds between the rocks like moving water, rippling gently. {ALICE} kneels at its edge, sets her glowing lantern down beside her and gently brushes her hand across the flowing white surface; soft ripples of light spread from her fingers and she smiles with wonder. Moving blue-white light across the silk, warm lantern light on her face. Slow push-in. Nobody speaks. Sound: flowing water. {STYLE}"),
    ("S10", 2, "VO", "GP", 6, 6, "",
     "these rivers have carried the spirit of our ancestors through the ages.",
     "千百年来，它承载着先辈的精神，奔流不息。",
     "航拍·长江峡谷晨雾，古镇与梯田",
     "Aerial shot at dawn. The Yangtze River winds through steep, misty limestone gorges, a small wooden boat far below; terraced fields and an old riverside town with grey-tiled roofs appear through the mist. Slow, majestic camera move, calm and painterly. Sound: river and distant birds. Photorealistic, cinematic, 16:9. No people in close-up, no music, no text."),
    ("S11", 2, "BR", "", 3, 4, "ALICE", "", "",
     "中全景·女孩提灯起身，走向最大的石柱",
     "Medium wide shot in {WORLD}. {ALICE} picks up her glowing lantern, stands and walks toward the largest stone pillar, the lantern swinging gently; seen from a slight side angle. The camera tracks with her. Nobody speaks. {STYLE}"),
    # --- Scene 3 · Tracing Our Roots (1:05-1:50)
    ("S12", 3, "DLG", "GP", 9, 10, "GRANDPA+ALICE",
     "My dear Alice, we have journeyed across mountains and rivers, through generations and across time.",
     "孩子，我们历经千帆，跨越山河，走过了一代又一代。",
     "双人中景·爷爷走来，抚摸女孩的头",
     "Medium two-shot beside a huge weathered stone pillar in {WORLD}. {ALICE} stands holding her glowing lantern. {GRANDPA} walks in quietly from the left, stops beside her, smiles and gently rests his hand on her head; she looks up at him. He looks down at her and says: \"My dear Alice, we have journeyed across mountains and rivers, through generations and across time.\" Speak in {VOICE_GRANDPA}, with precise lip-sync, warm, tender tone, slow pace. Only he speaks. Warm lantern light on both faces, moonlight-blue rim light. Static camera. {STYLE}"),
    ("S13", 3, "DLG", "GP", 12, 13, "GRANDPA",
     "When you understand the ancient drums, follow the flowing rivers, and hear the melodies of the Yellow River, you begin to discover where we come from.",
     "当你听懂了鼓声，看清了河流，听见了黄河的琴声，你便找到了我们从哪里来。",
     "中近景·爷爷看着女孩，娓娓道来",
     "Medium close-up. {GRANDPA} stands beside the stone pillar, one hand resting on the girl's shoulder (she is just out of frame right); he looks down slightly to the right of camera at her and says: \"When you understand the ancient drums, follow the flowing rivers, and hear the melodies of the Yellow River, you begin to discover where we come from.\" Speak in {VOICE_GRANDPA}, with precise lip-sync, wise, gentle tone, slow pace with small pauses. Only he speaks. Warm lantern glow on his face, soft mist behind. Very slow push-in. {STYLE}"),
    ("S14", 3, "DLG", "GD", 4, 6, "ALICE",
     "Grandpa, what is that place? Can we go there?",
     "爷爷，那是哪里？我们能去吗？",
     "中近景·女孩举灯照向石柱，回头问爷爷",
     "Medium close-up. {ALICE} raises her glowing lantern toward the tall stone pillars and looks up at them, then turns to look slightly to the left of camera at her grandfather (off-screen) and says: \"Grandpa, what is that place? Can we go there?\" Speak in {VOICE_ALICE}, with precise lip-sync, curious, eager tone, natural pace. Only she speaks. Static camera. {STYLE}"),
    ("S15", 3, "DLG", "GP", 7, 9, "GRANDPA",
     "Yes, my child. Let us journey to the Kizil Caves, hidden beneath the southern Tianshan Mountains.",
     "能，孩子。我们去那座深藏在天山南麓的克孜尔石窟。",
     "中景·爷爷指向远方，雾气泛起金光",
     "Medium shot. {GRANDPA} stands beside the stone pillar, slowly raises his arm and points into the distance (off-screen right), looking where he points, and says: \"Yes, my child. Let us journey to the Kizil Caves, hidden beneath the southern Tianshan Mountains.\" Speak in {VOICE_GRANDPA}, with precise lip-sync, warm, inviting tone, slow pace. Only he speaks. Behind him the mist begins to glow faintly golden. Static camera. {STYLE}"),
    ("S16", 3, "VO", "GP", 11, 12, "",
     "Listen... Can you hear it? Ancient melodies of the Silk Road, echoing across a thousand years, calling to us from the depths of history.",
     "听……你听见了吗？那跨越千年的西域梵音，是从岁月深处传来的远古呼唤。",
     "缓推·天山南麓崖壁上的克孜尔石窟，洞口透出暖光，入洞见壁画色彩",
     "Slow push-in at golden hour. Rugged red-brown cliffs beneath the snow-capped southern Tianshan Mountains in Xinjiang; rows of ancient Buddhist cave entrances carved into the cliff face glow with warm light from inside; a quiet river and poplar trees at the foot of the cliff. The camera drifts into one cave: faded mural-style patterns in lapis blue, malachite green and ochre, softly lit. Ancient, mysterious, culturally rich. Sound: a distant temple bell rings once, soft wind, gentle reverberation. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S17", 3, "BR", "", 4, 5, "GRANDPA+ALICE", "", "",
     "背影全景·爷爷牵起女孩的手，走向远处的金光",
     "Wide shot from behind in {WORLD}. {GRANDPA} takes {ALICE}'s hand and the two walk slowly away from the camera between the stone pillars toward a warm golden glow in the misty distance; her lantern swings gently. Their faces are not visible. Static camera. Nobody speaks. Sound: a distant bell, soft wind. {STYLE}"),
    # --- Transition (1:50-2:02)
    ("S18", 4, "BR", "", 7, 8, "", "", "",
     "航拍·石窟化作壮阔山河，光色转为红、金、深蓝，鼓声渐强",
     "Wide aerial shot at night. Cliffs and caves dissolve into a sweeping landscape of mountains and rivers; the light shifts from soft amber to powerful red, gold and deep blue, rivers shimmer and mountain ridges glow. Energy building. Sound: deep drumbeats growing louder and faster. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S19", 4, "TITLE", "", 5, 0, "",
     "Chapter One: Roots of Our Heritage", "第一章：溯源",
     "片名卡（剪辑中制作）·随后接《山河击鼓》", ""),
]

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "shots.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["shot", "scene", "kind", "speaker", "cut_s", "gen_s", "cast", "en", "zh", "frame", "prompt"])
        w.writerows(SHOTS)
    total = sum(s[4] for s in SHOTS)
    gen = sum(s[5] for s in SHOTS)
    print(f"{len(SHOTS)} shots, cut {total} s ({total // 60}:{total % 60:02d}), generate {gen} s")
