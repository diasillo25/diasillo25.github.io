#!/usr/bin/env python3
"""Build the UNL Spotify Wrapped edit: cuts -> base.mp4 -> captions/graphics (ASS) -> final.
Run: python3 build.py [cuts|assemble|ass|final|all]"""
import subprocess, sys, os, glob

CLIPS = "/Users/dawsoniasillo/Documents/PracticeClips"
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work"); os.makedirs(WORK, exist_ok=True)
OUT = os.path.join(HERE, "..", "..", "exports"); os.makedirs(OUT, exist_ok=True)
FF = os.path.expanduser("~/.local/bin/ffmpeg")

SRC = {
 "01": ("Brandon Jurgens_20261202_130105.mp4", True),
 "02": ("Fisher Madsen_fishnsydney1.MOV", False),
 "03": ("Fisher Madsen_fishnsydney2.MOV", False),
 "04": ("Hannah_Nazarenus_IMG_9715.mov", False),
 "05": ("Izabell_Escobar_IMG_5208.MOV", True),
 "06": ("Jagger_Hopkins_IMG_7432.MOV", False),
 "07": ("Kal_O’Bryant_IMG_7069.mov", False),
 "08": ("Kalen_Krohn_jalenspotify.MOV", True),
 "09": ("Mackenzie Evans_20261202_124810.mp4", False),
 "10": ("Natalie Hill_IMG_0184.MOV", True),
 "11": ("Noora Mohamed Jr_IMG_3176.mov", False),
 "12": ("Noora Mohamed Jr_IMG_3178.mov", False),
 "13": ("Sophie_Farrell_IMG_4625.mov", False),
}

# Each shot: id, src, in, out, kicker, tag(descriptor), captions[(t0,t1,text)], stamps[(t,dur,text)]  (times in SOURCE seconds)
# In caption text, *word* = highlighted.
SHOTS = [
 # --- hook
 dict(id="A", src="02", i=4.2, o=6.4, kick=None, caps=[(4.4,5.5,"My Spotify Wrapped"),(5.55,6.4,"was *MESSY.*")], title=True),
 dict(id="B", src="11", i=7.0, o=10.0, kick=None, caps=[(7.3,8.8,"I don't know how Spotify works."),(8.8,10.0,"*Is this anything?*")]),
 dict(id="C", src="08", i=24.7, o=28.1, kick=None, caps=[(25.0,26.6,"Listening age? *72.*"),(26.8,28.1,"I was *OLD.*")], stamps=[(25.4,2.3,"AGE 72")]),
 # --- top artist
 dict(id="D", src="04", i=2.6, o=5.4, kick="TOP ARTIST", caps=[(2.7,4.5,"My number one artist is"),(4.6,5.4,"*DRAKE.*")]),
 dict(id="E", src="09", i=5.2, o=7.3, kick="TOP ARTIST", caps=[(5.4,6.0,"My top artist is"),(6.0,7.3,"*PINK FLOYD.*")]),
 dict(id="F", src="13", i=6.8, o=9.8, kick="TOP ARTIST", caps=[(7.0,7.9,"C-Breezy..."),(8.0,9.8,"*CHRIS BROWN,* y'all")]),
 dict(id="H", src="06", i=44.1, o=46.5, kick="TOP ARTIST", tag="Junior, Journalism", caps=[(44.3,46.5,"*Remi Wolf* was my top artist")]),
 # --- top %
 dict(id="I", src="02", i=16.4, o=19.3, kick="TOP LISTENER", caps=[(16.6,17.9,"I was the top 3%"),(17.9,19.3,"of *DUA LIPA* this year")], stamps=[(17.2,1.9,"TOP 3%")]),
 dict(id="J", src="10", i=12.6, o=15.2, kick="TOP LISTENER", caps=[(12.8,13.5,"George Ezra,"),(13.6,15.2,"top *0.05%*")], stamps=[(14.0,1.2,"TOP 0.05%")]),
 dict(id="L", src="08", i=17.9, o=22.9, kick="TOP LISTENER", caps=[(18.6,20.0,"For Dijon, actually,"),(20.2,22.9,"but he was my *FIFTH.*\\NThat doesn't make any sense.")], stamps=[(18.6,2.2,"TOP 0.1%")]),
 dict(id="M", src="03", i=27.9, o=35.1, kick="TOP LISTENER", caps=[(28.0,29.9,"and I was in the top 7%"),(29.9,32.8,"of fans for the podcast\\N*MY BROTHER, MY BROTHER AND ME*"),(32.9,35.1,"which I listen to\\Nwhen I'm going to sleep")], stamps=[(28.6,1.8,"TOP 7%")]),
 # --- listening age
 dict(id="N", src="06", i=29.2, o=33.0, kick="LISTENING AGE", tag="Junior, Journalism", caps=[(29.4,30.4,"Last year: *23*"),(30.5,33.0,"then it moved up to *25*")], stamps=[(30.4,2.5,"23 → 25")]),
 dict(id="O", src="07", i=22.6, o=28.1, kick="LISTENING AGE", caps=[(22.8,24.5,"*73.* 73."),(25.7,28.1,"I wouldn't expect that\\Nfor like a DJ")], stamps=[(22.9,2.6,"AGE 73")]),
 dict(id="P", src="12", i=28.6, o=33.7, kick="LISTENING AGE", caps=[(29.6,30.7,"It puts me at *43.*"),(30.8,33.7,"I'M NOT 43.")], stamps=[(30.3,3.2,"AGE 43")]),
 # --- minutes
 dict(id="S", src="12", i=14.4, o=19.5, kick="MINUTES LISTENED", caps=[(14.6,16.1,"I listened to Spotify"),(16.2,19.5,"*28,253* minutes last year")], stamps=[(16.4,3.0,"28,253 MIN")]),
 dict(id="R", src="11", i=21.3, o=27.0, kick="MINUTES LISTENED", caps=[(21.4,23.1,"I guess my top artist was"),(23.1,24.8,"*ZACH BRYAN*"),(24.8,27.0,"and I listened for *44,182* minutes")], stamps=[(25.0,2.0,"44,182 MIN")]),
 # --- genres
 dict(id="T", src="12", i=36.0, o=42.3, kick="GENRES", caps=[(36.2,38.2,"I jump between *200 GENRES*"),(40.3,42.3,"I'm all over the place.")], stamps=[(37.0,2.4,"200 GENRES")]),
 dict(id="U", src="12", i=44.4, o=53.7, kick="GENRES", caps=[(44.6,46.9,"#1 *RED DIRT COUNTRY*"),(46.9,48.8,"#2 *POP PUNK*"),(48.8,50.6,"#3 *ALTERNATIVE ROCK*"),(50.6,52.2,"#4 *CLASSIC ROCK*"),(52.2,53.7,"#5 *METAL*")]),
 dict(id="V", src="05", i=10.4, o=17.0, kick="GENRES", tag="Senior, Biology & Psych", caps=[(10.6,12.9,"I was a top 10% listener in"),(13.0,14.9,"*MYSTICAL AMBIANCE*"),(14.9,17.0,"because that's what\\NI listen to when I study")], stamps=[(12.0,1.5,"TOP 10%")]),
 # --- button
 dict(id="W", src="06", i=18.3, o=23.9, kick=None, tag="Junior, Journalism", caps=[(18.4,20.9,"He's *APPLE MUSIC*"),(20.9,23.9,"and he was jealous of\\Nseeing everybody's stories")]),
 dict(id="X", src="01", i=5.2, o=8.5, kick=None, caps=[(5.3,6.8,"My top song was\\N*IN MY DREAM*"),(6.8,8.5,"It's from a stage musical.")]),
]
END_DUR = 3.2

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(" ".join(cmd)); print(r.stderr[-1500:]); sys.exit(1)

TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,")

def cuts():
    for s in SHOTS:
        out = f"{WORK}/shot_{s['id']}.mp4"
        if os.path.exists(out): continue
        f, hdr = SRC[s["src"]]
        d = s["o"] - s["i"]
        vf = ((TONEMAP) if hdr else "") + "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"
        af = f"afade=t=in:d=0.04,afade=t=out:st={d-0.06:.3f}:d=0.06,loudnorm=I=-15:TP=-1.5:LRA=7"
        run([FF,"-y","-loglevel","error","-ss",f"{s['i']}","-t",f"{d:.3f}","-i",f"{CLIPS}/{f}",
             "-map","0:v:0","-map","0:a:0","-vf",vf,"-af",af,"-c:v","libx264","-crf","18","-preset","veryfast",
             "-c:a","aac","-b:a","192k","-ar","48000","-ac","2",out])
        print("cut", s["id"])
    end = f"{WORK}/shot_END.mp4"
    if not os.path.exists(end):
        run([FF,"-y","-loglevel","error","-f","lavfi","-i",f"color=c=0x0e0e12:s=1080x1920:r=30:d={END_DUR}",
             "-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t",str(END_DUR),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
             "-c:a","aac","-b:a","192k",end])

def timeline():
    t=0; tl=[]
    for s in SHOTS:
        d=s["o"]-s["i"]; tl.append((s,t,d)); t+=d
    return tl, t

def assemble():
    tl,total = timeline()
    lst = f"{WORK}/list.txt"
    with open(lst,"w") as fh:
        for s,_,_ in tl: fh.write(f"file 'shot_{s['id']}.mp4'\n")
        fh.write("file 'shot_END.mp4'\n")
    run([FF,"-y","-loglevel","error","-f","concat","-safe","0","-i",lst,"-c:v","libx264","-crf","17","-preset","veryfast",
         "-c:a","aac","-b:a","192k","-ar","48000",f"{WORK}/base.mp4"])
    print(f"base.mp4  body {total:.1f}s + end {END_DUR}s = {total+END_DUR:.1f}s")

def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"

LIME="&H3DFFC6&"   # BGR of #C6FF3D
PINK="&HB469FF&"   # #FF69B4

def fmt(text):
    # *word* -> highlight
    parts=text.split("*"); out=""
    for k,p in enumerate(parts):
        out += (f"{{\\c{LIME}}}{p}{{\\c&HFFFFFF&}}" if k%2 else p)
    return out

def ass():
    tl,total = timeline()
    L=[]
    L.append(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Avenir Next Condensed,104,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,1,0,1,9,3,5,60,60,0,1
Style: Stamp,Avenir Next Condensed,170,{LIME},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,1,12,6,5,40,40,0,1
Style: Kick,Avenir Next Condensed,50,&H00101010,&H000000FF,{LIME},&H00000000,-1,0,0,0,100,100,4,0,3,16,0,8,40,40,150,1
Style: Tag,Avenir Next Condensed,42,&H00FFFFFF,&H000000FF,&HC0000000,&H00000000,-1,0,0,0,100,100,2,0,3,12,0,7,50,50,260,1
Style: Title1,Avenir Next Condensed,120,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,1,10,5,8,40,40,170,1
Style: Title2,Avenir Next Condensed,64,{LIME},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,3,0,1,8,4,8,40,40,330,1
Style: End1,Avenir Next Condensed,130,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,1,0,0,5,60,60,0,1
Style: End2,Avenir Next Condensed,60,{LIME},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,3,0,1,0,0,5,60,60,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text""")
    pop = r"{\fscx70\fscy70\t(0,110,\fscx106\fscy106)\t(110,200,\fscx100\fscy100)}"
    for s,t0,d in tl:
        m = lambda x: t0 + (x - s["i"])
        for a,b,text in s.get("caps",[]):
            L.append(f"Dialogue: 1,{ts(m(a))},{ts(m(b))},Cap,,0,0,0,,{{\\pos(540,1330)}}{pop}{fmt(text)}")
        for a,dur,text in s.get("stamps",[]):
            rot = -7 if hash(text)%2 else 6
            anim = (f"{{\\pos(540,560)\\frz{rot}\\fscx0\\fscy0\\t(0,120,\\fscx125\\fscy125)\\t(120,230,\\fscx100\\fscy100)"
                    f"\\t({int((dur-0.18)*1000)},{int(dur*1000)},\\alpha&HFF&)}}")
            L.append(f"Dialogue: 2,{ts(m(a))},{ts(m(a)+dur)},Stamp,,0,0,0,,{anim}{text}")
        if s.get("kick"):
            L.append(f"Dialogue: 0,{ts(t0)},{ts(t0+d)},Kick,,0,0,0,,{{\\fad(120,0)}} {s['kick']} ")
        if s.get("tag"):
            L.append(f"Dialogue: 0,{ts(t0+0.2)},{ts(t0+d)},Tag,,0,0,0,,{{\\fad(120,0)}} {s['tag']} ")
        if s.get("title"):
            L.append(f"Dialogue: 3,{ts(t0)},{ts(t0+2.4)},Title1,,0,0,0,,{{\\fad(0,250)\\fscx80\\fscy80\\t(0,150,\\fscx100\\fscy100)}}WE ASKED UNL")
            L.append(f"Dialogue: 3,{ts(t0+0.2)},{ts(t0+2.4)},Title2,,0,0,0,,{{\\fad(150,250)}}how was your Spotify Wrapped?")
    e=total
    L.append(f"Dialogue: 1,{ts(e)},{ts(e+END_DUR)},End1,,0,0,0,,{{\\pos(540,820)\\fad(150,0)}}How did\\N{{\\c{LIME}}}YOUR{{\\c&HFFFFFF&}}\\NWrapped go?")
    L.append(f"Dialogue: 1,{ts(e+0.3)},{ts(e+END_DUR)},End2,,0,0,0,,{{\\pos(540,1180)\\fad(200,0)}}Tell us in the comments")
    open(f"{WORK}/captions.ass","w").write("\n".join(L)+"\n")
    print("ass written")

def final():
    out=os.path.abspath(f"{OUT}/unl-spotify-wrapped-v1.mp4")
    run([FF,"-y","-loglevel","error","-i",f"{WORK}/base.mp4","-vf",f"ass={WORK}/captions.ass:fontsdir=/System/Library/Fonts",
         "-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out])
    print("rendered",out)

if __name__=="__main__":
    what=sys.argv[1] if len(sys.argv)>1 else "all"
    if what in("cuts","all"): cuts()
    if what in("assemble","all"): assemble()
    if what in("ass","all"): ass()
    if what in("final","all"): final()
