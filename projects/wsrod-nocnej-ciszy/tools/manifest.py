"""manifest.py: write anim/manifest.json (keyed by the page's state names) from process-results.json and the sheets.
   python3 tools/manifest.py            rewrite it whole (the first pass, before the page was wired)
   python3 tools/manifest.py CLIP ...   update only those clips (and their STATES) in the manifest the page uses now,
                                         keeping its hand-kept states, notes and `missing`"""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = "/home/user/MusicGames/fingerpick-warmup/art/wsrod-nocnej-ciszy"
R = json.load(open(os.path.join(HERE, "process-results.json")))
cast = json.load(open(os.path.join(A, "art.json")))["cast"]
STATES = {   # state key (WNC_STAGE: "<who>.<state>") -> clip; the page draws dog "sit" as state "home"
    "fox.sit": "fox-sit", "fox.sing": "fox-sing", "fox.tiptoe": "fox-tiptoe", "fox.stand": "fox-stand",
    "dog.home": "dog-sit", "dog.sit": "dog-sit", "dog.sleep": "dog-sleep", "dog.bark": "dog-bark",
    "hen.door": "hen-idle", "duck.door": "duck-idle", "duck.listen": "duck-idle", "rabbit.byfox": "rabbit-idle",
    "dog.wake": "dog-wake", "fox.stand-sing": "fox-stand-sing",
}
# round 3 (2026-11-28, docs/wsrod-nocnej-ciszy/STAGING-R3.md): the fox leaves his ukulele on the stump, so every
# standing state is the bare-pawed fox; the put-down, the fright, the dog's lunge, the bullfinch, the ukulele prop
STATES.update({
    "fox.putdown": "fox-putdown", "fox.bare": "fox-putdown",
    "fox.hop": "fox-hop-bare", "fox.tiptoe": "fox-tiptoe-bare", "fox.stand": "fox-stand-bare", "fox.charmed": "fox-stand-bare",
    "fox.fright": "fox-fright", "fox.stand-sing": "fox-stand-sing-bare",
    "dog.lunge": "dog-lunge", "dog.turn": "dog-sit",
    "gil.perch": "gil-idle", "gil.sing": "gil-idle", "gil.fly": "gil-fly",
    "prop.uke": "uke-on-stump",
})
POSE = {"fox-sit": "static pose (fox.webp)", "fox-sing": "static pose (fox-sing.webp)", "fox-tiptoe": "new pose: upright, tiptoe walk on the spot",
        "fox-stand": "new pose: upright, feet together", "dog-sit": "static pose (dog.webp)", "dog-bark": "static pose (dog.webp), both ears up",
        "dog-sleep": "new pose: lying, chin on paws",
        "dog-wake": "one-shot, 14 cells: cell 0 = dog-sleep's frame 0, 1–10 generated (two squashed in-betweens), 11–13 dog-sit's frame 0 (0.94 and 1.01 tall, then 1:1)",
        "fox-stand-sing": "fox-stand's pose (frame 0 registered on fox-stand's frame 0)", "fox-stand-bare": "fox-stand's pose without the ukulele: paws together at his chest (registered on fox-stand's frame 0)",
        "fox-tiptoe-bare": "sneaking tiptoe without the ukulele, paws raised (registered on fox-stand-bare's frame 0, every cell on its ground line)",
        "fox-stand-sing-bare": "fox-stand-bare's pose (frame 0 registered on fox-stand-bare's frame 0)",
        "fox-fright": "one-shot, 12 cells (12-frame GIF, review 2026-11-29: no cross-fade cells): the first and the last are fox-stand-bare's frame 0",
        "fox-putdown": "one-shot, 12 cells: the 12-frame GIF c4, drawn from fox-sit's frame 0 (cell 0 is its redraw, registered on it, iou .85; no cross-fade cells); the last cell is the seated fox without his ukulele, which leans on the stump",
        "dog-lunge": "one-shot, 12 cells (12-frame GIF): cell 0 = dog-sit's frame 0, the last = dog-bark's frame 0 moved by the lunge (travelU, toward the face's side); each cell placed so his middle travels on one eased curve (re-review 2026-11-29); on the ground line except the two in the air",
        "gil-idle": "static pose (gil.webp, made from this GIF's frame 0)", "gil-fly": "flying on the spot, the body registered on gil-idle's frame 0",
        "fox-hop-bare": "one-shot, 18 cells (tools/combine.py): the slow stand-up fox-standup-bare (12: the seated fox without his ukulele, leans, presses on the stump, rises to a crouch on it) + fox-hop-bare c2's cells 7–12 (takes off, two cells in the air coming down off the stump, lands on tiptoe = fox-tiptoe-bare's cell 7); cells 7–16 nudged sideways (combine.py --shift) so his paws stay put on the stump and on the snow",
        "uke-on-stump": "the ukulele alone, cut from fox-putdown's last cell: the same cell and anchors, so it lands on the same pixels",
        "hen-idle": "static pose", "duck-idle": "static pose", "rabbit-idle": "static pose"}
MOVE = {"fox-sit": "strums twice, small head nod, scarf end and tail tip sway", "fox-sing": "sings (mouth open/half-open), head sway, strums",
        "fox-tiptoe": "high-knee tiptoe cycle on the spot (2 steps per loop); the page moves him along the path",
        "fox-stand": "breathes, one blink (frame 5), one gentle strum", "dog-sit": "tail wags twice, one blink (frame 5)",
        "dog-bark": "two barks (open mouth frames 1-2 and 5-6), small front-paw bounce", "dog-sleep": "slow breathing, tail-tip twitch",
        "dog-wake": "wakes: eyes open (1), head up (2–4), pushes up on his front legs (5–8), sits up (9–11), a small settle into dog-sit (12–13)",
        "fox-stand-sing": "sings standing: eyes close, mouth opens wide (1–5), closes to the smile (6–7), head sways up, scarf end flies",
        "fox-stand-bare": "breathes, one blink, scarf end and tail tip sway", "fox-tiptoe-bare": "two tiptoe steps per loop on a treadmill (the planted foot slides back; the page moves him by exactly that: stepsU)",
        "fox-stand-sing-bare": "sings standing: eyes close, mouth wide, paws open out and come back to his chest",
        "fox-fright": "startles: eyes wide, jumps up and back with his fur on end and his tail puffed, lands, settles",
        "fox-putdown": "lifts the ukulele off his lap, lowers it by the neck and stands it on the ground leaning on the stump, lets go, rests his paws on his knees",
        "dog-lunge": "crouches, springs forward, front paws out, lands and sits up with a woof", "gil-idle": "fluffs, tilts his head, chirps, blinks",
        "gil-fly": "flaps on the spot (the page moves him)", "fox-hop-bare": "stands up off the stump, crouches, hops and lands on tiptoe", "uke-on-stump": "still",
        "hen-idle": "blink, head bob", "duck-idle": "blink, head bob", "rabbit-idle": "blink, small ear twitch"}
ONLY = sys.argv[1:]
REST = {"dog-wake": -1, "fox-putdown": -1, "dog-lunge": -1, "fox-hop-bare": -1}   # reduced motion holds the end of the wake (its last cell, dog-sit f0): the dog awake and sitting
LOOP = {"dog-wake": False, "fox-hop-bare": False, "fox-putdown": False, "fox-fright": False, "dog-lunge": False, "uke-on-stump": False}
clips = {}
for c, r in R.items():
    if ONLY and c not in ONLY: continue
    sh = json.load(open(os.path.join(A, "anim", c + ".sheet.json")))
    st = cast[r["static"]]
    ppu_static = 1024 * 0.944 / st["heightU"]          # the page's CELL rule: the 1024 px cell is heightU / 0.944 units
    ppu = ppu_static * r["outScale"]
    main = "seat" if "seat" in r["anchors"] else "feet"
    clips[c] = {
        "img": "anim/" + c + ".webp", "frames": sh["frames"], "cols": sh["cols"], "frameWidth": sh["frameWidth"], "frameHeight": sh["frameHeight"],
        "fps": round(1000 / sh["durationsMs"][0], 3), "durationsMs": sh["durationsMs"], "loop": LOOP.get(c, True), "rest": REST.get(c, 0) % sh["frames"],
        "anchor": r["anchors"][main], "anchorKind": main, "anchors": r["anchors"],
        "pxPerU": round(ppu, 4), "cellWidthU": round(sh["frameWidth"] / ppu, 2), "cellHeightU": round(sh["frameHeight"] / ppu, 2),
        "static": st["file"], "scaleToStatic": r["outScale"],
        "registration": r["registration"], "pose": POSE[c], "motion": MOVE[c],
        "check": {k: r["check"][k] for k in ("sizeDrift", "feetSpreadPx", "seam", "edgeFringe")},
        "sheet": "anim/" + c + ".sheet.json", "inspect": "anim/" + c + ".inspect.json",
    }
    if r.get("steps"):   # the walk: how far he moves (layout units at the phone's scale, depth 1) from cell i to cell i+1
        clips[c]["stepsU"] = [round(s / ppu, 3) for s in r["steps"]]
    if r.get("travelStatic"):   # the lunge: where the last cell stands (layout units; + = toward the side the dog faces in the cell, which is −x)
        clips[c]["travelU"] = round(-r["travelStatic"][0] * r["outScale"] / ppu, 2)
if ONLY:
    path = os.path.join(A, "anim", "manifest.json"); man = json.load(open(path))
    man["clips"].update(clips)
    for k, v in STATES.items():
        if v in ONLY: man["states"][k] = v
    open(path, "w").write(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: (v["frames"], v["fps"], v["frameWidth"], v["frameHeight"], v["anchor"], v["pxPerU"], v["rest"], v["loop"]) for k, v in clips.items()}))
    sys.exit(0)
man = {
    "_doc": ("Wśród nocnej ciszy — animation strips (generate-game-gifs: gpt-image-2.6-flare GIF via APIYI, the approved art as reference; "
             "rim rebuilt to the static art's cream paper rim; registered to the static art). NOT wired into the page yet — owner review first "
             "(docs/wsrod-nocnej-ciszy/anim-review/). Each strip is one row of `frames` cells, frameWidth × frameHeight px. "
             "Drawing rule, same as the page's CELL: draw a cell cellWidthU × cellHeightU layout units (× Vw.VW/844) with `anchor` (px in the cell) "
             "on the figure's place; pxPerU = cell px per layout unit, chosen so the figure is exactly the size of its static picture "
             "(scaleToStatic = cell px per static px). For the fox, anchorKind 'seat' = the static's seat anchor (on the stump), 'feet' = FOX_FEET "
             "(standing/walking). `rest` = the frame to hold under prefers-reduced-motion (frame 0 = the static's pose for the static-pose clips). "
             "Load fail-open: keep the still until the strip's onload. Raw GIFs, prompts, job log, tools: gondar/sprite-refs projects/wsrod-nocnej-ciszy/."),
    "states": {k: v for k, v in STATES.items()},
    "clips": clips,
    "missing": {
        "dog.wake": "one-shot lying → sitting (level 13, bar 15): the generation call was refused (APIYI 401 Invalid token, twice, nothing billed); prompt ready in sprite-refs prompts/dog-wake.txt",
        "fox.sing while standing": "the page shows fox-sing (seated) at the coop when he sings standing (bars 15–16, pass 2); a standing-sing clip is the next thing to make",
        "dog.sing, hen.sing, duck.sing, rabbit.sing, fox.charmed/startle/tune, dog.tilt/ears/wag/droop/lie/yawn, hen.peek, duck.walk, rabbit.ears/heart": "not made in this pass; the page's still + code move stays (dog-sit's tail wag could stand in for dog.wag)",
    },
}
json.dump(man, open(os.path.join(A, "anim", "manifest.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: (v["frames"], v["fps"], v["frameWidth"], v["frameHeight"], v["anchor"], v["pxPerU"], v["cellHeightU"]) for k, v in clips.items()}, indent=0))
