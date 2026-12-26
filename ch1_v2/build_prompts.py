"""Expand the shot prompts with the cast slots in cast.json.

usage: python3 build_prompts.py            -> prompts.json with @Grandpa / @Alice labels (website: swap for Dreamina's @Image tags)
       python3 build_prompts.py --nodes    -> prompts.json with {{node:<id>}} (CLI), needs ref_node filled in cast.json
       add --vo-in-clip                    -> VO shots also speak Grandpa's narration off-screen (when no separate narration audio is made)
"""
import csv, json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
cast = json.load(open(os.path.join(here, "cast.json"), encoding="utf-8"))
use_nodes = "--nodes" in sys.argv
vo_in_clip = "--vo-in-clip" in sys.argv


def ref(slot):
    c = cast[slot]
    if use_nodes:
        if not c["ref_node"]:
            sys.exit(f"cast.json: {slot}.ref_node is empty")
        tag = "{{node:%s}}" % c["ref_node"]
    else:
        tag = "@" + slot.title()
    return f"{tag} ({c['desc']})"


tokens = {
    "{GRANDPA}": ref("GRANDPA"),
    "{ALICE}": ref("ALICE"),
    "{VOICE_GRANDPA}": cast["GRANDPA"]["voice"],
    "{VOICE_ALICE}": cast["ALICE"]["voice"],
    "{WORLD}": cast["WORLD"],
    "{STYLE}": cast["STYLE"],
}
for k, node in cast["LOCATION_NODES"].items():
    tokens["{%s}" % k] = ("{{node:%s}} (%s)" % (node, cast[k])) if use_nodes else cast[k]
out = {}
for r in csv.DictReader(open(os.path.join(here, "shots.csv"), encoding="utf-8")):
    if not r["prompt"]:
        continue
    p = r["prompt"]
    for k, v in tokens.items():
        p = p.replace(k, v)
    if vo_in_clip and r["kind"] == "VO":
        line = f'Off-screen narration in {cast["GRANDPA"]["voice"]}, unhurried: "{r["en"]}" '
        p = p.replace("Nobody speaks. ", "")
        i = p.rfind("Photorealistic")
        p = p[:i] + line + p[i:]
    out[r["shot"]] = {"gen_s": int(r["gen_s"]), "cast": r["cast"], "prompt": p}
json.dump(out, open(os.path.join(here, "prompts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(out)} prompts -> prompts.json")
