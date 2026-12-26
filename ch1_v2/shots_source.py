"""Single source of truth for the v2 shot list. Run to rewrite shots.csv.

Script: Yi's final Word file, CCANB_Chapter_1_Drama.docx (2026-12-20). Every en / zh line is Yi's wording, unchanged.

Columns: shot, scene, kind, speaker, cut_s, gen_s, cast, en, zh, frame, prompt
kind: BR = picture only, VO = picture + Grandpa narration (narration is a separate audio track),
      DLG = on-camera line with lip-sync, GFX = character forms drawn in the edit (over a generated plate if there is a prompt),
      TITLE = made in the edit.
Tokens in prompts: {GRANDPA} {ALICE} (character refs + description), {VOICE_GRANDPA} {VOICE_ALICE}, {WORLD}, {STYLE}, and the places {TIANSHAN} {KIZIL} {YELLOW_RIVER} {KUIMEN} (approved still + description).
S21 / S21B share one line of Yi's, split at the sentence end.
"""
import csv, os

SHOTS = [
    # --- Scene 1 · The First Drop (0:00-0:30)
    ("S01", 1, "BR", "", 4, 5, "", "", "", "黑场·一滴水从黑暗中落下，砸在干裂的大地上，泛起光的涟漪",
     "Extreme close-up in total darkness. A single crystal-clear drop of water falls slowly through the black void, catching a faint glint of light, and lands on dry, cracked, barren earth; a ring of soft silver light ripples outward from the impact. Slow motion. Sound: one clear, echoing water drop, then silence. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S02", 1, "VO", "GP", 7, 8, "",
     "Before all else, water awakened. A single drop fell from the heavens upon the barren earth.",
     "万物之中，水最先醒来。一滴水从九天之上落下，坠向干涸的荒原。",
     "俯视缓升·光的涟漪扩散，化作远山的轮廓",
     "Top-down view, slowly rising. Circular ripples of soft silver light spread across a dark, barren plain; as they spread, the rings rise and turn into the glowing outlines of distant mountain ranges under a deep blue night sky. Mysterious, ancient, poetic. Slow, continuous camera rise. Sound: low atmospheric hum, faint wind. Photorealistic with a painterly feel, 16:9. No people, no music, no text."),
    ("S03", 1, "VO", "GP", 6, 7, "ALICE",
     "Its echo became the first heartbeat of the mountains and rivers.",
     "那一声回响，便是山河的第一次心跳。",
     "全景·石柱林立的远古大地，白衣小女孩提红灯笼从右侧入画",
     "Wide shot of {WORLD}. From the right, {ALICE} walks slowly into frame alone, carrying her glowing red lantern by its short wooden handle; the lantern is the only strong light and picks her out of the darkness like a warm spotlight. She takes a few slow steps, looking around in wonder. Moonlight-blue rim light. Static camera. Sound: soft wind and her quiet footsteps. Nobody speaks. {STYLE}"),
    ("S04", 1, "BR", "", 3, 4, "ALICE", "", "",
     "中近景·女孩停步，侧耳倾听，远处鼓声响起",
     "Medium close-up among the stone pillars of {WORLD}. {ALICE} stops, tilts her head and lifts one hand beside her ear, listening carefully; the warm lantern glow on her face is the only strong light, near-black behind her. Deep, slow, distant drumbeats sound and she blinks in surprise. Static camera. Nobody speaks. {STYLE}"),
    ("S05", 1, "DLG", "GD", 4, 6, "ALICE",
     "Grandpa, are the mountains and rivers speaking?",
     "爷爷，是山河在说话吗？",
     "近景·女孩抬头望向画外，惊奇",
     "Close-up in {WORLD}. {ALICE} looks up and slightly to the left of camera, as if toward a voice in the sky, never into the lens, eyes wide with wonder, and says: \"Grandpa, are the mountains and rivers speaking?\" Speak in {VOICE_ALICE}, with precise lip-sync, wondering tone, natural pace. Only she speaks. Deep, slow drumbeats far away under her line. The warm lantern light on her face is the only strong light; behind her, out of focus, dark weathered stone pillars and near-black night. Static camera. {STYLE}"),
    ("S06", 1, "VO", "GP", 6, 7, "",
     "No, my child. It's the earth's drum, awakening an ancient power.",
     "不，孩子。那是大地敲响的鼓声，正在唤醒沉睡已久的古老力量。",
     "远景·远山随鼓声脉动发光，尘雾一圈圈震开",
     "Wide shot at night. Far across a misty plain, dark mountain silhouettes pulse with a faint amber glow in time with deep, slow drumbeats, like a heartbeat inside the earth; with each beat, fine dust and mist ripple outward across the ground and small stones tremble. Slow push-in. Sound: deep, distant Chinese drum beats about two seconds apart, coming slowly closer. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    # --- Scene 2 · The Awakening Rivers (0:30-0:55)
    ("S07", 2, "VO", "GP", 5, 6, "",
     "The drums awakened the mountains.",
     "鼓声唤醒了山川。",
     "航拍·雪山晨光，冰凌融化滴落，细流淌过岩石",
     "Aerial shot at first light. Majestic snow-covered peaks in western China glow pale gold; then a close view of ice cracking and melting, bright drops falling from icicles, thin trickles of meltwater running over dark rock. Slow, majestic camera move. Sound: dripping water, cracking ice, a soft drum pulse. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S08", 2, "VO", "GP", 7, 8, "",
     "Melting snow became mighty rivers, flowing through the heart of Chinese civilization.",
     "冰雪消融，涓涓细流汇聚成奔腾的大河，千百年来流淌在华夏文明的血脉之中。",
     "航拍·溪流汇成大河，黄河穿过黄土高原",
     "High aerial shot gliding forward. Small bright meltwater streams run together into one wide, powerful river: the Yellow River, brown with silt, sweeping in a huge horseshoe bend around a terraced headland, exactly the place in {YELLOW_RIVER}, with the dry, layered yellow-brown Loess Plateau to the horizon under hazy late-afternoon sun. The whole bend is visible. Slow, continuous forward glide. Sound: rushing water. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S09", 2, "BR", "", 3, 4, "", "", "",
     "航拍·长江峡谷晨雾",
     "Aerial shot at dawn. The Yangtze River at {KUIMEN}: a pale-topped peak on the left and a broad, sheer limestone cliff on the right face each other like a gate across the wide grey-green river, with drifting mist; a small wooden boat far below. Slow, majestic camera move, calm and painterly. Sound: river and distant birds. Photorealistic, cinematic, 16:9. No people in close-up, no music, no text."),
    ("S10", 2, "VO", "GP", 7, 8, "ALICE",
     "Gentle as a spring breeze, yet powerful enough to nourish all life.",
     "它温柔时，如春风拂面；奔腾时，滋养万物。",
     "中景·女孩放下灯笼，蹲在白绸河边轻轻拨动",
     "Medium shot in {WORLD}. The long ribbon of white silk now flows between the rocks like moving water, rippling gently. {ALICE} kneels at its edge, sets her glowing red lantern down beside her and gently brushes her hand across the flowing white surface; soft ripples of light spread from her fingers and she smiles with wonder. Cool blue-white light moving across the silk, warm lantern light on her face. Slow push-in. Nobody speaks. Sound: flowing water. {STYLE}"),
    ("S11", 2, "BR", "", 3, 4, "ALICE", "", "",
     "中全景·女孩提起灯笼，走向最大的石柱",
     "Medium wide shot in {WORLD}. {ALICE} picks up her glowing red lantern, stands and walks toward the largest stone pillar, the lantern swinging gently; seen from a slight side angle. The camera tracks with her. Nobody speaks. {STYLE}"),
    # --- Scene 3 · The Story of Chinese Characters (0:55-1:20)
    ("S12", 3, "GFX", "", 3, 5, "", "", "",
     "航拍·夜色中的黄河乾坤湾，河水化作金色光带升起，幻化为“山、水、日、月”的古文字形（字形在剪辑中叠加）",
     "High aerial view at night over the Yellow River at {YELLOW_RIVER}. The land is dark blue and quiet; only the river shines, one broad, smooth band of liquid gold sweeping around the great horseshoe bend, clearly water, rippling and flowing. Then the golden light slowly lifts off the water and drifts upward as a few soft, wide, flowing brush-like streaks, while the land below fades into near-black blue and the centre of the frame becomes calm and dark. No trees, no branches, no roots, no lightning. Slow, continuous camera rise. Sound: soft shimmering air, distant water. Photorealistic with a painterly feel, 16:9. No people, no music, no text, no writing, no symbols."),
    ("S13", 3, "DLG", "GD", 4, 7, "GRANDPA+ALICE",
     "Grandpa, these characters look like pictures!",
     "爷爷，这些字好像一幅幅画！",
     "双人中景·爷爷走到女孩身边，女孩指着画外的金光",
     "Medium two-shot beside a huge weathered stone pillar in {WORLD}. {ALICE} stands on the right holding her glowing red lantern, gazing up in delight at soft golden light coming from above, off-screen. {GRANDPA} walks in quietly from the left and stops beside her, smiling. She points up toward the golden light, turns her face up to him and says: \"Grandpa, these characters look like pictures!\" Speak in {VOICE_ALICE}, with precise lip-sync, delighted tone, natural pace. Only she speaks. They look at the light and at each other, never into the lens. Soft gold light on both faces, moonlight-blue rim light. The source of the golden light stays off-screen. Static camera. {STYLE}"),
    ("S14", 3, "DLG", "GP", 7, 12, "GRANDPA",
     "These are Chinese characters. Our ancestors captured nature in their writing. Every stroke tells a story.",
     "这是汉字。我们的祖先把山川日月、天地万物写进文字里。一笔一画，记录着千年的故事。",
     "中近景·爷爷望向金光，再低头看女孩，娓娓道来",
     "Medium close-up. {GRANDPA} stands beside the stone pillar in {WORLD}, looking up at soft golden light above, off-screen; then he looks down slightly to the right of camera at the girl (just out of frame right), never into the lens, and says: \"These are Chinese characters. Our ancestors captured nature in their writing. Every stroke tells a story.\" Speak in {VOICE_GRANDPA}, with precise lip-sync, wise, warm tone, slow pace with small pauses. Only he speaks. Soft gold light on his face, soft mist behind. Very slow push-in. {STYLE}"),
    ("S15", 3, "DLG", "GD", 4, 6, "ALICE",
     "If I learn Chinese characters, can I read those stories?",
     "那我学会汉字，就能读懂这些故事吗？",
     "近景·女孩抬头看爷爷，充满期待",
     "Close-up in {WORLD}. {ALICE} looks up and slightly to the left of camera at her grandfather (off-screen), never into the lens, and says: \"If I learn Chinese characters, can I read those stories?\" Speak in {VOICE_ALICE}, with precise lip-sync, curious, hopeful tone, natural pace. Only she speaks. Soft gold light and warm lantern light on her face, blue mist behind. Static camera. {STYLE}"),
    ("S16", 3, "DLG", "GP", 3, 10, "GRANDPA",
     "Of course!",
     "当然！",
     "近景·爷爷欣慰地笑（整句在此镜头录制，后半句声音延续到 S17）",
     "Close-up. {GRANDPA} stands beside the stone pillar in {WORLD}, looking down slightly to the right of camera at the girl (off-screen), never into the lens; he breaks into a warm, proud smile and says: \"Of course! Through Chinese characters, we discover our history and our roots.\" Speak in {VOICE_GRANDPA}, with precise lip-sync, warm, heartfelt tone, slow pace. Only he speaks. Soft gold light on his face, soft mist behind. Static camera. {STYLE}"),
    ("S17", 3, "GFX", "GP", 4, 0, "",
     "Through Chinese characters, we discover our history and our roots.",
     "读懂汉字，就能走近我们的历史，找到我们的根。",
     "“山、水、日、月”由古文字形演变为现代汉字（剪辑中制作，底图用 S12 结尾画面，声音取自 S16）", ""),
    # --- Scene 4 · Tracing Our Roots (1:20-1:48)
    ("S18", 4, "BR", "", 3, 5, "ALICE", "", "",
     "背影中全景·女孩举起灯笼，雾气散开，天山显现",
     "Medium wide shot from behind {ALICE} in {WORLD}. She raises her glowing red lantern high; ahead of her the mist between the stone pillars slowly parts and reveals {TIANSHAN} far away, glowing sandstone gold under a deep blue sky. Her face is not visible. Slow push-in. Nobody speaks. Sound: soft wind. {STYLE}"),
    ("S19", 4, "DLG", "GP", 8, 13, "GRANDPA",
     "Alice, follow the rivers, listen to the ancient drums and melodies. They tell the story of where we come from.",
     "Alice，循着江河奔流的方向，聆听古老的鼓声与悠远的旋律。它们诉说着我们的来处，承载着祖先的记忆。",
     "中近景·爷爷看着女孩，娓娓道来",
     "Medium close-up. {GRANDPA} rests one hand on the girl's shoulder (she is just out of frame right), standing beside a stone pillar in {WORLD}. He looks down slightly to the right of camera at her, never into the lens, and says: \"Alice, follow the rivers, listen to the ancient drums and melodies. They tell the story of where we come from.\" Speak in {VOICE_GRANDPA}, with precise lip-sync, wise, gentle tone, slow pace with small pauses. Only he speaks. Warm lantern glow on his face. Far behind him, softly out of focus, {TIANSHAN} in sandstone gold and deep blue. Very slow push-in. {STYLE}"),
    ("S20", 4, "DLG", "GD", 4, 6, "ALICE",
     "Grandpa, what's that place? Can we go there?",
     "爷爷，那是什么地方？我们可以去看看吗？",
     "中近景·女孩望向远方，回头问爷爷",
     "Medium close-up of {ALICE}, seen from slightly below. The whole background behind her is {TIANSHAN}, large and clearly visible, sandstone gold light on the slopes, bright snow on the peaks, under a deep blue evening sky; one rough natural stone pillar stands at the left edge. She holds her glowing red lantern and gazes into the distance, off-screen right, then turns to look up slightly to the left of camera at her grandfather (off-screen), never into the lens, and says: \"Grandpa, what's that place? Can we go there?\" Speak in {VOICE_ALICE}, with precise lip-sync, curious, eager tone, natural pace. Only she speaks. Warm lantern light on her face. Static camera. {STYLE}"),
    ("S21", 4, "VO", "GP", 4, 6, "",
     "The Kizil Caves, beneath the Tianshan Mountains.",
     "那是天山南麓的克孜尔石窟。",
     "缓推·天山南麓崖壁上的克孜尔石窟，高低错落的洞口透出暖光",
     "Slow aerial push-in at dusk, sandstone gold and deep blue. {KIZIL}. A soft warm light glows inside the cave mouths. The Muzat River and a line of poplars lie at the foot of the cliff; the snow peaks of the southern Tianshan stand far behind. Ancient, quiet, majestic. Sound: a distant temple bell rings once, soft wind. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S21B", 4, "GFX", "GP", 5, 0, "",
     "Listen! Ancient Silk Road melodies are calling to us across a thousand years.",
     "听！千年丝路的古老乐音，正穿越悠悠岁月，向我们传来。",
     "克孜尔第38窟真实壁画（天宫伎乐）·缓推（剪辑中用实景照片制作，见 locations/）", ""),
    ("S22", 4, "BR", "", 4, 5, "GRANDPA+ALICE", "", "",
     "背影全景·爷爷牵起女孩的手，走向远处的金光",
     "Wide shot from behind in {WORLD}. {GRANDPA} takes {ALICE}'s hand and the two walk slowly away from the camera between the stone pillars toward {KIZIL}, far off in the mist, its cave mouths glowing warm gold beneath the Tianshan peaks; her red lantern swings gently. Their faces are not visible. Static camera. Nobody speaks. Sound: a distant bell, soft wind. {STYLE}"),
    # --- Transition (1:48-2:00)
    ("S23", 5, "BR", "", 7, 8, "", "", "",
     "航拍·白绸化作江流涌过夔门，红、金、深蓝光色随鼓声渐强，穿门入暗",
     "Grand night flight, fast and powerful. The camera flies low over the Yangtze straight toward {KUIMEN}, the two huge cliffs standing like an open gate. The river has become a giant ribbon of white silk, surging and billowing through the gate. Brilliant theatre light fills the whole landscape: the left cliff glows strong red, the right cliff glows rich gold, the sky and mist are vivid deep blue, and the colours pulse brighter with every drumbeat. Bright, saturated, high contrast, triumphant. The camera rushes through the gate, and in the last second everything beyond it falls into darkness. No fire, no lava, no volcano, no buildings, no boats. Sound: deep Chinese drums, louder and faster to a climax. Photorealistic, cinematic, 16:9. No people, no music, no text."),
    ("S24", 5, "TITLE", "", 5, 0, "",
     "Chapter One: Roots of Our Heritage", "第一章：溯源",
     "片名卡（剪辑中制作）·标题渐隐，随后接《山河击鼓》", ""),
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
