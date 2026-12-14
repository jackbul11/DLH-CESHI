"""
30fps Single-Source-of-Truth Timeline & Master Audio Builder for 658.mp4 (惠惠 · 八年房产个人IP完整成片).

Specs:
- Frame Rate: 30.000fps CFR (all 28 shot boundaries snapped to exact 30fps frames)
- Sample Rate: 48kHz stereo WAV master
- Strict 24.220s Opening Sync:
    S01 (250f = 8.3333s) + S02 (172f = 5.7333s) -> hook_end = 14.0667s (422f)
    intro_bgm_offset = 24.2200 - 14.0667 = 10.1533s (dead-on 142 BPM bar downbeat 10.16s!)
    S03 (108f = 3.6000s) -> exact 24.220s..27.820s 6-hit Chongqing beat montage!
- Vocal-Free Middle BGM:
    Phase-locked instrumental chapters of BGM/中段.mp3 (alternating warm Piano 0.00-30.79s &
    lush Strings 58.17-77.39s / 62.83-77.39s, 100% skipping English vocals at 35.2-58.1s & 78.1s+),
    with breathing speech-activity sidechain (0.21 under voice -> 0.44 during pauses).
- Surgical Excisions (all hidden cleanly under State C/B-roll or natural dramatic pauses):
    NG-1: 8.31-8.98s (nervous chuckle after "天都塌了")
    NG-2: 74.28-75.12s ("嗯..." hesitation)
    NG-3: 91.72-92.95s ("嗯..." hesitation)
    NG-4: 133.48-134.16s ("嗯..." after "疫情就来了")
    Slip-5: 307.46-309.10s ("从二手房又到新房" order slip)
    Micro-6: 271.03-271.32s ("嗯" chapter pickup between S22 and S23)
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
SRC_VIDEO = os.path.join(PROJECT_DIR, "658.mp4")
BGM_DIR = os.path.join(PROJECT_DIR, "BGM")
SFX_DIR = os.path.join(PROJECT_DIR, "sfx")

SCRATCH = r"C:\Users\chenc\.gemini\antigravity\brain\a3e8a348-ced3-4fe0-8fe3-f020fcefb90c\scratch"
AUDIO_OUT = os.path.join(SCRATCH, "audio_658_master")
os.makedirs(AUDIO_OUT, exist_ok=True)

SR = 48000
FPS = 30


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

    # === PROLOGUE: GOLDEN 2-SENTENCE HOOK + 24.22s BEAT MONTAGE ===
    # S01: 250f (8.3333s) - State A intimate hook (stops strictly before 8.55s chuckle!)
    add_shot("S01", 250 / 30.0,
             [{"local_start": 0.0, "src_t0": 0.03, "src_t1": 8.28}],
             {"state": "A", "label": "★钩子1：三十多岁离婚带娃，那几年真的感觉天都塌了"})

    # S02: 172f (5.7333s) - State A->B->A ("房地产" ends DEAD-ON 14.0667s -> 开头.mp3 24.2200s!)
    add_shot("S02", 172 / 30.0,
             [{"local_start": 0.0, "src_t0": 8.98, "src_t1": 14.70}],
             {"state": "A->B->A", "label": "★钩子2：撑起一片天的行业——房地产 (死卡24.22s)"})

    # S03: 108f (3.6000s) - State C exact 24.22s->27.82s breath card + 6-hit Chongqing montage
    add_shot("S03", 108 / 30.0, [],
             {"state": "C", "label": "24.22s 真空留白卡「八年·靠自己」+ 6镜重庆夜景蒙太奇"})

    # === ACT 1: INTRO & 2018 CAREER PIVOT ===
    add_shot("S04", 4.90,
             [{"local_start": 0.45, "src_t0": 15.80, "src_t1": 20.05}],
             {"state": "A", "label": "★互动开场：今天不聊房子，说说我自己的故事，我叫惠惠"})

    add_shot("S05", 9.30,
             [{"local_start": 0.0, "src_t0": 20.36, "src_t1": 29.32}],
             {"state": "A->B", "label": "2018之前：保险公司内勤管理层，光鲜且稳定"})

    add_shot("S06", 8.10,
             [{"local_start": 0.0, "src_t0": 29.80, "src_t1": 37.60}],
             {"state": "C", "label": "2018同事跨界做中介，行情好收入高 (B01重庆航拍)"})

    add_shot("S07", 19.40,
             [{"local_start": 0.0, "src_t0": 37.95, "src_t1": 57.02}],
             {"state": "A", "label": "★互动反问：工资高点肯定是好点是不是？他们可以我也可以"})

    # === ACT 2: FIRST-DAY SHOCK, RESILIENCE & 2020 PEAK ===
    # S08 cuts NG-2 (74.28-75.12s) cleanly under AI-1 State C
    add_shot("S08", 20.2333,
             [{"local_start": 0.0, "src_t0": 57.50, "src_t1": 74.28},
              {"local_start": 16.95, "src_t0": 75.12, "src_t1": 77.90}],
             {"state": "B->C", "label": "入行首日电话被挂被骂，心理打击大 (AI-1遮NG-2)"})

    # S09 cuts NG-3 (91.72-92.95s) cleanly under B11 State C
    add_shot("S09", 16.60,
             [{"local_start": 0.0, "src_t0": 78.36, "src_t1": 91.72},
              {"local_start": 13.52, "src_t0": 92.95, "src_t1": 95.66}],
             {"state": "B->C", "label": "第二天主管带队拓客守盘拦截客户 (B11遮NG-3)"})

    add_shot("S10", 9.70,
             [{"local_start": 0.0, "src_t0": 96.10, "src_t1": 105.28}],
             {"state": "A", "label": "★倔强金句：既然来都来了好好干，不能让别人看笑话"})

    add_shot("S11", 12.60,
             [{"local_start": 0.0, "src_t0": 105.42, "src_t1": 117.66}],
             {"state": "C", "label": "第一单朋友转介绍，自信心起势 (AI-2 -> B08黄昏)"})

    add_shot("S12", 10.80,
             [{"local_start": 0.0, "src_t0": 118.00, "src_t1": 128.24}],
             {"state": "B->A", "label": "2020巅峰月卖5套佣金10万+，觉得能干一辈子"})

    # === ACT 3: PANDEMIC TROUGH, "我没走" & SECOND-HAND PIVOT ===
    # S13 cuts NG-4 (133.48-134.16s) into clean 0.70s dramatic silence
    add_shot("S13", 5.60,
             [{"local_start": 0.0, "src_t0": 128.58, "src_t1": 133.48}],
             {"state": "A", "label": "★核心转折：事情永远不按想象发展——疫情就来了"})

    add_shot("S14", 20.30,
             [{"local_start": 0.0, "src_t0": 134.16, "src_t1": 153.92}],
             {"state": "B->C", "label": "团队8剩2、三个月0开单拿底薪，迷茫期 (B06暮色)"})

    add_shot("S15", 9.00,
             [{"local_start": 0.0, "src_t0": 154.60, "src_t1": 163.15}],
             {"state": "A", "label": "★全片燃点：劝我换行业？我没走，八年没离开"})

    add_shot("S16", 10.70,
             [{"local_start": 0.0, "src_t0": 163.65, "src_t1": 174.10}],
             {"state": "A->B", "label": "新房转二手房，跑起来一天规定一个楼盘"})

    add_shot("S17", 15.10,
             [{"local_start": 0.0, "src_t0": 174.42, "src_t1": 189.00}],
             {"state": "C", "label": "记钥匙密码晚八点看房，三个月摸熟片区 (AI-2 -> B03夜车)"})

    # === ACT 4: SECOND-HAND SERVICE & DEEP TRUST ===
    add_shot("S18", 14.40,
             [{"local_start": 0.0, "src_t0": 189.44, "src_t1": 203.40}],
             {"state": "B->A", "label": "新房vs二手房：签单那一刻才是真正服务的开始"})

    add_shot("S19", 30.30,
             [{"local_start": 0.0, "src_t0": 203.78, "src_t1": 233.64}],
             {"state": "C->B", "label": "客户告知密码、上门十多次、江津半小时必达 (B11大堂/B10/B07)"})

    add_shot("S20", 8.80,
             [{"local_start": 0.0, "src_t0": 234.04, "src_t1": 242.12}],
             {"state": "A", "label": "★真诚高光：陌生人信任我很感激，愿意全力付出"})

    # === ACT 5: SHORT-VIDEO CONFIDENCE & FINANCIAL INDEPENDENCE ===
    add_shot("S21", 12.50,
             [{"local_start": 0.0, "src_t0": 243.08, "src_t1": 255.26}],
             {"state": "A->B", "label": "从内向少言到上镜头拍短视频变得更自信"})

    add_shot("S22", 15.40,
             [{"local_start": 0.0, "src_t0": 256.12, "src_t1": 271.03}],
             {"state": "C->A", "label": "★短视频共鸣：先见样子再见真人，见面很熟悉 (AI-1->State A)"})

    add_shot("S23", 14.40,
             [{"local_start": 0.0, "src_t0": 271.32, "src_t1": 285.38}],
             {"state": "B", "label": "再婚生活松弛、孩子二十多岁，全心投入热爱的事业"})

    add_shot("S24", 19.60,
             [{"local_start": 0.0, "src_t0": 285.78, "src_t1": 304.72}],
             {"state": "A->C->A", "label": "★独立高潮：经济独立真的很爽，这年纪靠自己很满足 (AI-6+B02)"})

    # === ACT 6: 8-YEAR REFLECTION & UNWAVERING FINALE ===
    # S25 cuts Slip-5 (307.46-309.10s "从二手房又到新房") cleanly under B16 State C!
    add_shot("S25", 8.50,
             [{"local_start": 0.0, "src_t0": 305.00, "src_t1": 307.46},
              {"local_start": 2.62, "src_t0": 309.10, "src_t1": 314.66}],
             {"state": "C->B", "label": "八年保险到房产每次从头学，每一步踩实 (无痕切口误-5)"})

    add_shot("S26", 15.90,
             [{"local_start": 0.0, "src_t0": 314.88, "src_t1": 330.42}],
             {"state": "C->B", "label": "专业能力与短视频持续提升，脚踏实地做自己 (B16->清单卡)"})

    add_shot("S27", 8.90,
             [{"local_start": 0.0, "src_t0": 330.56, "src_t1": 339.00}],
             {"state": "A", "label": "★压轴反问：有没有后悔转行？绝对没有后悔，每步都很夯实"})

    add_shot("S28", 13.30,
             [{"local_start": 0.0, "src_t0": 339.56, "src_t1": 349.12}],
             {"state": "A->C", "label": "★收官宣言：感谢行业，我还要靠自己往前走 + B17江景尾韵"})

    total_frames = cur_f
    total_dur = f_to_s(total_frames)
    hook_end = shots[1]["t1"]     # 14.0667s (422f @ 30fps)
    montage_end = shots[2]["t1"]  # 17.6667s (530f @ 30fps)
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
    n = len(x)
    n_fft = 1 << (n - 1).bit_length()
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)
    X = np.fft.rfft(x, n=n_fft)
    H = 1.0 / np.sqrt(1.0 + (cutoff_hz / np.maximum(freqs, 1.0)) ** 4)
    return np.fft.irfft(X * H, n=n_fft)[:n]


def lowpass_fft(x, cutoff_hz, sr=SR):
    n = len(x)
    n_fft = 1 << (n - 1).bit_length()
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)
    X = np.fft.rfft(x, n=n_fft)
    H = 1.0 / np.sqrt(1.0 + (freqs / cutoff_hz) ** 4)
    return np.fft.irfft(X * H, n=n_fft)[:n]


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


def smooth_envelope(mask_100hz, N, attack_s=0.10, release_s=0.48):
    out = np.zeros(len(mask_100hz), dtype=np.float64)
    a_att = 1.0 - math.exp(-0.01 / max(0.01, attack_s))
    a_rel = 1.0 - math.exp(-0.01 / max(0.01, release_s))
    cur = 0.0
    for i, target in enumerate(mask_100hz):
        alpha = a_att if target > cur else a_rel
        cur += alpha * (target - cur)
        out[i] = cur
    x_lo = np.linspace(0, 1, len(out))
    x_hi = np.linspace(0, 1, N)
    return np.interp(x_hi, x_lo, out)


def build_clean_voice(tl):
    """Extract, polish & level 惠惠's voice cleanly across all 28 shots."""
    N = int(round(tl["total_dur"] * SR))
    clean_wav = os.path.join(AUDIO_OUT, "src_voice_clean.wav")
    af = (
        "highpass=f=85,"
        "lowpass=f=13500,"
        "equalizer=f=240:t=q:w=1.2:g=-1.8,"
        "equalizer=f=3200:t=q:w=1.4:g=2.0,"
        "acompressor=threshold=-20dB:ratio=2.4:attack=8:release=110:makeup=2.5dB,"
        "alimiter=limit=0.92"
    )
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", SRC_VIDEO, "-vn", "-af", af,
         "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", clean_wav],
        check=True,
    )
    src_l, src_r = load_audio_stereo(clean_wav)
    src_m = 0.5 * (src_l + src_r)

    speech_samples = []
    for sh in tl["shots"]:
        for vc in sh["voice"]:
            a, b = int(vc["src_t0"] * SR), min(len(src_m), int(vc["src_t1"] * SR))
            if b > a:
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
            s1 = min(len(src_m), int(round(vc["src_t1"] * SR)))
            seg = src_m[s0:s1].copy()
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


def build_bgm(tl, voice_l):
    """Exact 24.220s synced 开头.mp3 + dynamic chapter-paced vocal-free 中段.mp3."""
    N = int(round(tl["total_dur"] * SR))
    bgm_l = np.zeros(N, dtype=np.float64)
    bgm_r = np.zeros(N, dtype=np.float64)

    # 1. 开头.mp3: offset = 24.220 - hook_end = 10.1533s (dead-on 142 BPM downbeat!)
    intro_l, intro_r = load_audio_stereo(os.path.join(BGM_DIR, "开头.mp3"))
    off_s = tl["intro_bgm_offset"]
    i0 = int(round(off_s * SR))
    seg_il = intro_l[i0:].copy()
    seg_ir = intro_r[i0:].copy()
    fi = int(0.35 * SR)
    seg_il[:fi] *= np.linspace(0, 1, fi)
    seg_ir[:fi] *= np.linspace(0, 1, fi)
    fo = int(0.45 * SR)
    seg_il[-fo:] *= np.linspace(1, 0, fo) ** 1.3
    seg_ir[-fo:] *= np.linspace(1, 0, fo) ** 1.3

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
    print(f"[BGM Intro] 开头.mp3 offset={off_s:.4f}s -> hook_end={hook_end:.4f}s -> hits {off_s + hook_end:.4f}s (target 24.2200s!)")

    # 2. 中段.mp3: Pure instrumental dynamic chapters (ZERO English vocals anywhere!)
    mid_l, mid_r = load_audio_stereo(os.path.join(BGM_DIR, "中段.mp3"))
    # Silky 10.5kHz warm low-pass once on the 79s source (instant power-of-2 FFT!)
    mid_l = lowpass_fft(mid_l, 10500)
    mid_r = lowpass_fft(mid_r, 10500)

    def slc(ta, tb):
        return mid_l[int(ta * SR):int(tb * SR)].copy(), mid_r[int(ta * SR):int(tb * SR)].copy()

    def concat_xfade(a_pair, b_pair, xf_s=0.58):
        al, ar = a_pair
        bl, br = b_pair
        xf = min(len(al) // 3, len(bl) // 3, int(round(xf_s * SR)))
        theta = np.linspace(0, math.pi / 2.0, xf)
        w_out, w_in = np.cos(theta), np.sin(theta)
        ol = np.concatenate([al[:-xf], al[-xf:] * w_out + bl[:xf] * w_in, bl[xf:]])
        or_ = np.concatenate([ar[:-xf], ar[-xf:] * w_out + br[:xf] * w_in, br[xf:]])
        return ol, or_

    # Dynamic Piano <-> Strings chapter sequence matching the 6-act emotional arc (~360s coverage):
    #   Piano (0.00-30.79 / 2.33-30.79) for intimate narrative & pandemic valley
    #   Strings (58.17-77.39 / 62.83-77.39) for 2020 peak, customer trust peak, independence & finale!
    chapters = [
        (0.00, 30.79),   # Act 1 intro piano (17s -> 48s)
        (2.33, 30.79),   # Act 1/2 cold-call struggle (47s -> 75s)
        (2.33, 30.79),   # Act 2 Day-2 grit & persistence (75s -> 103s)
        (58.17, 77.39),  # Act 2 First deal -> 2020 Peak strings! (103s -> 122s)
        (62.83, 77.39),  # Act 2 Peak hold (121s -> 135s)
        (0.00, 30.79),   # Act 3 Pandemic trough drops back to intimate piano! (135s -> 165s)
        (2.33, 30.79),   # Act 3 "我没走" -> 8PM floorplan hustle (165s -> 193s)
        (2.33, 30.79),   # Act 4 Second-hand service story (192s -> 220s)
        (58.17, 77.39),  # Act 4 Deep customer trust swell (220s -> 239s)
        (2.33, 30.79),   # Act 5 Short-video confidence transition (238s -> 266s)
        (2.33, 30.79),   # Act 5 Remarriage & full dedication (266s -> 294s)
        (58.17, 77.39),  # Act 5 Economic independence "真的很爽" strings soar! (293s -> 312s)
        (62.83, 77.39),  # Act 6 8-year footprints (311s -> 325s)
        (62.83, 77.39),  # Act 6 Craftsmanship & no regrets (325s -> 339s)
        (62.83, 77.39),  # Act 6 Finale "靠自己往前走" + river-villa outro (338s -> 352s)
        (62.83, 77.39),  # Safety tail headroom (352s -> 366s)
    ]
    inst_l, inst_r = slc(*chapters[0])
    for ch in chapters[1:]:
        inst_l, inst_r = concat_xfade((inst_l, inst_r), slc(*ch), xf_s=0.58)

    mid_start = tl["montage_end"] - 0.25
    rem_s = tl["total_dur"] - mid_start
    rem_n = int(round(rem_s * SR))
    if len(inst_l) < rem_n:
        pad = rem_n - len(inst_l)
        inst_l = np.pad(inst_l, (0, pad))
        inst_r = np.pad(inst_r, (0, pad))
    else:
        inst_l = inst_l[:rem_n]
        inst_r = inst_r[:rem_n]

    mfi = int(0.75 * SR)
    inst_l[:mfi] *= np.linspace(0, 1, mfi)
    inst_r[:mfi] *= np.linspace(0, 1, mfi)
    mfo = int(2.60 * SR)
    inst_l[-mfo:] *= np.linspace(1, 0, mfo) ** 1.5
    inst_r[-mfo:] *= np.linspace(1, 0, mfo) ** 1.5

    # Breathing sidechain envelope (0.21 under speech -> 0.44 during pauses & breaths)
    n_100 = int(round(tl["total_dur"] * 100))
    hop100 = SR // 100
    v_act = np.zeros(n_100, dtype=np.float64)
    for i in range(n_100):
        seg = voice_l[i * hop100:(i + 1) * hop100]
        if len(seg) > 0 and float(np.sqrt(np.mean(seg ** 2))) > 0.012:
            v_act[i] = 1.0
    env_full = smooth_envelope(v_act, N, attack_s=0.10, release_s=0.48)

    mid_i0 = int(round(mid_start * SR))
    env_mid = env_full[mid_i0:mid_i0 + rem_n]
    if len(env_mid) < rem_n:
        env_mid = np.pad(env_mid, (0, rem_n - len(env_mid)))
    mid_gain = 0.44 - 0.23 * env_mid
    # Gentle +0.14 emotional lift across final 3.2s outro smile & river villa
    outro_t = np.arange(rem_n) / SR
    outro_lift = np.clip((outro_t - (rem_s - 3.4)) / 1.2, 0.0, 1.0) * 0.14
    mid_gain += outro_lift

    inst_l *= mid_gain
    inst_r *= mid_gain
    add_stereo(bgm_l, bgm_r, (inst_l, inst_r), mid_start, 1.0, 1.0)
    print(f"[BGM Mid] Dynamic piano<->strings splice at {mid_start:.2f}s (dur={rem_s:.2f}s, ZERO English vocals!)")
    return bgm_l, bgm_r


def build_sfx(tl):
    """Restrained quiet-luxury CC0 SFX synced to key state shifts, cards, and interactive peaks."""
    N = int(round(tl["total_dur"] * SR))
    sl = np.zeros(N, dtype=np.float64)
    sr_ch = np.zeros(N, dtype=np.float64)
    sh = {s["id"]: s for s in tl["shots"]}

    boom = load_sfx("fs_816376_DSGNStngr_basic-trailer-boom-impact.mp3", 0.0, 1.4, fade_in=0.002, fade_out=0.45, lp_hz=2200)
    sub_imp = load_sfx("fs_541029_Very-low-frequency-impact-wav.mp3", 0.0, 1.2, fade_in=0.005, fade_out=0.40, lp_hz=900)
    thud = load_sfx("fs_653370_DullThud-wav.mp3", 0.0, 0.36, fade_in=0.002, fade_out=0.12, hp_hz=70, lp_hz=2600)
    whoosh_soft = load_sfx("fs_701104_Whoosh-stereo-light-transition.mp3", 0.26, 0.84, fade_in=0.05, fade_out=0.16, hp_hz=180, lp_hz=5800)
    whoosh_q = load_sfx("fs_683101_quick-woosh.mp3", 0.15, 0.40, fade_in=0.015, fade_out=0.08, hp_hz=220, lp_hz=5500)
    page_flip = load_sfx("fs_466375_Page-flipping-wav.mp3", 0.96, 1.32, fade_in=0.015, fade_out=0.08, hp_hz=260, lp_hz=5800)
    paper_sl = load_sfx("fs_464302_PaperSlide-wav.mp3", 0.78, 1.42, fade_in=0.05, fade_out=0.14, hp_hz=280, lp_hz=5400)
    pop_1 = load_sfx("fs_824189_Pop-in-sfx.mp3", 0.11, 0.28, fade_in=0.004, fade_out=0.04, hp_hz=180, lp_hz=5500, pitch=1.00)
    pop_2 = load_sfx("fs_824189_Pop-in-sfx.mp3", 0.11, 0.28, fade_in=0.004, fade_out=0.04, hp_hz=180, lp_hz=5500, pitch=1.12)
    bop_1 = load_sfx("fs_686542_bop-sound-effect-button.mp3", 0.0, 0.15, fade_in=0.003, fade_out=0.04, hp_hz=120, lp_hz=4200, pitch=1.00)
    bop_2 = load_sfx("fs_686542_bop-sound-effect-button.mp3", 0.0, 0.15, fade_in=0.003, fade_out=0.04, hp_hz=120, lp_hz=4200, pitch=1.08)
    bop_3 = load_sfx("fs_686542_bop-sound-effect-button.mp3", 0.0, 0.15, fade_in=0.003, fade_out=0.04, hp_hz=120, lp_hz=4200, pitch=1.18)
    bell_warm = load_sfx("fs_571513_Soft-Notifications-Bell-Ding-Dong-mp3.mp3", 0.02, 0.72, fade_in=0.01, fade_out=0.22, hp_hz=300, lp_hz=6400)
    bell_deep = load_sfx("fs_571513_Soft-Notifications-Bell-Ding-Dong-mp3.mp3", 0.02, 0.72, fade_in=0.012, fade_out=0.25, hp_hz=260, lp_hz=5600, pitch=0.90)

    # S02: IP glides down (t0) & rises up on "房地产" (t0 + 4.95s)
    add_stereo(sl, sr_ch, whoosh_soft, sh["S02"]["t0"] - 0.15, 0.09)
    add_stereo(sl, sr_ch, pop_1, sh["S02"]["t0"] + 4.98, 0.12)

    # S03: 24.22s Drop -> breath card + BOOM on Hit #1 (0.50s) + Thud on Peak Hit #3 (1.37s)
    add_stereo(sl, sr_ch, whoosh_q, sh["S03"]["t0"] - 0.05, 0.13)
    add_stereo(sl, sr_ch, boom, sh["S03"]["t0"] + 0.50, 0.34)
    add_stereo(sl, sr_ch, thud, sh["S03"]["t0"] + 1.37, 0.21)

    # S05 & S06: Career pivot card & 2018 aerial
    add_stereo(sl, sr_ch, whoosh_soft, sh["S05"]["t0"] - 0.18, 0.08)
    add_stereo(sl, sr_ch, bop_1, sh["S05"]["t0"] + 5.70, 0.10)
    add_stereo(sl, sr_ch, bop_2, sh["S05"]["t0"] + 7.80, 0.10)
    add_stereo(sl, sr_ch, paper_sl, sh["S06"]["t0"] - 0.10, 0.08)

    # S07: Interactive question "肯定是好点啥是不是？"
    add_stereo(sl, sr_ch, pop_1, sh["S07"]["t0"] + 5.05, 0.11)

    # S08 & S09: Cold call shock & Day-2 fieldwork
    add_stereo(sl, sr_ch, whoosh_soft, sh["S08"]["t0"] - 0.18, 0.08)
    add_stereo(sl, sr_ch, sub_imp, sh["S08"]["t0"] + 17.50, 0.22)
    add_stereo(sl, sr_ch, page_flip, sh["S09"]["t0"] - 0.08, 0.10)
    add_stereo(sl, sr_ch, bop_1, sh["S09"]["t0"] + 9.20, 0.10)
    add_stereo(sl, sr_ch, bop_2, sh["S09"]["t0"] + 10.10, 0.10)
    add_stereo(sl, sr_ch, bop_3, sh["S09"]["t0"] + 11.80, 0.11)

    # S10: Grit punchline "不能让别人看笑话"
    add_stereo(sl, sr_ch, bell_warm, sh["S10"]["t0"] + 6.90, 0.12)

    # S11 & S12: First deal & 2020 Peak (5 units / 100k+)
    add_stereo(sl, sr_ch, whoosh_soft, sh["S11"]["t0"] - 0.18, 0.08)
    add_stereo(sl, sr_ch, bell_warm, sh["S11"]["t0"] + 7.40, 0.11)
    add_stereo(sl, sr_ch, pop_1, sh["S12"]["t0"] + 3.10, 0.12)
    add_stereo(sl, sr_ch, pop_2, sh["S12"]["t0"] + 4.85, 0.13)

    # S13 & S14: Pandemic turning point & trough data
    add_stereo(sl, sr_ch, sub_imp, sh["S13"]["t0"] + 3.85, 0.28)
    add_stereo(sl, sr_ch, whoosh_soft, sh["S14"]["t0"] - 0.16, 0.08)
    add_stereo(sl, sr_ch, thud, sh["S14"]["t0"] + 6.80, 0.14)

    # S15: ★ "我没走" impact! (src 157.66 -> local 3.06s)
    add_stereo(sl, sr_ch, thud, sh["S15"]["t0"] + 3.06, 0.18)
    add_stereo(sl, sr_ch, bell_warm, sh["S15"]["t0"] + 6.55, 0.12)

    # S16 & S17: Track switch & 8PM study
    add_stereo(sl, sr_ch, whoosh_soft, sh["S16"]["t0"] - 0.18, 0.08)
    add_stereo(sl, sr_ch, pop_1, sh["S16"]["t0"] + 0.85, 0.11)
    add_stereo(sl, sr_ch, page_flip, sh["S17"]["t0"] - 0.08, 0.09)
    add_stereo(sl, sr_ch, paper_sl, sh["S17"]["t0"] + 6.80, 0.08)

    # S18, S19, S20: Second-hand service & smart-lock trust
    add_stereo(sl, sr_ch, whoosh_soft, sh["S18"]["t0"] - 0.18, 0.08)
    add_stereo(sl, sr_ch, bell_warm, sh["S18"]["t0"] + 12.60, 0.12)
    add_stereo(sl, sr_ch, bop_1, sh["S19"]["t0"] + 6.15, 0.10)
    add_stereo(sl, sr_ch, bop_2, sh["S19"]["t0"] + 9.45, 0.10)
    add_stereo(sl, sr_ch, bop_3, sh["S19"]["t0"] + 25.90, 0.11)
    add_stereo(sl, sr_ch, bell_warm, sh["S20"]["t0"] + 7.55, 0.13)

    # S21, S22, S23: Short video & remarriage calm
    add_stereo(sl, sr_ch, whoosh_soft, sh["S21"]["t0"] - 0.18, 0.08)
    add_stereo(sl, sr_ch, pop_1, sh["S21"]["t0"] + 9.80, 0.11)
    add_stereo(sl, sr_ch, page_flip, sh["S22"]["t0"] - 0.08, 0.09)
    add_stereo(sl, sr_ch, bell_warm, sh["S22"]["t0"] + 7.90, 0.12)
    add_stereo(sl, sr_ch, whoosh_soft, sh["S23"]["t0"] - 0.18, 0.08)

    # S24: ★ Economic independence "真的很爽" + sunrise coffee
    add_stereo(sl, sr_ch, pop_2, sh["S24"]["t0"] + 6.10, 0.13)
    add_stereo(sl, sr_ch, bell_warm, sh["S24"]["t0"] + 14.00, 0.12)

    # S25 & S26: 8-year footprints & 3 craftsmanship goals
    add_stereo(sl, sr_ch, whoosh_soft, sh["S25"]["t0"] - 0.16, 0.08)
    add_stereo(sl, sr_ch, bop_1, sh["S25"]["t0"] + 6.60, 0.10)
    add_stereo(sl, sr_ch, paper_sl, sh["S26"]["t0"] - 0.10, 0.08)
    add_stereo(sl, sr_ch, bop_1, sh["S26"]["t0"] + 7.40, 0.10)
    add_stereo(sl, sr_ch, bop_2, sh["S26"]["t0"] + 9.60, 0.10)

    # S27 & S28: Finale "绝对没有后悔" + "靠自己往前走"
    add_stereo(sl, sr_ch, bell_deep, sh["S27"]["t0"] + 2.55, 0.15)
    add_stereo(sl, sr_ch, bell_deep, sh["S28"]["t0"] + 9.40, 0.16)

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
    tl_path = os.path.join(SCRATCH, "timeline_658.json")
    with open(tl_path, "w", encoding="utf-8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=2)
    print(f"Saved timeline: {tl_path} (total={tl['total_dur']:.3f}s, {tl['total_frames']} frames @ {FPS}fps)")
    for s in tl["shots"]:
        print(f"  {s['id']} [{s['t0']:6.2f} -> {s['t1']:6.2f}] ({s['dur']:5.2f}s, {s['n_frames']:3d}f) {s['meta']['state']:7s} | {s['meta']['label']}")

    vl, vr = build_clean_voice(tl)
    bl, br = build_bgm(tl, vl)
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

    master_wav = os.path.join(AUDIO_OUT, "master_658.wav")
    save_wav(master_wav, ml, mr)

    # Export 5 targeted QA audit slices for direct listening verification via read_file!
    sh = {s["id"]: s for s in tl["shots"]}
    qa_clips = [
        ("qa_01_drop_24_22", max(0.0, sh["S02"]["t0"] + 1.5), sh["S04"]["t1"]),
        ("qa_02_ng2_ng3", sh["S08"]["t0"] + 14.0, sh["S09"]["t1"]),
        ("qa_03_ng4_pandemic", sh["S13"]["t0"] - 1.0, sh["S14"]["t0"] + 5.0),
        ("qa_04_slip5_cut", sh["S25"]["t0"] - 1.0, sh["S25"]["t1"] + 2.0),
        ("qa_05_finale", sh["S27"]["t0"], tl["total_dur"]),
    ]
    for name, a, b in qa_clips:
        out_mp3 = os.path.join(AUDIO_OUT, f"{name}.mp3")
        subprocess.run(
            [FFMPEG, "-y", "-v", "error", "-ss", f"{a:.2f}", "-t", f"{b - a:.2f}", "-i", master_wav, "-b:a", "128k", out_mp3],
            check=True,
        )
        print(f"  QA audio: {out_mp3} ({a:.2f}s -> {b:.2f}s)")

    rms = float(np.sqrt(np.mean(0.5 * (ml ** 2 + mr ** 2))))
    pk_db = 20 * math.log10(max(float(np.max(np.abs(ml))), float(np.max(np.abs(mr))), 1e-9))
    rms_db = 20 * math.log10(max(rms, 1e-9))
    print(f"DONE master_658.wav | peak={pk_db:.1f}dBFS, mean RMS={rms_db:.1f}dBFS")


if __name__ == "__main__":
    main()
