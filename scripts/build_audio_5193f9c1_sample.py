"""
15-second quiet-luxury sample timeline & master audio builder for 5193f9c14222c9222c4c94b874d030d9.mp4.

Timeline (60fps frame-snapped, single source of truth):
- S01 [0.0000 -> 8.2833s] (497f): State A — "三十多岁离婚，一个人带起十多岁的娃儿，那几年，真的感觉天都塌了。"
  (Source 0.03s -> 8.31s, strictly before the 8.55-8.75s nervous chuckle NG!)
- S02 [8.2833 -> 14.0500s] (346f): State A->B->A — "但是没想到，后来撑起我的一片天的啊，是这个我原本啥子都不懂的行业——房地产。"
  (Source 8.98s -> 14.74s; final syllable of "房地产" lands DEAD-ON 14.0500s!)
- S03 [14.0500 -> 17.6500s] (216f): State C — Exact 3.600s 24.220s->27.820s breath card + 6-hit Chongqing beat montage!

Sync math:
  hook_end = 14.0500s
  intro_bgm_offset = 24.220 - 14.0500 = 10.1700s (dead-on 142 BPM bar downbeat 10.16s of BGM/开头.mp3!)
  So out_t = 14.0500s hits 开头.mp3 EXACTLY at 24.2200s!
"""
import os
import json
import wave
import math
import subprocess
import numpy as np

FFMPEG = r"D:\tool\autocut\ffmpeg.exe"
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"

PROJECT_DIR = r"F:\天翼云盘下载\ai"
SRC_VIDEO = os.path.join(PROJECT_DIR, "5193f9c14222c9222c4c94b874d030d9.mp4")
BGM_DIR = os.path.join(PROJECT_DIR, "BGM")
SFX_DIR = os.path.join(PROJECT_DIR, "sfx")

SCRATCH = r"C:\Users\chenc\.gemini\antigravity\brain\687f595c-8d34-474f-bf43-69dace9c815d\scratch"
AUDIO_OUT = os.path.join(SCRATCH, "audio_5193_sample")
os.makedirs(AUDIO_OUT, exist_ok=True)

SR = 48000
FPS = 60


def snap_f(t):
    return int(round(t * FPS))


def f_to_s(f):
    return f / float(FPS)


def build_timeline():
    shots = []
    cur_f = 0

    def add_shot(shot_id, dur_s, voice_clips=None, meta=None):
        nonlocal cur_f
        n_f = snap_f(dur_s)
        f0, f1 = cur_f, cur_f + n_f
        cur_f = f1
        t0, t1 = f_to_s(f0), f_to_s(f1)
        v_list = []
        for vc in (voice_clips or []):
            v_list.append({
                "out_t0": round(t0 + vc["local_start"], 4),
                "out_t1": round(t0 + vc["local_start"] + (vc["src_t1"] - vc["src_t0"]), 4),
                "src_t0": vc["src_t0"],
                "src_t1": vc["src_t1"],
                "local_start": vc["local_start"],
            })
        shots.append({
            "id": shot_id,
            "f0": f0, "f1": f1, "n_frames": n_f,
            "t0": round(t0, 4), "t1": round(t1, 4), "dur": round(t1 - t0, 4),
            "voice": v_list,
            "meta": meta or {},
        })

    # S01: State A — Opening emotional hook sentence 1 (0.03 -> 8.31s speech + 0.08s dramatic breath before A->B glide)
    add_shot(
        "S01", 8.3667,
        [{"local_start": 0.0, "src_t0": 0.03, "src_t1": 8.31}],
        {"state": "A", "label": "三十多岁离婚，一个人带起十多岁的娃儿，那几年，真的感觉天都塌了"},
    )

    # S02: State A->B->A — Turning point sentence 2 (contiguous 8.98 -> 14.74s = 5.76s, "房地产" ends DEAD-ON 14.0500s!)
    add_shot(
        "S02", 5.7667,
        [{"local_start": 0.0, "src_t0": 8.98, "src_t1": 14.74}],
        {"state": "A->B->A", "label": "但是没想到，后来撑起我一片天的，是我原本啥都不懂的行业——房地产"},
    )

    # S03: State C — Exact 3.600s 24.22s->27.82s vacuum title card + 6-hit Chongqing beat montage
    add_shot(
        "S03", 3.6000,
        [],
        {"state": "C", "label": "24.22s 骤停留白卡「八年·靠自己」+ 6镜头重庆实景鼓点蒙太奇"},
    )

    total_frames = cur_f
    total_dur = f_to_s(total_frames)
    hook_end = shots[1]["t1"]     # 14.0500s
    montage_end = shots[2]["t1"]  # 17.6500s
    return {
        "fps": FPS,
        "sr": SR,
        "total_frames": total_frames,
        "total_dur": round(total_dur, 4),
        "hook_end": hook_end,
        "montage_end": montage_end,
        "intro_bgm_offset": round(24.220 - hook_end, 4),
        "shots": shots,
    }


def load_audio_stereo(path, sr=SR):
    raw = subprocess.check_output(
        [FFMPEG, "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
        stderr=subprocess.DEVNULL,
    )
    arr = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    return arr[:, 0].copy(), arr[:, 1].copy()


def highpass_fft(x, cutoff_hz, sr=SR):
    freqs = np.fft.rfftfreq(len(x), 1.0 / sr)
    X = np.fft.rfft(x)
    H = 1.0 / np.sqrt(1.0 + (cutoff_hz / np.maximum(freqs, 1.0)) ** 4)
    return np.fft.irfft(X * H, n=len(x))


def lowpass_fft(x, cutoff_hz, sr=SR):
    freqs = np.fft.rfftfreq(len(x), 1.0 / sr)
    X = np.fft.rfft(x)
    H = 1.0 / np.sqrt(1.0 + (freqs / cutoff_hz) ** 4)
    return np.fft.irfft(X * H, n=len(x))


def load_sfx(filename, t_start=0.0, t_end=None, fade_in=0.005, fade_out=0.05, hp_hz=None, lp_hz=None, pitch=1.0):
    sl, sr_ch = load_audio_stereo(os.path.join(SFX_DIR, filename))
    i0 = max(0, int(t_start * SR))
    i1 = len(sl) if t_end is None else min(len(sl), int(t_end * SR))
    sl, sr_ch = sl[i0:i1].copy(), sr_ch[i0:i1].copy()
    if pitch != 1.0 and len(sl) > 32:
        new_n = max(16, int(len(sl) / pitch))
        xo = np.linspace(0, 1, len(sl))
        xn = np.linspace(0, 1, new_n)
        sl = np.interp(xn, xo, sl)
        sr_ch = np.interp(xn, xo, sr_ch)
    if hp_hz:
        sl = highpass_fft(sl, hp_hz)
        sr_ch = highpass_fft(sr_ch, hp_hz)
    if lp_hz:
        sl = lowpass_fft(sl, lp_hz)
        sr_ch = lowpass_fft(sr_ch, lp_hz)
    n = len(sl)
    if fade_in > 0:
        fi = min(n, max(1, int(fade_in * SR)))
        r = np.linspace(0, 1, fi)
        sl[:fi] *= r
        sr_ch[:fi] *= r
    if fade_out > 0:
        fo = min(n, max(1, int(fade_out * SR)))
        r = np.linspace(1, 0, fo) ** 1.4
        sl[-fo:] *= r
        sr_ch[-fo:] *= r
    pk = max(float(np.max(np.abs(sl))), float(np.max(np.abs(sr_ch))), 1e-9)
    return sl / pk, sr_ch / pk


def add_stereo(buf_l, buf_r, clip, start_s, gain_l=1.0, gain_r=None):
    if gain_r is None:
        gain_r = gain_l
    sl, sr_ch = clip
    N = len(buf_l)
    idx = int(round(start_s * SR))
    if idx >= N:
        return
    src_off = 0
    if idx < 0:
        src_off = -idx
        idx = 0
    if src_off >= len(sl):
        return
    end = min(N, idx + (len(sl) - src_off))
    ln = end - idx
    if ln > 0:
        buf_l[idx:end] += sl[src_off:src_off + ln] * gain_l
        buf_r[idx:end] += sr_ch[src_off:src_off + ln] * gain_r


def build_clean_voice(tl):
    """Extract and polish 惠惠's voice along exact sample timeline."""
    N = int(round(tl["total_dur"] * SR))
    clean_wav = os.path.join(AUDIO_OUT, "src_voice_clean.wav")
    # Clean indoor office mic: gentle 85Hz HPF, tame 250Hz room boxiness, warm presence boost, gentle leveling
    af = (
        "highpass=f=85,"
        "lowpass=f=13500,"
        "equalizer=f=240:t=q:w=1.2:g=-1.8,"
        "equalizer=f=3200:t=q:w=1.4:g=2.0,"
        "acompressor=threshold=-20dB:ratio=2.4:attack=8:release=110:makeup=2.5dB,"
        "alimiter=limit=0.92"
    )
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-t", "20", "-i", SRC_VIDEO, "-vn", "-af", af,
         "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", clean_wav],
        check=True,
    )
    src_l, src_r = load_audio_stereo(clean_wav)
    src_m = 0.5 * (src_l + src_r)

    speech_samples = []
    for sh in tl["shots"]:
        for vc in sh["voice"]:
            a, b = int(vc["src_t0"] * SR), int(vc["src_t1"] * SR)
            speech_samples.append(src_m[a:b])
    all_sp = np.concatenate(speech_samples)
    active_rms = float(np.sqrt(np.mean(all_sp[np.abs(all_sp) > 0.015] ** 2)))
    target_rms = 10 ** (-15.0 / 20.0)
    gain = min(2.6, target_rms / max(active_rms, 1e-6))
    src_m *= gain
    print(f"[Voice] active_rms={active_rms:.4f}, applied gain={gain:.2f}x")

    vl = np.zeros(N, dtype=np.float64)
    vr = np.zeros(N, dtype=np.float64)

    for sh in tl["shots"]:
        for vc in sh["voice"]:
            s0 = int(round(vc["src_t0"] * SR))
            s1 = int(round(vc["src_t1"] * SR))
            seg = src_m[s0:s1].copy()
            # Micro de-click fades (22ms in, 35ms out; keep initial start crisp at 15ms so "三" isn't softened)
            fi_ms = 0.015 if sh["id"] == "S01" else 0.025
            fo_ms = 0.035
            fi = min(len(seg) // 4, int(fi_ms * SR))
            fo = min(len(seg) // 4, int(fo_ms * SR))
            if fi > 1:
                seg[:fi] *= np.linspace(0, 1, fi)
            if fo > 1:
                seg[-fo:] *= np.linspace(1, 0, fo)
            add_stereo(vl, vr, (seg, seg), vc["out_t0"], 1.0, 1.0)

    return vl, vr


def build_bgm(tl):
    """Exact synced 开头.mp3 (10.1700s -> 27.8200s): 0.21 under hook speech, 0.78 on 24.220s drop!"""
    N = int(round(tl["total_dur"] * SR))
    bgm_l = np.zeros(N, dtype=np.float64)
    bgm_r = np.zeros(N, dtype=np.float64)

    intro_l, intro_r = load_audio_stereo(os.path.join(BGM_DIR, "开头.mp3"))
    off_s = tl["intro_bgm_offset"]
    i0 = int(round(off_s * SR))
    seg_il = intro_l[i0:].copy()
    seg_ir = intro_r[i0:].copy()

    # Smooth 0.35s fade-in at t=0, graceful 0.55s cinema fade-out at sample end (27.82s)
    fi = int(0.35 * SR)
    seg_il[:fi] *= np.linspace(0, 1, fi)
    seg_ir[:fi] *= np.linspace(0, 1, fi)
    fo = int(0.55 * SR)
    seg_il[-fo:] *= np.linspace(1, 0, fo) ** 1.4
    seg_ir[-fo:] *= np.linspace(1, 0, fo) ** 1.4

    n_intro = len(seg_il)
    t_intro = np.arange(n_intro) / SR
    hook_end = tl["hook_end"]
    intro_gain = np.where(t_intro < hook_end - 0.06, 0.21, 0.78)
    r0 = max(0, int((hook_end - 0.06) * SR))
    r1 = min(n_intro, int((hook_end + 0.04) * SR))
    if r1 > r0:
        intro_gain[r0:r1] = np.linspace(0.21, 0.78, r1 - r0)
    seg_il *= intro_gain
    seg_ir *= intro_gain

    add_stereo(bgm_l, bgm_r, (seg_il, seg_ir), 0.0, 1.0, 1.0)
    print(f"[BGM Intro] 开头.mp3 offset={off_s:.4f}s -> hook_end={hook_end:.4f}s -> hits 开头.mp3 {off_s + hook_end:.4f}s (target 24.2200s!)")
    return bgm_l, bgm_r


def build_sfx(tl):
    """Restrained quiet-luxury CC0 SFX synced to exact state transitions & 24.22s montage hits."""
    N = int(round(tl["total_dur"] * SR))
    sl = np.zeros(N, dtype=np.float64)
    sr_ch = np.zeros(N, dtype=np.float64)
    sh = {s["id"]: s for s in tl["shots"]}

    boom = load_sfx("fs_816376_DSGNStngr_basic-trailer-boom-impact.mp3", 0.0, 1.4, fade_in=0.002, fade_out=0.45, lp_hz=2200)
    thud = load_sfx("fs_653370_DullThud-wav.mp3", 0.0, 0.36, fade_in=0.002, fade_out=0.12, hp_hz=70, lp_hz=2600)
    whoosh_soft = load_sfx("fs_701104_Whoosh-stereo-light-transition.mp3", 0.26, 0.84, fade_in=0.05, fade_out=0.16, hp_hz=180, lp_hz=5800)
    whoosh_q = load_sfx("fs_683101_quick-woosh.mp3", 0.15, 0.40, fade_in=0.015, fade_out=0.08, hp_hz=220, lp_hz=5500)

    # S02 start (8.2833s): IP glides down A->B & conceals NG chuckle excision cleanly
    add_stereo(sl, sr_ch, whoosh_soft, sh["S02"]["t0"] - 0.18, 0.09)

    # S02 climb-up right before "房地产" (local 4.88s -> out 13.16s) + subtle accent thud on "房地产" (local 5.10s -> out 13.38s)
    add_stereo(sl, sr_ch, whoosh_soft, sh["S02"]["t0"] + 4.68, 0.07)
    add_stereo(sl, sr_ch, thud, sh["S02"]["t0"] + 5.10, 0.13)

    # S03 (14.0500s = 24.220s drop): vacuum entry whoosh + Hit #1 BOOM (24.73s = +0.51s) + Hit #3 PEAK thud (25.58s = +1.36s)
    add_stereo(sl, sr_ch, whoosh_q, sh["S03"]["t0"] - 0.05, 0.12)
    add_stereo(sl, sr_ch, boom, sh["S03"]["t0"] + 0.51, 0.32)
    add_stereo(sl, sr_ch, thud, sh["S03"]["t0"] + 1.36, 0.20)

    return sl, sr_ch


def save_wav(path, l, r):
    stereo = np.stack([l, r], axis=1)
    stereo = np.clip(stereo, -0.97, 0.97)
    pcm = (stereo * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def main():
    tl = build_timeline()
    tl_path = os.path.join(SCRATCH, "timeline_5193_sample.json")
    with open(tl_path, "w", encoding="utf-8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=2)
    print(f"Saved timeline: {tl_path} (total={tl['total_dur']:.4f}s, {tl['total_frames']} frames)")
    for s in tl["shots"]:
        print(f"  {s['id']} [{s['t0']:6.2f} -> {s['t1']:6.2f}] ({s['dur']:4.2f}s) {s['meta']['state']:7s} | {s['meta']['label']}")

    vl, vr = build_clean_voice(tl)
    bl, br = build_bgm(tl)
    sl, sr_ch = build_sfx(tl)

    ml = vl + bl + sl
    mr = vr + br + sr_ch
    peak = max(float(np.max(np.abs(ml))), float(np.max(np.abs(mr))), 1e-6)
    if peak > 0.94:
        scale = 0.94 / peak
        ml *= scale
        mr *= scale
    ml = np.tanh(ml * 1.02) / 1.02
    mr = np.tanh(mr * 1.02) / 1.02

    master_wav = os.path.join(AUDIO_OUT, "master_5193_sample.wav")
    save_wav(master_wav, ml, mr)

    # Export full 17.65s MP3 audit clip for direct listening verification via read_file!
    audit_mp3 = os.path.join(AUDIO_OUT, "qa_audio_full_sample.mp3")
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", master_wav, "-b:a", "160k", audit_mp3],
        check=True,
    )
    rms = float(np.sqrt(np.mean(0.5 * (ml ** 2 + mr ** 2))))
    pk_db = 20 * math.log10(max(float(np.max(np.abs(ml))), float(np.max(np.abs(mr))), 1e-9))
    rms_db = 20 * math.log10(max(rms, 1e-9))
    print(f"DONE master_5193_sample.wav | peak={pk_db:.1f}dBFS, mean RMS={rms_db:.1f}dBFS")
    print(f"Audit MP3: {audit_mp3}")


if __name__ == "__main__":
    main()
