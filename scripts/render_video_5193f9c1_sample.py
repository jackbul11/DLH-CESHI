"""
60fps Quiet-Luxury Vertical IP Sample Renderer for 5193f9c14222c9222c4c94b874d030d9.mp4.

Palette: Custom 'mocha-gold' (静奢摩卡 · 暖棕香槟) + source-space top-backdrop red-panel suppression
         (100% skin-safe & lip-safe; strictly masks y_src < 0.225*ih above speaker's hair crown!).
Choreography: State A (intimate hook) -> State B (Chongqing misty skyline upper focal) ->
              State A (smiling reveal "房地产") -> State C (exact 24.220s vacuum breath card + 6-hit Chongqing montage).
Output: F:\天翼云盘下载\ai\5193f9c1_15s_样片.mp4 (1080x1920 @ 60fps CFR, bt709, AAC 256k 48kHz).
"""
import os
import sys
import json
import math
import time
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# Import reusable quiet-luxury compositor from skill engine
PROJECT_DIR = r"F:\天翼云盘下载\ai"
SKILL_SCRIPTS = os.path.join(PROJECT_DIR, ".agents", "skills", "luxury-ip-edit", "scripts")
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

import engine as eng

FFMPEG = eng.FFMPEG
W, H, FPS = eng.W, eng.H, eng.FPS
UPPER_BOX = eng.UPPER_BOX
LOWER_IP = eng.LOWER_IP
FONT_DISPLAY = os.path.join(PROJECT_DIR, "南西油墨宋.ttf")
FONT_SUB = eng.FONT_SUB

BROLL_DIR = os.path.join(PROJECT_DIR, "素材")
SCRATCH = r"C:\Users\chenc\.gemini\antigravity\brain\687f595c-8d34-474f-bf43-69dace9c815d\scratch"
MEZZ_VIDEO = os.path.join(SCRATCH, "mezz_5193_sample_cfr60.mp4")
TIMELINE_JSON = os.path.join(SCRATCH, "timeline_5193_sample.json")
MASTER_WAV = os.path.join(SCRATCH, "audio_5193_sample", "master_5193_sample.wav")
VIDEO_ONLY_MP4 = os.path.join(SCRATCH, "sample_5193_video_only.mp4")
FINAL_OUT = os.path.join(PROJECT_DIR, "5193f9c1_15s_样片.mp4")

PRESET = "mocha-gold"
PAL = eng.PALETTES[PRESET]

BROLL_FILES = {
    "B15": os.path.join(BROLL_DIR, "雾都夜画_山城叠影入天街灯火错落的星海浮在江雾里一城夜色淌成斑斓的梦航拍重庆_雾都夜色_朝天门来福士.mp4"),
    "B13": os.path.join(BROLL_DIR, "重庆朝天门夜景_重庆_重庆朝天门_重庆夜景_重庆朝天门夜景打卡地_山城 (1).mp4"),
    "B09": os.path.join(BROLL_DIR, "每个特大城市都有自己的地标建筑如果你来重庆必须要到这空中连廊打卡重庆来福士_重庆夜景.mp4"),
    "B03": os.path.join(BROLL_DIR, "夜景大桥素材.mp4"),
    "B04": os.path.join(BROLL_DIR, "当夜幕温柔降临珠江新城便开启了一场光的盛宴欢迎您亲临现场感受视觉的极致震撼珠江新城_广州_广州中轴线.mp4"),
}


# ============================================================
# WARM ESPRESSO TYPOGRAPHY HELPER (MATCHES MOCHA-GOLD SHADOW)
# ============================================================
def draw_mocha_text(img, xy, text, font, fill=(245, 241, 234, 255),
                    shadow_alpha=225, shadow_blur=10, shadow_off=(0, 5),
                    anchor_center=False, double_shadow=False):
    tw, th, bx, by = eng.text_bbox(text, font)
    x, y = xy
    if anchor_center:
        x = x - tw // 2
    x = int(x - bx)
    y = int(y - by)
    if shadow_alpha > 0 and shadow_blur > 0:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x + shadow_off[0], y + shadow_off[1]), text, font=font, fill=(14, 10, 7, shadow_alpha))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=shadow_blur)))
        if double_shadow:
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=max(2, shadow_blur // 3))))
    ImageDraw.Draw(img).text((x, y), text, font=font, fill=fill)


def make_mocha_subtitle(text, emphasis=False, y_pos=1595):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    font = eng.get_font(FONT_SUB, 56 if emphasis else 50)
    col = (*PAL["focal"], 255) if emphasis else (*PAL["ivory"], 255)
    draw_mocha_text(img, (W // 2, y_pos), text, font, fill=col,
                    shadow_alpha=240, shadow_blur=11, shadow_off=(0, 4), anchor_center=True, double_shadow=True)
    return eng.TightOverlay(img)


def make_upper_title(title, y=160, size=84, col=None):
    if col is None:
        col = PAL["focal"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = eng.get_font(FONT_DISPLAY, size)
    draw_mocha_text(im, (W // 2, y), title, f, fill=(*col, 255),
                    shadow_alpha=235, shadow_blur=14, shadow_off=(0, 6), anchor_center=True, double_shadow=True)
    return eng.TightOverlay(im)


def make_s02_broll_title():
    """Minimalist mocha-gold editorial badge at top of S02 Chongqing skyline window."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ux, uy, uw, uh, _ = UPPER_BOX
    grad = Image.new("RGBA", (uw, 270), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for row in range(270):
        a = int(190 * (1.0 - row / 270.0) ** 1.35)
        gd.line([(0, row), (uw, row)], fill=(*PAL["bg_dark"], a))
    im.alpha_composite(grad, (ux, uy))
    f1 = eng.get_font(FONT_SUB, 34)
    f2 = eng.get_font(FONT_DISPLAY, 66)
    draw_mocha_text(im, (W // 2, uy + 46), "TURNING POINT · 八年跨界", f1,
                    fill=(*PAL["accent"], 235), shadow_alpha=175, shadow_blur=8, anchor_center=True)
    draw_mocha_text(im, (W // 2, uy + 106), "撑起一片天", f2,
                    fill=(*PAL["ivory"], 255), shadow_alpha=225, shadow_blur=12, anchor_center=True, double_shadow=True)
    return eng.TightOverlay(im)


def make_s03_breath_card():
    """S03 24.22s silent vacuum breath title card in deep obsidian-espresso & champagne ivory."""
    im = Image.new("RGBA", (W, H), (*PAL["bg_dark"], 255))
    d = ImageDraw.Draw(im)
    # Subtle warm radial center glow
    bg_bgr = eng.make_bg_canvas(PRESET)
    bg_rgb = cv2.cvtColor(bg_bgr, cv2.COLOR_BGR2RGB)
    im = Image.fromarray(bg_rgb).convert("RGBA")
    d = ImageDraw.Draw(im)

    f_big = eng.get_font(FONT_DISPLAY, 108)
    f_sm = eng.get_font(FONT_SUB, 38)
    d.line([(W // 2 - 95, 765), (W // 2 + 95, 765)], fill=(*PAL["mid"], 195), width=2)
    draw_mocha_text(im, (W // 2, 830), "八年 · 靠自己", f_big, fill=(*PAL["ivory"], 255),
                    shadow_alpha=200, shadow_blur=14, anchor_center=True)
    draw_mocha_text(im, (W // 2, 998), "从 0 跨 界  ·  房 产 深 耕", f_sm, fill=(*PAL["focal"], 235),
                    shadow_alpha=135, shadow_blur=6, anchor_center=True)
    d.line([(W // 2 - 95, 1075), (W // 2 + 95, 1075)], fill=(*PAL["mid"], 195), width=2)
    return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)


# ============================================================
# CUSTOM MOCHA-GOLD GRADING (SKIN-SAFE + RED-PANEL SUPPRESSION + WARM B-ROLL)
# ============================================================
def _grade_broll_mocha_core(bgr, sat_scale=0.58, tint_strength=0.30):
    """Unified quiet-luxury mocha-gold B-roll LUT: tames garish neon blues/cyans into champagne-bronze harmony."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    # Extra taming on electric blue/cyan city neon so zero cold clashes with warm mocha-gold
    blue_m = np.clip((h - 82.0) / 14.0, 0.0, 1.0) * np.clip((136.0 - h) / 14.0, 0.0, 1.0)
    s = s * sat_scale * (1.0 - 0.45 * blue_m)
    # Gently pull cool greens toward muted olive-bronze
    grn_m = np.clip((h - 32.0) / 10.0, 0.0, 1.0) * np.clip((82.0 - h) / 10.0, 0.0, 1.0)
    h = np.clip(h - grn_m * 12.0, 0, 179)
    out = cv2.cvtColor(
        np.stack([h, np.clip(s, 0, 255), v], axis=2).astype(np.uint8),
        cv2.COLOR_HSV2BGR,
    ).astype(np.float32)

    luma = (0.114 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.299 * out[:, :, 2]) / 255.0
    tint_bgr = np.array(PAL["tint_bgr"], dtype=np.float32)
    w = (1.0 - np.clip(luma, 0.0, 1.0) ** 1.12) * tint_strength
    out = out * (1.0 - w[:, :, None]) + tint_bgr[None, None, :] * w[:, :, None]
    # Subtle warm champagne highlight polish
    hi_w = np.clip((luma - 0.55) / 0.45, 0.0, 1.0)
    out[:, :, 2] += hi_w * 7.0
    out[:, :, 1] += hi_w * 3.0
    out[:, :, 0] -= hi_w * 5.0
    n = np.clip(out / 255.0, 0.0, 1.0)
    n = n * 0.84 + (3 * n * n - 2 * n * n * n) * 0.16
    return np.clip(n * 255.0, 0, 255).astype(np.uint8)


_MOCHA_BROLL_LUTS = {}


def grade_broll_mocha(bgr, sat_scale=0.58, tint_strength=0.30):
    key = (round(sat_scale, 2), round(tint_strength, 2))
    if key not in _MOCHA_BROLL_LUTS:
        _MOCHA_BROLL_LUTS[key] = eng._build_3d_lut(lambda c: _grade_broll_mocha_core(c, sat_scale, tint_strength), bits=6)
    lut = _MOCHA_BROLL_LUTS[key]
    return lut[bgr[:, :, 0] >> 2, bgr[:, :, 1] >> 2, bgr[:, :, 2] >> 2]


class MochaBrollClip:
    """Pre-graded quiet-luxury mocha-gold B-roll reader."""
    def __init__(self, key, t_start, t_end, out_w=W, out_h=H, extra_crop=1.0, sat=0.58, tint=0.30):
        path = BROLL_FILES[key]
        cap = cv2.VideoCapture(path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        f0 = max(0, int(math.floor(t_start * fps)))
        f1 = int(math.ceil(t_end * fps)) + 4
        cap.set(cv2.CAP_PROP_POS_FRAMES, f0)
        frames = []
        target_ar = out_w / float(out_h)
        for _ in range(f1 - f0):
            ok, fr = cap.read()
            if not ok:
                break
            ih, iw = fr.shape[:2]
            if (iw / float(ih)) > target_ar:
                nw, nh = int(round(ih * target_ar / extra_crop)), int(round(ih / extra_crop))
            else:
                nw, nh = int(round(iw / extra_crop)), int(round(iw / target_ar / extra_crop))
            x0, y0 = max(0, (iw - nw) // 2), max(0, (ih - nh) // 2)
            crop = fr[y0:y0 + nh, x0:x0 + nw]
            resized = cv2.resize(crop, (out_w, out_h), interpolation=cv2.INTER_AREA if nw > out_w else cv2.INTER_LINEAR)
            frames.append(grade_broll_mocha(resized, sat_scale=sat, tint_strength=tint))
        cap.release()
        self.frames = frames
        self.fps = fps
        print(f"  [B-roll] {key} [{t_start:.1f}-{t_end:.1f}s] -> {len(frames)} frames ({out_w}x{out_h})")

    def get(self, local_t):
        if not self.frames:
            return eng.make_bg_canvas(PRESET)
        idx = max(0, min(len(self.frames) - 1, int(round(local_t * self.fps))))
        return self.frames[idx]


class MochaIPMezzanine(eng.MezzanineIP):
    """
    60fps CFR reader for 5193f9c1 with:
    1) Exact eye vertical anchor (eye_y_frac = 0.378)
    2) Source-space top-backdrop red-panel & white-glare suppression strictly in y_src < 0.225*ih
       (hair crown starts at 0.265*ih, so face/skin/lips are 100.0% mathematically untouched!)
    3) Skin-safe quiet-luxury mocha-gold 3D LUT with gentle warm plaster balance on cool office wall.
    """
    def __init__(self, path, eye_y_frac=0.378):
        super().__init__(path, eye_y_frac=eye_y_frac, preset=PRESET)
        self._top_wy = None
        self._clean_idx = -1
        self._clean_frame = None
        self._ip_lut = eng._build_3d_lut(self._grade_ip_mocha_warm, bits=6)

    @staticmethod
    def _grade_ip_mocha_warm(bgr):
        """Enhanced mocha-gold IP LUT: natural luminous skin, refined warm plaster wall, rich espresso blacks."""
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
        # Gently tame cold office greens/blues (plant & stray cool cast) without touching skin/camel/lips
        cm = np.clip((h - 34.0) / 12.0, 0.0, 1.0) * np.clip((138.0 - h) / 14.0, 0.0, 1.0) * np.clip((s - 18.0) / 25.0, 0.0, 1.0)
        s = s * (1.0 - 0.38 * cm)
        v = v * (1.0 - 0.08 * cm)
        # Warm neutral bright office wall slightly (low saturation, high value -> quiet-luxury warm plaster!)
        wall_m = np.clip((28.0 - s) / 18.0, 0.0, 1.0) * np.clip((v - 135.0) / 55.0, 0.0, 1.0)
        v = v * (1.0 - 0.06 * wall_m)
        out = cv2.cvtColor(
            np.stack([np.clip(h, 0, 179), np.clip(s, 0, 255), np.clip(v, 0, 255)], axis=2).astype(np.uint8),
            cv2.COLOR_HSV2BGR,
        ).astype(np.float32)
        # Subtle warm ivory tint on bright neutral wall only
        out[:, :, 2] += wall_m * 5.0
        out[:, :, 1] += wall_m * 1.5
        out[:, :, 0] -= wall_m * 6.5

        luma = (0.114 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.299 * out[:, :, 2]) / 255.0
        sh_w = np.clip((0.36 - luma) / 0.36, 0.0, 1.0) ** 1.6
        out[:, :, 0] -= sh_w * 4.5
        out[:, :, 1] += sh_w * 2.5
        out[:, :, 2] += sh_w * 7.5
        n = np.clip(out / 255.0, 0.0, 1.0)
        n = n * 0.91 + (3 * n * n - 2 * n * n * n) * 0.09
        return np.clip(n * 255.0, 0, 255).astype(np.uint8)

    def _suppress_top_red_backdrop(self, raw):
        """Suppress left red wall board & right red flowchart strictly above y=0.225*ih (hair starts at 0.265*ih)."""
        ih, iw = raw.shape[:2]
        y_cut = int(round(ih * 0.225))
        if self._top_wy is None or len(self._top_wy) != y_cut:
            y_full = int(round(ih * 0.195))
            wy = np.ones(y_cut, dtype=np.float32)
            ramp = np.linspace(0.0, 1.0, max(1, y_cut - y_full), dtype=np.float32)
            wy[y_full:] = 0.5 * (1.0 + np.cos(np.pi * ramp))
            self._top_wy = wy[:, None]

        out = raw.copy()
        strip = out[:y_cut]
        hsv = cv2.cvtColor(strip, cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

        # Smooth red/crimson mask strictly in top backdrop strip
        is_red = np.maximum(np.clip((15.0 - h) / 6.0, 0.0, 1.0), np.clip((h - 158.0) / 8.0, 0.0, 1.0))
        red_m = is_red * np.clip((s - 32.0) / 40.0, 0.0, 1.0) * self._top_wy
        # Transform garish crimson wall board into restrained muted dark walnut-taupe
        h = h * (1.0 - red_m) + 16.0 * red_m
        s = s * (1.0 - 0.84 * red_m)
        v = v * (1.0 - 0.52 * red_m)

        # Also gently calm bright white glare on right glass flowchart panel inside top strip
        glare_m = np.clip((v - 165.0) / 55.0, 0.0, 1.0) * np.clip((45.0 - s) / 25.0, 0.0, 1.0) * self._top_wy
        v = v * (1.0 - 0.22 * glare_m)

        out[:y_cut] = cv2.cvtColor(
            np.stack([np.clip(h, 0, 179), np.clip(s, 0, 255), np.clip(v, 0, 255)], axis=2).astype(np.uint8),
            cv2.COLOR_HSV2BGR,
        )
        return out

    def crop_ip(self, src_t, zoom=1.26, y_eye_target=0.350, out_w=W, out_h=H):
        raw = self.get_frame(src_t)
        if self._clean_idx != self.cur_idx or self._clean_frame is None:
            self._clean_frame = self._suppress_top_red_backdrop(raw)
            self._clean_idx = self.cur_idx
        clean = self._clean_frame
        ih, iw = clean.shape[:2]
        target_ar = out_w / float(out_h)
        if (iw / ih) >= target_ar:
            base_h, base_w = ih, ih * target_ar
        else:
            base_w, base_h = iw, iw / target_ar
        cw, ch = base_w / zoom, base_h / zoom
        y0 = max(0.0, min(ih - ch, self.eye_y_frac * ih - y_eye_target * ch))
        x0 = max(0.0, min(iw - cw, (iw - cw) * 0.5))
        sx, sy = out_w / cw, out_h / ch
        M = np.array([[sx, 0.0, -x0 * sx], [0.0, sy, -y0 * sy]], dtype=np.float32)
        cropped = cv2.warpAffine(clean, M, (out_w, out_h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return self._ip_lut[cropped[:, :, 0] >> 2, cropped[:, :, 1] >> 2, cropped[:, :, 2] >> 2]


def render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std,
                       upper_bgr=None, upper_rgba=None, zoom_a=1.26, zoom_b=1.28, ip_alpha=1.0):
    e = eng.ease_in_out_cubic(p_down)
    if e <= 0.001:
        frame = mezz.crop_ip(src_t, zoom=zoom_a, y_eye_target=0.350, out_w=W, out_h=H)
        return eng.apply_scrim(frame, scrim_std)

    canvas = bg_canvas.copy()
    ux, uy, uw, uh, ur = UPPER_BOX
    dy_u = int(round(-36.0 * (1.0 - e)))
    if upper_bgr is not None:
        eng.paste_rounded_card(canvas, upper_bgr, ux, uy + dy_u, uw, uh, radius=ur,
                               border_col=PAL["mid"], border_alpha=0.58, shadow=True, card_alpha=e)
    if upper_rgba is not None:
        canvas = eng.alpha_blend_rgba(canvas, upper_rgba, alpha_mult=e, dy=dy_u)

    if ip_alpha > 0.002:
        ix = eng.lerp(0.0, LOWER_IP[0], e)
        iy = eng.lerp(0.0, LOWER_IP[1], e)
        iw = eng.lerp(float(W), float(LOWER_IP[2]), e)
        ih = eng.lerp(float(H), float(LOWER_IP[3]), e)
        ir = eng.lerp(0.0, float(LOWER_IP[4]), e)
        ip_img = mezz.crop_ip(src_t, zoom=eng.lerp(zoom_a, zoom_b, e), y_eye_target=eng.lerp(0.350, 0.38, e),
                              out_w=max(64, int(round(iw))), out_h=max(64, int(round(ih))))
        eng.paste_rounded_card(canvas, ip_img, ix, iy, iw, ih, radius=ir,
                               border_col=PAL["accent"] if e > 0.15 else None,
                               border_alpha=0.42 * e, shadow=(e > 0.12), card_alpha=ip_alpha)
        if e < 0.08:
            canvas = eng.apply_scrim(canvas, scrim_std)
    return canvas


def main():
    t0_all = time.time()
    with open(TIMELINE_JSON, encoding="utf-8") as f:
        tl = json.load(f)

    bg_canvas = eng.make_bg_canvas(PRESET)
    # Velvety top obsidian-espresso scrim melts remaining wall frame edges into quiet-luxury studio depth
    scrim_std = eng.make_vertical_scrim(top_h=480, top_a=0.72, bot_h=470, bot_a=0.54, preset=PRESET)

    print("=== 1. Preloading Chongqing nocturnal mocha-gold B-roll clips ===")
    ux, uy, uw, uh, _ = UPPER_BOX
    brolls = {
        "S02_B15": MochaBrollClip("B15", 5.5, 11.0, out_w=uw, out_h=uh, extra_crop=1.04, sat=0.58, tint=0.30),
        "M1_B15":  MochaBrollClip("B15", 11.4, 12.2, out_w=W,  out_h=H,  extra_crop=1.04, sat=0.58, tint=0.30),
        "M2_B13":  MochaBrollClip("B13", 2.8, 3.6,  out_w=W,  out_h=H,  extra_crop=1.02, sat=0.58, tint=0.30),
        "M3_B09":  MochaBrollClip("B09", 4.5, 5.3,  out_w=W,  out_h=H,  extra_crop=1.04, sat=0.58, tint=0.30),
        "M4_B03":  MochaBrollClip("B03", 5.5, 6.3,  out_w=W,  out_h=H,  extra_crop=1.04, sat=0.62, tint=0.26),
        "M5_B04":  MochaBrollClip("B04", 1.8, 2.6,  out_w=W,  out_h=H,  extra_crop=1.04, sat=0.56, tint=0.32),
        "M6_B13":  MochaBrollClip("B13", 8.5, 10.0, out_w=W,  out_h=H,  extra_crop=1.02, sat=0.58, tint=0.30),
    }

    print("=== 2. Pre-rendering typography & editorial overlays ===")
    ov = {
        "s01_title":   make_upper_title("天都塌了", y=225, size=84, col=PAL["focal"]),
        "s02_broll_t": make_s02_broll_title(),
        "s02_title":   make_upper_title("房地产", y=220, size=94, col=PAL["focal"]),
        "s03_breath":  make_s03_breath_card(),
    }

    sub_specs = [
        ("S01", 0.02, 1.38, "三十多岁离婚", False, 1595),
        ("S01", 1.74, 4.52, "一个人带着十多岁的娃儿", False, 1595),
        ("S01", 4.92, 5.65, "那几年", False, 1595),
        ("S01", 5.92, 8.26, "真的感觉天都塌了", True, 1595),
        ("S02", 0.04, 0.90, "但是没想到", False, 1640),
        ("S02", 1.18, 2.94, "后来撑起我一片天的", False, 1640),
        ("S02", 3.00, 4.94, "是我原本啥都不懂的行业", False, 1640),
        ("S02", 5.08, 5.75, "房地产", True, 1595),
    ]
    subs_by_shot = {}
    for sid, t0, t1, txt, emp, yp in sub_specs:
        subs_by_shot.setdefault(sid, []).append((t0, t1, make_mocha_subtitle(txt, emphasis=emp, y_pos=yp)))

    def apply_shot_sub(frame, sid, lt):
        for t0, t1, rgba in subs_by_shot.get(sid, []):
            if t0 <= lt <= t1:
                a_in = eng.clamp01((lt - t0) / 0.10)
                a_out = eng.clamp01((t1 - lt) / 0.10)
                return eng.alpha_blend_rgba(frame, rgba, alpha_mult=min(a_in, a_out))
        return frame

    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS),
        "-i", "-",
        "-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "17",
        "-b:v", "16M", "-maxrate", "24M", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-r", str(FPS), "-fps_mode", "cfr",
        VIDEO_ONLY_MP4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    mezz = MochaIPMezzanine(MEZZ_VIDEO, eye_y_frac=0.378)

    print(f"=== 3. Rendering {tl['total_frames']} frames ({tl['total_dur']:.2f}s @ 60fps) via GPU NVENC ===")
    written = 0

    for shot in tl["shots"]:
        sid = shot["id"]
        n_f = shot["n_frames"]
        dur = shot["dur"]
        t_sh = time.time()

        for f_i in range(n_f):
            lt = f_i / float(FPS)
            frac = lt / max(dur, 1e-6)

            # S01: State A — Intimate emotional hook
            if sid == "S01":
                # Keep source strictly before 8.55s chuckle (gentle hold over final 0.08s breath!)
                src_t = 0.03 + lt if lt <= 8.28 else 8.31 + (lt - 8.28) * 0.45
                z = eng.lerp(1.25, 1.29, frac)
                frame = render_vertical_ip(mezz, src_t, p_down=0.0, bg_canvas=bg_canvas, scrim_std=scrim_std, zoom_a=z)
                if 7.15 <= lt <= 8.32:
                    a = min(eng.ease_out_cubic((lt - 7.15) / 0.24), eng.clamp01((8.32 - lt) / 0.18))
                    dy = int(round(12.0 * (1.0 - eng.ease_out_cubic((lt - 7.15) / 0.24))))
                    frame = eng.alpha_blend_rgba(frame, ov["s01_title"], alpha_mult=a, dy=dy)
                if lt < 0.28:
                    k = eng.ease_out_cubic(lt / 0.28)
                    frame = cv2.addWeighted(frame, k, bg_canvas, 1.0 - k, 0)

            # S02: State A -> B (Chongqing misty night skyline) -> State A (smiling reveal "房地产"!)
            elif sid == "S02":
                src_t = 8.98 + lt
                if lt < 4.66:
                    p_down = eng.clamp01(lt / 0.45)
                else:
                    p_down = 1.0 - eng.clamp01((lt - 4.66) / 0.42)
                b_raw = brolls["S02_B15"].get(min(lt, 5.2))
                b_win = eng.ken_burns_frame(b_raw, uw, uh, zoom=eng.lerp(1.00, 1.07, eng.clamp01(lt / 5.0)))
                z_a = eng.lerp(1.29, 1.26, eng.clamp01(lt / 0.5)) if lt < 4.66 else eng.lerp(1.26, 1.30, eng.clamp01((lt - 4.66) / 1.1))
                frame = render_vertical_ip(
                    mezz, src_t, p_down=p_down, bg_canvas=bg_canvas, scrim_std=scrim_std,
                    upper_bgr=b_win, upper_rgba=ov["s02_broll_t"], zoom_a=z_a, zoom_b=1.28,
                )
                if lt >= 5.04:
                    a = eng.ease_out_cubic((lt - 5.04) / 0.20)
                    dy = int(round(14.0 * (1.0 - a)))
                    frame = eng.alpha_blend_rgba(frame, ov["s02_title"], alpha_mult=a, dy=dy)

            # S03: State C — Exact 24.22s vacuum breath card + 6-hit nocturnal mocha-gold Chongqing montage!
            elif sid == "S03":
                if lt < 0.51:
                    k = lt / 0.51
                    frame = eng.ken_burns_frame(ov["s03_breath"], W, H, zoom=eng.lerp(0.98, 1.04, k))
                else:
                    cuts = [
                        (0.51, 0.94, "M1_B15", True),
                        (0.94, 1.36, "M2_B13", False),
                        (1.36, 1.78, "M3_B09", True),
                        (1.78, 2.21, "M4_B03", False),
                        (2.21, 2.63, "M5_B04", False),
                        (2.63, 3.61, "M6_B13", False),
                    ]
                    frame = bg_canvas.copy()
                    for ca, cb, bkey, has_flash in cuts:
                        if ca <= lt < cb:
                            ct = lt - ca
                            cd = cb - ca
                            raw_b = brolls[bkey].get(ct)
                            z_hit = 1.01 + 0.085 * math.exp(-ct * 11.0)
                            if bkey == "M6_B13":
                                z_hit = eng.lerp(1.06, 1.00, ct / cd)
                            frame = eng.ken_burns_frame(raw_b, W, H, zoom=z_hit)
                            if has_flash and ct < 0.06:
                                fa = 0.24 * (1.0 - ct / 0.06)
                                # Warm champagne-ivory BGR flash matching mocha-gold!
                                flash_col = np.full_like(frame, (195, 220, 238))
                                frame = cv2.addWeighted(frame, 1.0 - fa, flash_col, fa, 0)
                            if bkey == "M6_B13" and ct > cd - 0.45:
                                bf = eng.clamp01((ct - (cd - 0.45)) / 0.45)
                                frame = cv2.GaussianBlur(frame, (0, 0), sigmaX=1.0 + 7.5 * bf)
                                frame = cv2.addWeighted(frame, 1.0 - 0.85 * bf, bg_canvas, 0.85 * bf, 0)
                            break

            frame = apply_shot_sub(frame, sid, lt)
            proc.stdin.write(frame.tobytes())
            written += 1

        print(f"  Rendered {sid} ({n_f:3d}f, {dur:4.2f}s) in {time.time() - t_sh:.1f}s", flush=True)

    mezz.close()
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    if rc != 0:
        print("NVENC ERROR:", err[-2000:])
        raise RuntimeError(f"FFmpeg encode failed with code {rc}")
    print(f"=== Video stream complete: {written} frames in {time.time() - t0_all:.1f}s ===")

    print(f"=== 4. Muxing final sample -> {FINAL_OUT} ===")
    eng.mux_master(VIDEO_ONLY_MP4, MASTER_WAV, FINAL_OUT)
    sz_mb = os.path.getsize(FINAL_OUT) / (1024 * 1024)
    print(f"SUCCESS! Final 15s sample saved: {FINAL_OUT} ({sz_mb:.2f} MB, elapsed {time.time() - t0_all:.1f}s)")


if __name__ == "__main__":
    main()
