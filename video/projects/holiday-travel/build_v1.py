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
 ("L1",3,5.88,11.66,"A","Finals are over, bags are packed, and thousands of UNL students are heading home for the holidays."),
 ("L2",3,19.08,25.22,[2890,2896,2906],"But before students can make it to the dinner table, there's one more thing they have to budget for: the trip home."),
 ("L3",3,26.00,34.40,[2876,2877,2898,2899],"Whether you're driving across Nebraska, heading to Omaha, or flying out of Lincoln, getting home can come with a pretty big price tag."),
 ("L4",3,38.04,41.78,"A","For students driving home, gas is one of the biggest expenses."),
 ("L5",3,45.70,67.48,[2875,2881,2882,2883,2884,2885,2880],"According to AAA, Nebraska's average price for regular gas was about $3.31 per gallon on December 6. That's up from about $2.67 per gallon at the same time last year. That's roughly a 64-cent increase per gallon. And for students driving several hours across the state, those extra dollars can add up."),
 ("L6",3,68.38,70.66,"A","But driving isn't always the cheaper option."),
 ("L7",2,77.00,88.56,[2900,2901,2902],"According to Forbes, average domestic airfare prices in 2026 have climbed above $350, compared with prices at or below $300 for the same dates in 2025."),
 ("L8",3,88.38,94.26,[2905,2906],"For students flying home, booking tickets around the holidays can make an already expensive trip even harder to afford."),
 ("L9",3,95.05,98.32,"A","And it's not just Nebraska students feeling this pressure."),
 ("L10",3,107.28,120.50,[2904,2903,2907],"A Forbes Advisor survey of 1,000 Americans planning to travel in 2026 found that 30% said rising airfare was affecting their travel decisions, while 29% pointed to increase in fuel costs."),
 ("L11",3,120.88,131.72,[2908,2909,2897],"The U.S. Travel Association also projects travel-related prices will increase 7.2% in 2026, more than double its projected overall inflation rate."),
 ("L12",1,111.44,119.28,[2891,2893,2895],"For college students already paying for tuition, rent, groceries, and other everyday expenses, traveling home can mean cutting costs elsewhere."),
 ("L13",3,143.90,149.78,[2894,2882],"Some students may carpool, split gas money with friends, or book flights months in advance."),
 ("L14",3,150.72,154.16,[2892],"Others may have to rethink their holiday travel plans altogether."),
 ("L15",3,158.12,162.76,"A","For UNL students, the holidays are a chance to take a break and reconnect with family."),
 ("L16",3,163.24,170.22,"A","But as transportation costs keep rising, getting home for the holidays is becoming another expense students have to plan around."),
 ("L17",3,170.95,176.50,"A","Because sometimes the hardest part of going home isn't leaving Lincoln. It's paying to get there."),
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

VOICE = ("highpass=f=85,afftdn=nr=12:nf=-35,equalizer=f=130:t=q:w=1:g=3,equalizer=f=350:t=q:w=1.2:g=-3,"
         "equalizer=f=3800:t=q:w=1:g=2.5,deesser=i=0.3,acompressor=threshold=0.1:ratio=3:attack=8:release=160:makeup=2,"
         "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000")

def audio():
    for n, f in TAKES.items():
        run([FF,"-y","-loglevel","error","-i",f"{DL}/{f}","-map","0:a:0","-ac","1","-af",VOICE,f"{WORK}/voice{n}.wav"])
    run([FF,"-y","-loglevel","error","-ss","8","-t","9","-i",f"{DL}/{TAKES[3]}","-ss","8","-t","9","-i",f"{WORK}/voice3.wav",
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
                ss = max(0, min(1.0, duration(src) - need - .2))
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
    def add(layer, a, b, style, text): ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{text}")
    def rect(a, b, x, y, w, h, colour="&HFFFFFF&", alpha="00", layer=1):
        add(layer, a, b, "Draw", f"{{\\an7\\pos({x},{y})\\1c{colour}\\1a&H{alpha}&\\fad(150,0)\\p1}}m 0 0 l {w} 0 {w} {h} 0 {h}{{\\p0}}")
    def text(a, b, x, y, s, size, colour=INK, font="Helvetica Neue", bold=0, layer=2):
        add(layer, a, b, "Card", f"{{\\an7\\pos({x},{y})\\fn{font}\\fs{size}\\b{bold}\\1c{colour}\\fad(150,0)}}{s}")
    SERIF = "Times New Roman"
    for x in lines:
        for a, b, t in captions(x): add(5, a, b, "Cap", t)

    # opening headline
    h = L["L1"]
    rect(0, h["end"], 70, 1090, 760, 230)
    text(0, h["end"], 105, 1105, "The price of\\Ngetting home", 100, font=SERIF, bold=1)
    # name
    n = L["L4"]
    rect(n["start"], n["end"], 70, 1180, 560, 150)
    text(n["start"], n["end"], 100, 1192, "Dawson Iasillo", 68, font=SERIF, bold=1)
    text(n["start"], n["end"], 102, 1272, "REPORTER", 34, GRAY)

    def card(a, b, height, title, sub, source):
        rect(a, b, 60, 250, 960, height, alpha="0A")
        text(a, b, 105, 280, title, 64, font=SERIF, bold=1)
        if sub: text(a, b, 107, 358, sub, 38, GRAY)
        text(a, b, 107, 250 + height - 62, source, 32, GRAY)

    g = L["L5"]; e = g["end"]
    card(g["start"], e, 900, "Gas in Nebraska", "Average price per gallon, regular", "Source: AAA")
    a = at(g, 50.2); text(a, e, 105, 420, "$3.31", 190, RED, bold=1); text(a, e, 640, 510, "Dec. 6, 2026", 46)
    a = at(g, 55.2); text(a, e, 105, 640, "$2.67", 150, GRAY, bold=1); text(a, e, 640, 712, "A year earlier", 46, GRAY)
    a = at(g, 60.3); rect(a, e, 105, 858, 870, 4, PALE, layer=2); text(a, e, 105, 885, "+64¢ per gallon", 100, RED, bold=1)

    f, f2 = L["L7"], L["L8"]; a0, e = f["start"], f2["end"]
    card(a0, e, 780, "Domestic airfare", "Average price, Sept.–Nov. departures", "Source: CheapOair data reported by Forbes")
    a = at(f, 84.5); text(a, e, 107, 440, "2025", 46, GRAY); rect(a, e, 107, 505, 600, 110, PALE, layer=2); text(a, e, 730, 525, "≤ $300", 66, GRAY, bold=1)
    a = at(f, 82.4); text(a, e, 107, 670, "2026", 46); rect(a, e, 107, 735, 700, 110, RED, layer=2); text(a, e, 825, 757, "$350+", 66, RED, bold=1)

    s = L["L10"]; e = s["end"]
    card(s["start"], e, 800, "Rising costs hit travel", "Share who said it affects their decisions", "Forbes Advisor survey of 1,000 Americans")
    a = at(s, 112.9); text(a, e, 105, 420, "30%", 220, RED, bold=1); text(a, e, 640, 525, "Airfare", 64)
    a = at(s, 117.6); text(a, e, 105, 670, "29%", 220, INK, bold=1); text(a, e, 640, 775, "Fuel costs", 64)

    u = L["L11"]; e = u["end"]
    card(u["start"], e, 690, "Travel prices", "Projected increase in 2026", "Source: U.S. Travel Association")
    a = at(u, 125.5); text(a, e, 105, 420, "+7.2%", 250, RED, bold=1)
    a = at(u, 128.5); text(a, e, 107, 700, "More than double the projected\\Noverall inflation rate", 54)

    c = L["L13"]; e = c["end"]
    card(c["start"], e, 620, "How students may cope", "", "")
    for src, y, label in ((145.1, 410, "Carpool"), (146.0, 530, "Split gas money"), (148.0, 650, "Book flights early")):
        a = at(c, src); rect(a, e, 110, y + 24, 26, 26, RED, layer=2); text(a, e, 170, y, label, 72)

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
    out = f"{OUT}/holiday-travel-v1.mp4"
    run([FF,"-y","-loglevel","error","-i",f"{WORK}/base.mp4","-vf",f"ass={WORK}/captions.ass:fontsdir=/System/Library/Fonts",
         "-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out])
    print("rendered", out, f"{duration(out):.1f}s")

SPEED = pieces()[2]
if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, fn in (("audio",audio),("cut",cut),("ass",ass),("final",final)):
        if w in (name, "all"): fn()
