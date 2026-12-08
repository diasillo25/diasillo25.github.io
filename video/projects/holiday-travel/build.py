#!/usr/bin/env python3
"""Holiday travel video. Run: python3 build.py [audio|cut|ass|final|all]"""
import subprocess, sys, os, json, re, difflib

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work"); os.makedirs(WORK, exist_ok=True)
VIDEO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(VIDEO, "exports"); os.makedirs(OUT, exist_ok=True)
TX = os.path.join(VIDEO, "transcripts", "holiday-travel")
DL = os.path.expanduser("~/Downloads")
FF = os.path.expanduser("~/.local/bin/ffmpeg")
FP = os.path.expanduser("~/.local/bin/ffprobe")
FPS = 30
TARGET = 114.0   # seconds of narration before the end card
END = 2.5
TAKES = {1: "Teleprompter-2026-07-12_15-09-48.mov", 2: "Teleprompter-2026-07-12_15-14-22.mov", 3: "Teleprompter-2026-07-12_15-20-42.mov"}

# id, take, start, end, picture ("A" = reporter, or list of B-roll numbers), caption text
LINES = [
 ("L1",2,8.40,14.52,"A","Finals are over, bags are packed, and thousands of UNL students are heading home for the holidays."),
 ("L2",2,20.44,26.42,[2890,2906,2896],"But before students can make it to the dinner table, there's one more thing they have to budget for: the trip home."),
 ("L3",2,27.32,35.50,[2876,2899],"Whether you're driving across Nebraska, heading to Omaha, or flying out of Lincoln, getting home can come at a pretty big price tag."),
 ("L4",2,38.66,41.86,"A","For students driving home, gas is one of the biggest expenses."),
 ("L5",2,46.56,68.42,[2875,2882,2881,2880,2883,2884],"According to AAA, Nebraska's average price for regular gasoline was about $3.31 per gallon on December 6. That's up from about $2.67 per gallon at the same time last year. That's almost a 64-cent increase per gallon. And for students driving several hours across the state, those extra dollars can add up."),
 ("L6",2,70.12,72.42,"A","But driving isn't always the cheapest option."),
 ("L7",2,77.00,88.56,[2900,2901,2902],"According to Forbes, average domestic airfare prices in 2026 have climbed above $350, compared with prices at or below $300 for the same dates in 2025."),
 ("L8",2,89.28,95.02,[2905,2897],"For students flying home, booking tickets around the holidays can make an already expensive trip even harder to afford."),
 ("L9",2,96.10,98.90,"A","And it's not just Nebraska students feeling this pressure."),
 ("L10",2,109.58,122.14,[2903,2907,2904],"A Forbes Advisor survey of 1,000 Americans planning to travel in 2026 found that 30% said rising airfare was affecting their travel decisions, while 29% pointed to increasing fuel costs."),
 ("L11",2,122.90,132.84,[2909,2898],"The U.S. Travel Association also projects travel-related prices will increase 7.2% in 2026, more than double its projected overall inflation rate."),
 ("L12",1,111.44,119.28,[2891,2893,2892],"For college students already paying for tuition, rent, groceries, and other everyday expenses, traveling home can mean cutting costs elsewhere."),
 ("L13",2,145.36,150.64,[2895,2894],"Some students may carpool, split gas money with friends, or book flights months in advance."),
 ("L14",2,151.32,154.06,[2877],"Others may have to rethink their holiday travel plans altogether."),
 ("L15",2,158.22,162.84,"A","For UNL students, the holidays are a chance to take a break and reconnect with family."),
 ("L16",1,135.22,141.76,"A","But as transportation costs keep rising, getting home for the holidays is becoming another expense students have to plan around."),
 ("L17",2,172.64,178.24,"A","Because sometimes the hardest part of going home isn't leaving Lincoln. It's paying to get there."),
]

def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: print(" ".join(c)); print(r.stderr[-2000:]); sys.exit(1)
    return r.stdout

WORDS = {n: [w for s in json.load(open(f"{TX}/TP{n}.json"))["segments"] for w in s["words"]] for n in TAKES}

def pieces():
    """Split each line at pauses, then lay the pieces on the output timeline."""
    raw = []
    for lid, tk, a, b, pic, text in LINES:
        ws = [w for w in WORDS[tk] if a - .05 <= w["start"] < b - .05]
        spans = [[a, None]]
        for p, n in zip(ws, ws[1:]):
            if n["start"] - p["end"] > 0.5:
                spans[-1][1] = p["end"]; spans.append([n["start"], None])
        spans[-1][1] = b
        spans = [[s - .07, e + .13] for s, e in spans]
        raw.append((lid, tk, spans, pic, text))
    body = sum(e - s for r in raw for s, e in r[2])
    speed = min(1.10, max(1.0, body / TARGET))
    t = 0.0; out = []
    for lid, tk, spans, pic, text in raw:
        line_start = t; ps = []
        for s, e in spans:
            n = round((e - s) / speed * FPS); ps.append(dict(s=s, e=e, n=n, t=t)); t += n / FPS
        out.append(dict(id=lid, take=tk, pieces=ps, pic=pic, text=text, start=line_start, end=t))
    return out, t, speed

def at(line, src):
    """Source time in a take -> output time."""
    for p in line["pieces"]:
        if src <= p["e"]: return p["t"] + max(0, src - p["s"]) / SPEED
    return line["end"]

# denoise.py removes the room noise first; then gentle tone shaping and a fixed gain (no auto-leveling, which lifts pauses)
VOICE = ("equalizer=f=130:t=q:w=1:g=2,equalizer=f=350:t=q:w=1.2:g=-2.5,equalizer=f=3800:t=q:w=1:g=1,deesser=i=0.3,"
         "acompressor=threshold=0.125:ratio=2:attack=8:release=160,agate=threshold=0.02:ratio=2:range=0.25:attack=5:release=220")

def audio():
    for n, f in TAKES.items():
        clean, eq = f"{WORK}/clean{n}.wav", f"{WORK}/eq{n}.wav"
        run(["python3","-E",f"{HERE}/denoise.py",f"{DL}/{f}",clean])
        run([FF,"-y","-loglevel","error","-i",clean,"-af",VOICE,"-c:a","pcm_f32le",eq])
        log = subprocess.run([FF,"-hide_banner","-i",eq,"-af","ebur128","-f","null","-"], capture_output=True, text=True).stderr
        gain = -16 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
        run([FF,"-y","-loglevel","error","-i",eq,"-af",f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false",f"{WORK}/voice{n}.wav"])
    run([FF,"-y","-loglevel","error","-ss","8","-t","9","-i",f"{DL}/{TAKES[3]}","-ss","8","-t","9","-i",f"{WORK}/voice2.wav",
         "-filter_complex","[0:a:0]aresample=48000,aformat=channel_layouts=mono[a];[1:a]aformat=channel_layouts=mono[b];anullsrc=r=48000:cl=mono,atrim=0:1[g];[a][g][b]concat=n=3:v=0:a=1[o]",
         "-map","[o]","-c:a","aac","-b:a","192k",f"{OUT}/audio-before-after.m4a"])

TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,")
FIT = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
ENC = ["-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p","-an"]

DEGREEN = "colorbalance=gs=-.04:gm=-.09:gh=-.07,"

def duration(f): return float(run([FP,"-v","error","-show_entries","format=duration","-of","csv=p=0",f]))

def cut():
    lines, total, speed = pieces()
    vids, auds, punch = [], [], 0
    for L in lines:
        for i, p in enumerate(L["pieces"]):
            a = f"{WORK}/a_{L['id']}_{i}.wav"
            run([FF,"-y","-loglevel","error","-ss",f"{p['s']:.3f}","-t",f"{p['e']-p['s']:.3f}","-i",f"{WORK}/voice{L['take']}.wav",
                 "-af",f"atempo={speed:.4f},afade=t=in:d=0.02,apad,atrim=0:{p['n']/FPS:.5f},afade=t=out:st={max(0,p['n']/FPS-.03):.3f}:d=0.03",a])
            auds.append(a)
        if L["pic"] == "A":
            for i, p in enumerate(L["pieces"]):
                v = f"{WORK}/v_{L['id']}_{i}.mp4"; z = [1.0, 1.09][punch % 2]; punch += 1
                vf = (f"setpts=(PTS-STARTPTS)/{speed:.4f},fps={FPS},{FIT},scale={int(1080*z)//2*2}:{int(1920*z)//2*2},"
                      f"crop=1080:1920:(iw-1080)/2:(ih-1920)*0.15,tpad=stop_mode=clone:stop_duration=1")
                run([FF,"-y","-loglevel","error","-ss",f"{p['s']:.3f}","-t",f"{p['e']-p['s']:.3f}","-i",f"{DL}/{TAKES[L['take']]}",
                     "-vf",vf,"-frames:v",str(p["n"]),*ENC,v]); vids.append(v)
        else:
            n = sum(p["n"] for p in L["pieces"]); k = len(L["pic"])
            for i, clip in enumerate(L["pic"]):
                frames = n // k + (1 if i < n % k else 0)
                src = f"{DL}/IMG_{clip}.MOV"; need = frames / FPS
                ss = max(0, min({2905: 3.5}.get(clip, 1.0), duration(src) - need - .2))
                v = f"{WORK}/v_{L['id']}_b{i}.mp4"
                run([FF,"-y","-loglevel","error","-ss",f"{ss:.2f}","-i",src,"-map","0:v:0",
                     "-vf",f"fps={FPS},{FIT},{TONEMAP}{DEGREEN if clip in (2890,2891,2892,2894) else ''}format=yuv420p,tpad=stop_mode=clone:stop_duration=5",
                     "-frames:v",str(frames),*ENC,v]); vids.append(v)
        print("cut", L["id"], flush=True)
    end_v, end_a = f"{WORK}/v_END.mp4", f"{WORK}/a_END.wav"
    run([FF,"-y","-loglevel","error","-f","lavfi","-i",f"color=c=0x111111:s=1080x1920:r={FPS}:d={END}",*ENC,end_v])
    run([FF,"-y","-loglevel","error","-f","lavfi","-i","anullsrc=r=48000:cl=mono","-t",str(END),end_a])
    for name, items in (("v", vids+[end_v]), ("a", auds+[end_a])):
        open(f"{WORK}/{name}.txt","w").write("".join(f"file '{os.path.basename(x)}'\n" for x in items))
    run([FF,"-y","-loglevel","error","-f","concat","-safe","0","-i",f"{WORK}/v.txt","-f","concat","-safe","0","-i",f"{WORK}/a.txt",
         "-c:v","copy","-c:a","aac","-b:a","192k","-ac","2",f"{WORK}/base.mp4"])
    print(f"speed {speed:.3f}x, total {total+END:.1f}s")

def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())

def captions(L):
    words = L["text"].split()
    src = [w for w in WORDS[L["take"]] if L["pieces"][0]["s"] <= w["start"] <= L["pieces"][-1]["e"]]
    times = [None]*len(words)
    sm = difflib.SequenceMatcher(a=[norm(w) for w in words], b=[norm(w["word"]) for w in src], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n): times[i+k] = src[j+k]["start"]
    known = [(-1, L["pieces"][0]["s"])] + [(i,t) for i,t in enumerate(times) if t is not None] + [(len(words), L["pieces"][-1]["e"])]
    for (i,a),(j,b) in zip(known, known[1:]):
        for k in range(i+1, j): times[k] = a + (b-a)*(k-i)/(j-i)
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        n = len(" ".join(words[x] for x in cur))
        if i == len(words)-1 or w[-1] in ".?!:" or (w.endswith(",") and n > 24) or n + len(words[i+1]) > 52:
            groups.append(cur); cur = []
    out = []
    for g, group in enumerate(groups):
        start = at(L, times[group[0]]); end = at(L, times[groups[g+1][0]]) if g+1 < len(groups) else L["end"]
        text = " ".join(words[x] for x in group)
        if len(text) > 30:
            mid = min(range(1,len(group)), key=lambda k: abs(len(" ".join(words[x] for x in group[:k])) - len(text)/2))
            text = " ".join(words[x] for x in group[:mid]) + "\\N" + " ".join(words[x] for x in group[mid:])
        out.append((start, end, text))
    return out

INK, GRAY, RED, PALE = "&H1A1A1A&", "&H666666&", "&H1E26B3&", "&HCFCFCF&"   # ASS colours are BGR

def ass():
    lines, total, _ = pieces()
    L = {x["id"]: x for x in lines}
    ev = []
    def add(layer, a, b, style, text, mv=0): ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,{mv},,{text}")
    def rect(a, b, x, y, w, h, colour="&HFFFFFF&", alpha="00", layer=1):
        add(layer, a, b, "Draw", f"{{\\an7\\pos({x},{y})\\1c{colour}\\1a&H{alpha}&\\fad(150,0)\\p1}}m 0 0 l {w} 0 {w} {h} 0 {h}{{\\p0}}")
    def text(a, b, x, y, s, size, colour=INK, font="Helvetica Neue", bold=0, layer=2):
        add(layer, a, b, "Card", f"{{\\an7\\pos({x},{y})\\fn{font}\\fs{size}\\b{bold}\\1c{colour}\\fad(150,0)}}{s}")
    SERIF = "Times New Roman"
    for x in lines:
        for a, b, t in captions(x): add(5, a, b, "Cap", t, 290 if x["id"] in ("L5","L7","L8","L10","L11","L13") else 0)

    # opening headline
    h = L["L1"]
    rect(0, h["end"], 70, 1090, 760, 230)
    text(0, h["end"], 105, 1105, "The price of\\Ngetting home", 100, font=SERIF, bold=1)
    # name
    n = L["L4"]
    rect(n["start"], n["end"], 70, 1180, 560, 150)
    text(n["start"], n["end"], 100, 1192, "Dawson Iasillo", 68, font=SERIF, bold=1)
    text(n["start"], n["end"], 102, 1272, "REPORTER", 34, GRAY)

    # Number graphics: lower part of the frame, no background box (soft dark edge keeps them readable)
    W, SOFT = "&HFFFFFF&", "&HDDDDDD&"
    def num(a, b, x, y, s, size, colour=W, font="Helvetica Neue", bold=0):
        text(a, b, x, y, "{\\bord5\\3c&H000000&\\3a&H30&\\blur4\\shad3\\4a&H60&}" + s, size, colour, font, bold)
    def head_(a, b, title, sub, source, y=930):
        num(a, b, 90, y, title, 66, font=SERIF, bold=1)
        if sub: num(a, b, 92, y + 74, sub, 44, W)
        if source: num(a, b, 92, 1410, source, 36, W)

    g = L["L5"]; e = g["end"]
    head_(g["start"], e, "Gas in Nebraska", "Average price per gallon, regular", "Source: AAA")
    a = at(g, 51.3); num(a, e, 90, 1045, "$3.31", 160, bold=1); num(a, e, 600, 1120, "Dec. 6, 2026", 46)
    a = at(g, 57.2); num(a, e, 90, 1195, "$2.67", 112, SOFT, bold=1); num(a, e, 600, 1235, "A year earlier", 46, SOFT)
    a = at(g, 61.6); num(a, e, 90, 1315, "+64¢ per gallon", 78, bold=1)

    f, f2 = L["L7"], L["L8"]; a0, e = f["start"], f2["end"]
    head_(a0, e, "Domestic airfare", "Average price, Sept.–Nov. departures", "Source: CheapOair data reported by Forbes")
    a = at(f, 84.5); num(a, e, 92, 1070, "2025", 40, SOFT); rect(a, e, 92, 1125, 590, 80, PALE, "20", layer=2); num(a, e, 705, 1130, "≤ $300", 64, SOFT, bold=1)
    a = at(f, 82.4); num(a, e, 92, 1230, "2026", 40); rect(a, e, 92, 1285, 690, 80, RED, "10", layer=2); num(a, e, 805, 1290, "$350+", 64, bold=1)

    s = L["L10"]; e = s["end"]
    head_(s["start"], e, "Rising costs hit travel", "Share who said it affects their decisions", "Forbes Advisor survey of 1,000 Americans")
    a = at(s, 115.1); num(a, e, 90, 1055, "30%", 175, bold=1); num(a, e, 560, 1135, "Airfare", 62)
    a = at(s, 119.4); num(a, e, 90, 1225, "29%", 175, bold=1); num(a, e, 560, 1305, "Fuel costs", 62)

    u = L["L11"]; e = u["end"]
    head_(u["start"], e, "Travel prices", "Projected increase in 2026", "Source: U.S. Travel Association")
    a = at(u, 127.1); num(a, e, 90, 1060, "+7.2%", 200, bold=1)
    a = at(u, 130.0); num(a, e, 92, 1265, "More than double the projected\\Noverall inflation rate", 52)

    c = L["L13"]; e = c["end"]
    head_(c["start"], e, "How students may cope", "", "", y=1000)
    for src, y, label in ((146.2, 1100, "Carpool"), (147.1, 1200, "Split gas money"), (148.6, 1300, "Book flights early")):
        a = at(c, src); rect(a, e, 96, y + 24, 24, 24, RED, layer=2); num(a, e, 150, y, label, 68)

    # end card
    z = total
    text(z, z+END, 110, 520, "Sources", 100, "&HFFFFFF&", SERIF, 1)
    text(z, z+END, 112, 680, "AAA\\NForbes / CheapOair\\NForbes Advisor\\NU.S. Travel Association", 58, "&HFFFFFF&")
    text(z, z+END, 112, 1120, "Reporting by Dawson Iasillo", 44, "&HBBBBBB&")

    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Helvetica Neue,58,&H00FFFFFF,&H000000FF,&H50000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,400,1
Style: Card,Helvetica Neue,50,&H001A1A1A,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Draw,Arial,20,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    open(f"{WORK}/captions.ass","w").write(head + "\n".join(ev) + "\n")

def final():
    out = f"{OUT}/holiday-travel-v4.mp4"
    run([FF,"-y","-loglevel","error","-i",f"{WORK}/base.mp4","-vf",f"ass={WORK}/captions.ass:fontsdir=/System/Library/Fonts",
         "-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out])
    print("rendered", out, f"{duration(out):.1f}s")

SPEED = pieces()[2]
if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, fn in (("audio",audio),("cut",cut),("ass",ass),("final",final)):
        if w in (name, "all"): fn()
