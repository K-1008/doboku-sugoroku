# PV: edl.json から紹介動画を組み立てる (2026-09-29)
#   python build_pv.py 提出用/動画素材/edl.json   (anaconda の python: Pillow 不要、ffmpeg は winget の Gyan.FFmpeg)
#   PV_ONLY=3,40 python build_pv.py ...        -> そのカットだけ作り直して連結し直す
#
# edl.json
#   segments: [{clip, ss, dur, telops: [[png, start, end], ...], game_vol, fade_in, fade_out, zoom: [z0, z1],
#               speed, xfade: {clip, ss, at, len}}]   ... 1 本ずつ seg_NN.mp4 (1920x1080 30fps + ゲーム音) にして連結
#   narration: [[mp3, start_s], ...]      bgm: [[wav, start_s, end_s, vol, src_ss], ...]
#   sfx: [[file_or_"beep", start_s, vol], ...]
# 録画 (raw/*.mkv) と同名の .wav がゲーム音。映像より先に録音が始まっているので、差 (wav長 - mkv長) だけずらす。
import glob, json, os, subprocess, sys

FFB = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin"))[0]
FF, FP = os.path.join(FFB, "ffmpeg"), os.path.join(FFB, "ffprobe")
FPS = 30


def dur(p):
    return float(subprocess.check_output([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(" ".join(cmd)[:3000])
        print(r.stderr[-3000:])
        raise SystemExit("ffmpeg failed")


def audio_offset(clip):
    wav = os.path.splitext(clip)[0] + ".wav"
    if not os.path.exists(wav):
        return None, 0.0
    return wav, max(0.0, dur(wav) - dur(clip))


def seg(i, s, base, work, tdir="telop"):
    clip = os.path.join(base, s["clip"])
    ss, d = s.get("ss", 0.0), s["dur"]
    speed = s.get("speed", 1.0)
    src_d = d * speed
    out = os.path.join(work, f"seg_{i:02d}.mp4")
    ins = ["-ss", f"{ss:.3f}", "-t", f"{src_d + 0.5:.3f}", "-i", clip]
    cr = ""
    if s.get("crop"):   # [x, y, w, h] as fractions of the frame (keep 16:9: w == h)
        x, y, cw, ch = s["crop"]
        cr = f"crop=iw*{cw}:ih*{ch}:iw*{x}:ih*{y},"
    vf = [f"[0:v]setpts=(PTS-STARTPTS)/{speed},fps={FPS},{cr}scale=1920:1080:flags=lanczos,setsar=1"]
    if s.get("still"):
        # 静止画 (最初のフレーム) を dur 秒
        ins = ["-ss", f"{ss:.3f}", "-i", clip]
        vf = [f"[0:v]trim=end_frame=1,loop=loop={int(d * FPS) + 5}:size=1:start=0,setpts=N/{FPS}/TB,scale=1920:1080:flags=lanczos,setsar=1"]
    z = s.get("zoom")
    if z:
        z0, z1 = z
        n = int(d * FPS)
        # ゆっくり寄る / 引く (中央)
        vf[-1] += (f",scale=3840:2160,zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                   f":d=1:s=1920x1080:fps={FPS}")
    vf[-1] += "[v0]"
    last = "v0"
    nin = 1
    xf = s.get("xfade")
    if xf:
        ins += ["-ss", f"{xf['ss']:.3f}", "-t", f"{d:.3f}", "-i", os.path.join(base, xf["clip"])]
        vf.append(f"[{nin}:v]setpts=PTS-STARTPTS,fps={FPS},scale=1920:1080:flags=lanczos,setsar=1[x1]")
        vf.append(f"[{last}][x1]xfade=transition=fade:duration={xf.get('len', 1.0)}:offset={xf['at']}[vx]")
        last = "vx"
        nin += 1
    for tl in s.get("telops", []):
        png, a, b = tl[:3]
        mode = tl[3] if len(tl) > 3 else ""
        ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", os.path.join(base, tdir, png)]
        fa = f"fade=in:st={a}:d=0.25:alpha=1,fade=out:st={max(a, b - 0.25)}:d=0.25:alpha=1"
        if mode == "pop":
            # logo pops in: scale 0.55 -> 1.06 -> 1.0 (ease out) around the frame center, over 0.7 s
            k = f"(if(lt(t-{a},0.5),0.55+0.51*sin(PI/2*(t-{a})/0.5),if(lt(t-{a},0.7),1.06-0.06*(t-{a}-0.5)/0.2,1.0)))"
            vf.append(f"[{nin}:v]format=rgba,fade=in:st={a}:d=0.3:alpha=1,"
                      f"scale=w='trunc(1920*max(0.55,{k})/2)*2':h='trunc(1080*max(0.55,{k})/2)*2':eval=frame[t{nin}]")
            vf.append(f"[{last}][t{nin}]overlay=x='(W-w)/2':y='(H-h)/2':format=auto:eval=frame[o{nin}]")
        else:
            vf.append(f"[{nin}:v]format=rgba,{fa}[t{nin}]")
            vf.append(f"[{last}][t{nin}]overlay=0:0:format=auto[o{nin}]")
        last = f"o{nin}"
        nin += 1
    post = []
    if s.get("fade_in"):
        post.append(f"fade=in:st=0:d={s['fade_in']}")
    if s.get("fade_out"):
        post.append(f"fade=out:st={d - s['fade_out']}:d={s['fade_out']}")
    vf.append(f"[{last}]" + (",".join(post) + "," if post else "") + f"trim=duration={d},format=yuv420p[vout]")
    # game audio
    wav, off = audio_offset(clip)
    gv = s.get("game_vol", 0.5)
    if wav and gv > 0 and not s.get("still"):
        ins += ["-ss", f"{ss + off:.3f}", "-t", f"{src_d + 0.5:.3f}", "-i", wav]
        at = f"atempo={speed}," if speed != 1.0 else ""
        fd = s.get("afade", 0.15)   # short fades at both ends so cuts do not click / jump
        af = (f"[{nin}:a]asetpts=PTS-STARTPTS,{at}aresample=48000,aformat=channel_layouts=stereo,volume={gv},atrim=duration={d},"
              f"apad=whole_dur={d},afade=t=in:d={fd},afade=t=out:st={max(0, d - fd - 0.05)}:d={fd + 0.05}[aout]")
    else:
        ins += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        af = f"[{nin}:a]atrim=duration={d}[aout]"
    fc = ";".join(vf + [af])
    run([FF, "-y", "-loglevel", "error"] + ins + ["-filter_complex", fc, "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS), "-c:a", "pcm_s16le", "-t", f"{d:.3f}", out])
    return out


def main(edl_path):
    base = os.path.dirname(os.path.abspath(edl_path))
    E = json.load(open(edl_path, encoding="utf-8"))
    work = os.path.join(base, "work", E.get("work_dir", "segs"))
    os.makedirs(work, exist_ok=True)
    only = set(int(x) for x in os.environ.get("PV_ONLY", "").split(",") if x)
    segs = []
    t = 0.0
    for i, s in enumerate(E["segments"]):
        p = os.path.join(work, f"seg_{i:02d}.mp4")
        if not only or i in only or not os.path.exists(p):
            seg(i, s, base, work, E.get("telop_dir", "telop"))
        print(f"seg {i:02d} {t:6.2f}-{t + s['dur']:6.2f} {s['clip']}")
        t += s["dur"]
        segs.append(p)
    total = t
    lst = os.path.join(work, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for p in segs:
            f.write(f"file '{p}'\n")
    joined = os.path.join(work, "joined.mkv")
    run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    # audio mix
    ins = ["-i", joined]
    parts, nar, bgm = ["[0:a]volume=1.0[g]"], [], []
    n = 1
    for nr in E.get("narration", []):
        f, st = nr[0], nr[1]
        if len(nr) >= 4:   # [mp3, start_s, from_s, to_s]: one phrase of the clip (to put pauses between phrases)
            ins += ["-ss", f"{nr[2]:.3f}", "-to", f"{nr[3]:.3f}"]
        ins += ["-i", os.path.join(base, "narration", f)]
        ms = int(st * 1000)
        parts.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={E.get('nar_vol', 1.6)},afade=t=in:d=0.04,adelay={ms}|{ms}[n{n}]")
        nar.append(f"[n{n}]")
        n += 1
    for b in E.get("bgm", []):
        f, st, en, vol, sss = b[:5]
        fi, fo = (b[5], b[6]) if len(b) >= 7 else (1.2, 1.5)
        ins += ["-ss", f"{sss:.3f}", "-t", f"{en - st:.3f}", "-i", os.path.join(base, f)]
        ms = int(st * 1000)
        L = en - st
        parts.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},afade=t=in:curve=qsin:d={fi},"
                     f"afade=t=out:curve=qsin:st={max(0, L - fo)}:d={fo},adelay={ms}|{ms}[b{n}]")
        bgm.append(f"[b{n}]")
        n += 1
    for f, st, vol in E.get("sfx", []):
        if f.startswith("beep"):
            # 警告音: 880/660Hz の交互 2 回
            ins += ["-f", "lavfi", "-t", "0.9", "-i",
                    "aevalsrc='0.5*sin(2*PI*(if(lt(mod(t,0.45),0.22),880,660))*t)*lt(mod(t,0.45),0.4)':s=48000:c=stereo"]
        elif f.startswith("ding"):
            ins += ["-f", "lavfi", "-t", "0.6", "-i", "aevalsrc='0.5*sin(2*PI*1320*t)*exp(-6*t)':s=48000:c=stereo"]
        else:
            ins += ["-i", os.path.join(base, f)]
        ms = int(st * 1000)
        parts.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{n}]")
        nar.append(f"[s{n}]")
        n += 1
    nn = len([x for x in nar if x.startswith("[n")])
    parts.append("".join(x for x in nar if x.startswith("[n")) + f"amix=inputs={nn}:normalize=0:duration=longest,asplit=2[nm][key]")
    sfx = [x for x in nar if x.startswith("[s")]
    parts.append("".join(bgm) + f"amix=inputs={len(bgm)}:normalize=0:duration=longest[bg]")
    # ナレーション中は BGM とゲーム音を下げる
    parts.append("[key]asplit=2[k1][k2]")
    parts.append("[bg][k1]sidechaincompress=threshold=0.05:ratio=5:attack=80:release=900[bgd]")
    parts.append("[g][k2]sidechaincompress=threshold=0.05:ratio=3:attack=80:release=900[gd]")
    parts.append("[gd][bgd][nm]" + "".join(sfx) + f"amix=inputs={3 + len(sfx)}:normalize=0:duration=first,"
                 f"atrim=duration={total}[aout]")
    mix = os.path.join(work, "mix.wav")
    run([FF, "-y", "-loglevel", "error"] + ins + ["-filter_complex", ";".join(parts), "-map", "[aout]", "-c:a", "pcm_s16le", mix])
    # loudnorm 2 pass (linear = one gain for the whole film, no pumping)
    r = subprocess.run([FF, "-hide_banner", "-i", mix, "-af", "loudnorm=I=-15:TP=-1.5:LRA=14:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    # loudnorm falls back to its dynamic (pumping) mode when linear would clip, so apply one fixed gain + a limiter
    gain = -15.0 - float(m["input_i"])
    ln = f"volume={gain:.2f}dB,alimiter=limit=0.89:attack=5:release=80:level=false"
    print("loudness", m["input_i"], "LUFS -> gain", round(gain, 2), "dB")
    out = os.path.join(base, E.get("output", "土木すごろく_PV.mp4"))
    run([FF, "-y", "-loglevel", "error", "-i", joined, "-i", mix, "-map", "0:v", "-map", "1:a", "-af", ln + ",aresample=48000",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{total:.3f}", out])
    print("OUT", out, round(dur(out), 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])
