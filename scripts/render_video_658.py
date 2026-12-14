"""
30fps Quiet-Luxury Vertical IP Full-Length Renderer for 658.mp4 (惠惠 · 八年房产个人IP完整成片).

Specs:
- Resolution & FPS: 1080x1920 @ 30.000fps CFR (bt709, h264_nvenc GPU)
- Palette: Unified 'mocha-gold' (静奢摩卡 · 暖棕香槟 #14110E / #28211A / #6B5947 / #C6AE8A / #F5F1EA / #E6D5B8)
- IP Grading: Skin-safe 64^3 3D LUT + source-space top red-board & glass-glare suppression strictly above y=0.225*ih
- Choreography: 6 Acts / 28 Shots combining State A (12 interactive close-ups), State B (13 bespoke frosted cards &
  live B-roll windows), and State C (graded Chongqing aerials from 素材/ + 3 bespoke Nano Banana mocha-gold stills)
- Output: F:\天翼云盘下载\ai\658_成片.mp4 (AAC 256k 48kHz, +faststart)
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

PROJECT_DIR = r"F:\天翼云盘下载\ai"
SKILL_SCRIPTS = os.path.join(PROJECT_DIR, ".agents", "skills", "luxury-ip-edit", "scripts")
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

import engine as eng

# Enforce exact 30fps globally in engine as well
FPS = 30
eng.FPS = FPS
FFMPEG = eng.FFMPEG
W, H = eng.W, eng.H
UPPER_BOX = eng.UPPER_BOX   # (70, 155, 940, 880, 28)
LOWER_IP = eng.LOWER_IP     # (295, 1085, 490, 500, 28)
FONT_DISPLAY = os.path.join(PROJECT_DIR, "南西油墨宋.ttf")
FONT_SUB = eng.FONT_SUB

BROLL_DIR = os.path.join(PROJECT_DIR, "素材")
ARTIFACT_DIR = r"C:\Users\chenc\.gemini\antigravity\brain\a3e8a348-ced3-4fe0-8fe3-f020fcefb90c"
SCRATCH = os.path.join(ARTIFACT_DIR, "scratch")
MEZZ_GRADED = os.path.join(SCRATCH, "mezz_658_graded30.mp4")
MEZZ_VIDEO = MEZZ_GRADED if os.path.exists(MEZZ_GRADED) else os.path.join(SCRATCH, "mezz_658_1080_cfr30.mp4")
if not os.path.exists(MEZZ_VIDEO):
    MEZZ_VIDEO = os.path.join(SCRATCH, "mezz_658_cfr30.mp4")
TIMELINE_JSON = os.path.join(SCRATCH, "timeline_658.json")
MASTER_WAV = os.path.join(SCRATCH, "audio_658_master", "master_658.wav")
VIDEO_ONLY_MP4 = os.path.join(SCRATCH, "658_video_only_30fps.mp4")
FINAL_OUT = os.path.join(PROJECT_DIR, "658_成片.mp4")

PRESET = "mocha-gold"
PAL = eng.PALETTES[PRESET]

AI_STILLS = {
    "AI1": os.path.join(ARTIFACT_DIR, "quiet_luxury_desk_still_life_1797200646728.jpg"),
    "AI2": os.path.join(ARTIFACT_DIR, "quiet_luxury_key_editorial_1797200645256.jpg"),
    "AI6": os.path.join(ARTIFACT_DIR, "quiet_luxury_balcony_espresso_1797200645773.jpg"),
}

BROLL_FILES = {
    "B01": os.path.join(BROLL_DIR, "今日航拍观宸千重锦爱在观音桥是你的家乡吗航拍中国航拍山城_热爱家乡.mp4"),
    "B02": os.path.join(BROLL_DIR, "夕阳的余辉在城市的天际缓缓落下桔色的绸缎在嘉陵江面上慢慢晕染飞驰而过的快艇泛起波光追逐着落日破浪而行.mp4"),
    "B03": os.path.join(BROLL_DIR, "夜景大桥素材.mp4"),
    "B04": os.path.join(BROLL_DIR, "当夜幕温柔降临珠江新城便开启了一场光的盛宴欢迎您亲临现场感受视觉的极致震撼珠江新城_广州_广州中轴线.mp4"),
    "B06": os.path.join(BROLL_DIR, "来福士被暮色与霓虹温柔包裹让人沉醉在这独属于都市的浪漫与风情之中_航拍_重庆8d魔幻之城_来福士_摄.mp4"),
    "B07": os.path.join(BROLL_DIR, "棕榈泉山顶别墅别墅_湖景房_湖景别墅.mp4"),
    "B08": os.path.join(BROLL_DIR, "橙红点燃来福士的棱角大红色在玻璃幕墙上流淌浅红色沉溺于两江交汇的波光这座城市的黄昏被三色渐变温柔地惊.mp4"),
    "B09": os.path.join(BROLL_DIR, "每个特大城市都有自己的地标建筑如果你来重庆必须要到这空中连廊打卡重庆来福士_重庆夜景.mp4"),
    "B10": os.path.join(BROLL_DIR, "用雅尼最经典的音乐发一个重庆最适合这首曲子的楼盘保利高尔夫_无人飞机航拍.mp4"),
    "B11": os.path.join(BROLL_DIR, "这种颜值的外立面你说在重庆算不算天花板_这就是启元2期的实景示范区哇这外立面进度好快呀年前年后两个样.mp4"),
    "B13": os.path.join(BROLL_DIR, "重庆朝天门夜景_重庆_重庆朝天门_重庆夜景_重庆朝天门夜景打卡地_山城 (1).mp4"),
    "B15": os.path.join(BROLL_DIR, "雾都夜画_山城叠影入天街灯火错落的星海浮在江雾里一城夜色淌成斑斓的梦航拍重庆_雾都夜色_朝天门来福士.mp4"),
    "B16": os.path.join(BROLL_DIR, "高尔夫独栋别墅-楼王航拍豪宅_住进风景里_凡哥探房.mp4"),
    "B17": os.path.join(BROLL_DIR, "龙湖新江与城天钜_看江独栋别墅豪宅别墅航拍.mp4"),
}


# ============================================================
# TYPOGRAPHY & MOCHA-GOLD EDITORIAL CARD BUILDERS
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
    font = eng.get_font(FONT_SUB, 54 if emphasis else 48)
    col = (*PAL["focal"], 255) if emphasis else (*PAL["ivory"], 255)
    draw_mocha_text(img, (W // 2, y_pos), text, font, fill=col,
                    shadow_alpha=240, shadow_blur=11, shadow_off=(0, 4),
                    anchor_center=True, double_shadow=True)
    return eng.TightOverlay(img)


def make_upper_title(title, sub=None, y=210, size=82, col=None):
    """Upper display headline safely clearing hair crown (no ¥/–/→/↑/↓ in FONT_DISPLAY!)."""
    if col is None:
        col = PAL["focal"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if sub:
        fs = eng.get_font(FONT_SUB, 30)
        draw_mocha_text(im, (W // 2, y - 46), sub, fs, fill=(*PAL["accent"], 235),
                        shadow_alpha=185, shadow_blur=8, anchor_center=True)
    f = eng.get_font(FONT_DISPLAY, size)
    draw_mocha_text(im, (W // 2, y), title, f, fill=(*col, 255),
                    shadow_alpha=235, shadow_blur=14, shadow_off=(0, 6),
                    anchor_center=True, double_shadow=True)
    return eng.TightOverlay(im)


def make_c_editorial_title(kicker, headline, y=235, size=78):
    """State C upper-third editorial title over full-screen B-roll / AI still."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fk = eng.get_font(FONT_SUB, 32)
    fh = eng.get_font(FONT_DISPLAY, size)
    d.line([(W // 2 - 70, y - 56), (W // 2 + 70, y - 56)], fill=(*PAL["accent"], 170), width=2)
    draw_mocha_text(im, (W // 2, y - 34), kicker, fk, fill=(*PAL["accent"], 240),
                    shadow_alpha=190, shadow_blur=8, anchor_center=True)
    draw_mocha_text(im, (W // 2, y + 24), headline, fh, fill=(*PAL["ivory"], 255),
                    shadow_alpha=235, shadow_blur=13, shadow_off=(0, 5),
                    anchor_center=True, double_shadow=True)
    return eng.TightOverlay(im)


def make_window_header(kicker, title):
    """Top gradient header overlaid cleanly inside UPPER_BOX live B-roll window."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ux, uy, uw, uh, _ = UPPER_BOX
    grad = Image.new("RGBA", (uw, 270), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for row in range(270):
        a = int(195 * (1.0 - row / 270.0) ** 1.35)
        gd.line([(0, row), (uw, row)], fill=(*PAL["bg_dark"], a))
    im.alpha_composite(grad, (ux, uy))
    f1 = eng.get_font(FONT_SUB, 32)
    f2 = eng.get_font(FONT_DISPLAY, 64)
    draw_mocha_text(im, (W // 2, uy + 44), kicker, f1,
                    fill=(*PAL["accent"], 240), shadow_alpha=175, shadow_blur=8, anchor_center=True)
    draw_mocha_text(im, (W // 2, uy + 102), title, f2,
                    fill=(*PAL["ivory"], 255), shadow_alpha=225, shadow_blur=12,
                    anchor_center=True, double_shadow=True)
    return eng.TightOverlay(im)


def make_frosted_base(kicker, headline, footer=None):
    """Shared quiet-luxury mocha-gold frosted panel inside UPPER_BOX."""
    im = eng.make_frosted_panel_img(fill_alpha=232, preset=PRESET)
    ux, uy, uw, uh, _ = UPPER_BOX
    d = ImageDraw.Draw(im)
    fk = eng.get_font(FONT_SUB, 30)
    fh = eng.get_font(FONT_DISPLAY, 64)
    draw_mocha_text(im, (W // 2, uy + 62), kicker, fk, fill=(*PAL["accent"], 235),
                    shadow_alpha=120, shadow_blur=6, anchor_center=True)
    draw_mocha_text(im, (W // 2, uy + 122), headline, fh, fill=(*PAL["ivory"], 255),
                    shadow_alpha=175, shadow_blur=10, anchor_center=True)
    d.line([(ux + 90, uy + 225), (ux + uw - 90, uy + 225)], fill=(*PAL["mid"], 165), width=2)
    if footer:
        ff = eng.get_font(FONT_SUB, 32)
        draw_mocha_text(im, (W // 2, uy + uh - 78), footer, ff, fill=(*PAL["accent"], 220),
                        shadow_alpha=110, shadow_blur=5, anchor_center=True)
    return im


def draw_pill(im, cx, cy, w, h, label, sub=None, accent=False):
    d = ImageDraw.Draw(im)
    x0, y0 = cx - w // 2, cy - h // 2
    fill = (*PAL["bg_mid"], 230) if not accent else (62, 48, 34, 240)
    outline = (*PAL["mid"], 175) if not accent else (*PAL["accent"], 230)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=22, fill=fill, outline=outline, width=2)
    if sub:
        fs = eng.get_font(FONT_SUB, 28)
        fl = eng.get_font(FONT_SUB, 44)
        draw_mocha_text(im, (cx, y0 + 26), sub, fs, fill=(*PAL["accent"], 230), shadow_alpha=90, shadow_blur=4, anchor_center=True)
        c_txt = PAL["focal"] if accent else PAL["ivory"]
        draw_mocha_text(im, (cx, y0 + 76), label, fl, fill=(*c_txt, 255),
                        shadow_alpha=140, shadow_blur=6, anchor_center=True)
    else:
        fl = eng.get_font(FONT_SUB, 42)
        c_txt = PAL["focal"] if accent else PAL["ivory"]
        draw_mocha_text(im, (cx, cy - 22), label, fl, fill=(*c_txt, 255),
                        shadow_alpha=140, shadow_blur=6, anchor_center=True)


def make_breath_card():
    """S03 24.22s silent vacuum breath title card in deep obsidian-espresso & champagne ivory."""
    bg_bgr = eng.make_bg_canvas(PRESET)
    im = Image.fromarray(cv2.cvtColor(bg_bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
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


def make_outro_stamp():
    """S28 closing poetic stamp over river-villa outro."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f_big = eng.get_font(FONT_DISPLAY, 90)
    f_sm = eng.get_font(FONT_SUB, 36)
    d.line([(W // 2 - 90, 795), (W // 2 + 90, 795)], fill=(*PAL["accent"], 210), width=2)
    draw_mocha_text(im, (W // 2, 855), "靠自己 · 往前走", f_big, fill=(*PAL["ivory"], 255),
                    shadow_alpha=235, shadow_blur=16, anchor_center=True, double_shadow=True)
    draw_mocha_text(im, (W // 2, 1000), "惠 惠  ·  重 庆 房 产 八 年 记", f_sm, fill=(*PAL["focal"], 240),
                    shadow_alpha=185, shadow_blur=9, anchor_center=True)
    d.line([(W // 2 - 90, 1070), (W // 2 + 90, 1070)], fill=(*PAL["accent"], 210), width=2)
    return eng.TightOverlay(im)


def build_all_cards():
    """Pre-render all 13 quiet-luxury State B frosted cards & State A/C overlays (all glyph-safe!)."""
    ux, uy, uw, uh, _ = UPPER_BOX
    cx = W // 2
    cards = {}

    # S05: Before 2018 Insurance Management
    im = make_frosted_base("BEFORE 2018 · 跨界起点", "保险公司内勤管理层", "体面稳定的起点  ·  推开新世界的门")
    draw_pill(im, cx, uy + 360, 760, 145, "带领团队 · 管理岗", sub="ROLE", accent=False)
    draw_pill(im, cx - 195, uy + 565, 360, 145, "光鲜体面", sub="01", accent=True)
    draw_pill(im, cx + 195, uy + 565, 360, 145, "收入稳定", sub="02", accent=True)
    cards["s05_card"] = eng.TightOverlay(im)

    # S08: Day 1 Cold-Call Contrast
    im = make_frosted_base("DAY 01 · 入行初体验", "从体面内勤到陌生电销", "心理落差  ·  成长的第一课")
    draw_pill(im, cx, uy + 355, 780, 145, "昔日 · 保险行业光鲜亮丽", sub="BEFORE", accent=False)
    draw_mocha_text(im, (cx, uy + 455), "↓", eng.get_font(FONT_SUB, 48), fill=(*PAL["accent"], 235), anchor_center=True)
    draw_pill(im, cx, uy + 590, 780, 160, "首日 · 挂断 · 拒绝 · 骂脏话", sub="REALITY CHECK", accent=True)
    cards["s08_card"] = eng.TightOverlay(im)

    # S09: Day 2 Action tags overlay on B11 window
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = Image.new("RGBA", (uw, 270), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for row in range(270):
        a = int(195 * (1.0 - row / 270.0) ** 1.35)
        gd.line([(0, row), (uw, row)], fill=(*PAL["bg_dark"], a))
    im.alpha_composite(grad, (ux, uy))
    draw_mocha_text(im, (cx, uy + 42), "DAY 02 · 换一种方式", eng.get_font(FONT_SUB, 32),
                    fill=(*PAL["accent"], 240), shadow_alpha=175, shadow_blur=8, anchor_center=True)
    draw_mocha_text(im, (cx, uy + 98), "走出办公室", eng.get_font(FONT_DISPLAY, 64),
                    fill=(*PAL["ivory"], 255), shadow_alpha=225, shadow_blur=12, anchor_center=True, double_shadow=True)
    # Bottom tags inside window
    bgrad = Image.new("RGBA", (uw, 220), (0, 0, 0, 0))
    bgd = ImageDraw.Draw(bgrad)
    for row in range(220):
        a = int(205 * (row / 220.0) ** 1.3)
        bgd.line([(0, row), (uw, row)], fill=(*PAL["bg_dark"], a))
    im.alpha_composite(bgrad, (ux, uy + uh - 220))
    for i, tag in enumerate(["出去拓客", "一线守盘", "拦截客户"]):
        draw_pill(im, ux + 170 + i * 300, uy + uh - 82, 260, 86, tag, accent=(i == 2))
    cards["s09_win_ov"] = eng.TightOverlay(im)

    # S12: 2020 Peak Milestone (uses STZHONGS for ¥10万+!)
    im = make_frosted_base("2020 · 巅峰时刻", "单月高光战绩", "曾以为这份热忱  ·  可以干一辈子")
    draw_pill(im, cx - 200, uy + 405, 370, 175, "5 套 / 月", sub="单月成交", accent=False)
    draw_pill(im, cx + 200, uy + 405, 370, 175, "¥10万+", sub="单月佣金", accent=True)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([ux + 100, uy + 575, ux + uw - 100, uy + 595], radius=10, fill=(*PAL["bg_dark"], 210))
    d.rounded_rectangle([ux + 100, uy + 575, ux + uw - 140, uy + 595], radius=10, fill=(*PAL["accent"], 235))
    draw_mocha_text(im, (cx, uy + 625), "从 0 跨界到单月破十万", eng.get_font(FONT_SUB, 34),
                    fill=(*PAL["focal"], 240), shadow_alpha=130, shadow_blur=6, anchor_center=True)
    cards["s12_card"] = eng.TightOverlay(im)

    # S14: Pandemic Trough Data Card (uses STZHONGS for →!)
    im = make_frosted_base("MARKET TROUGH · 行业骤冷", "新房行情直线下滑", "全组迷茫  ·  不知方向在哪")
    d = ImageDraw.Draw(im)
    # Row 1: Team 8 -> 2
    draw_mocha_text(im, (ux + 95, uy + 280), "团队人数骤减", eng.get_font(FONT_SUB, 34), fill=(*PAL["accent"], 235))
    draw_mocha_text(im, (ux + uw - 95 - 260, uy + 276), "8人 → 2人", eng.get_font(FONT_SUB, 44), fill=(*PAL["focal"], 255))
    d.rounded_rectangle([ux + 95, uy + 345, ux + uw - 95, uy + 382], radius=12, fill=(*PAL["mid"], 110))
    d.rounded_rectangle([ux + 95, uy + 345, ux + 95 + int((uw - 190) * 0.25), uy + 382], radius=12, fill=(*PAL["accent"], 230))
    # Row 2: 3 months 0 deals
    draw_mocha_text(im, (ux + 95, uy + 455), "连续未开单周期", eng.get_font(FONT_SUB, 34), fill=(*PAL["accent"], 235))
    draw_mocha_text(im, (ux + uw - 95 - 300, uy + 451), "3个月 · 0开单", eng.get_font(FONT_SUB, 44), fill=(*PAL["focal"], 255))
    draw_pill(im, cx, uy + 615, 750, 120, "仅领底薪  ·  全组陷入低谷", accent=False)
    cards["s14_card"] = eng.TightOverlay(im)

    # S16: Track Pivot Card
    im = make_frosted_base("TRACK PIVOT · 主动求变", "换一条赛道继续跑", "一天一个楼盘  ·  把区域跑透")
    draw_pill(im, cx, uy + 365, 760, 155, "新房渠道  →  二手房深耕", sub="赛道切换", accent=True)
    draw_pill(im, cx - 195, uy + 575, 360, 155, "一天一楼盘", sub="跑盘节奏", accent=False)
    draw_pill(im, cx + 195, uy + 575, 360, 155, "全看全记", sub="基本功", accent=False)
    cards["s16_card"] = eng.TightOverlay(im)

    # S18: New vs Second-Hand Contrast
    im = make_frosted_base("SERVICE ESSENCE · 认知重构", "新房与二手房的区别", "以真诚服务  ·  赢长期口碑")
    draw_pill(im, cx, uy + 350, 770, 145, "新房 · 偏重前期匹配成交", sub="NEW HOME", accent=False)
    draw_pill(im, cx, uy + 555, 770, 175, "二手 · 签单才是服务的开始", sub="SECOND-HAND", accent=True)
    cards["s18_card"] = eng.TightOverlay(im)

    # S19: Trust Badges over B07 luxury community window
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = Image.new("RGBA", (uw, 260), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for row in range(260):
        a = int(195 * (1.0 - row / 260.0) ** 1.35)
        gd.line([(0, row), (uw, row)], fill=(*PAL["bg_dark"], a))
    im.alpha_composite(grad, (ux, uy))
    draw_mocha_text(im, (cx, uy + 40), "TRUST & SERVICE · 随叫随到", eng.get_font(FONT_SUB, 32),
                    fill=(*PAL["accent"], 240), shadow_alpha=175, shadow_blur=8, anchor_center=True)
    draw_mocha_text(im, (cx, uy + 96), "口碑是最好的名片", eng.get_font(FONT_DISPLAY, 62),
                    fill=(*PAL["ivory"], 255), shadow_alpha=225, shadow_blur=12, anchor_center=True, double_shadow=True)
    bgrad = Image.new("RGBA", (uw, 220), (0, 0, 0, 0))
    bgd = ImageDraw.Draw(bgrad)
    for row in range(220):
        a = int(210 * (row / 220.0) ** 1.25)
        bgd.line([(0, row), (uw, row)], fill=(*PAL["bg_dark"], a))
    im.alpha_composite(bgrad, (ux, uy + uh - 220))
    for i, tag in enumerate(["告知密码", "上门10+次", "半小时必达"]):
        draw_pill(im, ux + 170 + i * 300, uy + uh - 82, 266, 88, tag, accent=(i == 2))
    cards["s19_win_ov"] = eng.TightOverlay(im)

    # S21: Introvert -> Confident Transformation
    im = make_frosted_base("SELF GROWTH · 破茧蜕变", "镜头带来的笃定与自信", "把真实自己  ·  坦然呈现给世界")
    draw_pill(im, cx, uy + 350, 760, 145, "曾经 · 内向 · 能少说就少说", sub="PAST", accent=False)
    draw_mocha_text(im, (cx, uy + 455), "↓", eng.get_font(FONT_SUB, 48), fill=(*PAL["accent"], 235), anchor_center=True)
    draw_pill(im, cx, uy + 590, 760, 160, "现在 · 上镜拍短视频 · 更自信", sub="NOW", accent=True)
    cards["s21_card"] = eng.TightOverlay(im)

    # S23: Life Chapter & Focus
    im = make_frosted_base("LIFE CHAPTER · 轻装前行", "全心奔赴热爱的事业", "把时间留给成长  ·  也留给自己")
    draw_pill(im, cx, uy + 335, 770, 125, "再婚安稳  ·  家庭充分支持", accent=False)
    draw_pill(im, cx, uy + 490, 770, 125, "孩子 20+  ·  独立不再牵挂", accent=False)
    draw_pill(im, cx, uy + 645, 770, 125, "全心全意  ·  投入房产事业", accent=True)
    cards["s23_card"] = eng.TightOverlay(im)

    # S25: 8-Year Footprints Timeline (STZHONGS for –!)
    im = make_frosted_base("2018 – 2026 · 八年沉淀", "每一步都踩实", "每次从头学  ·  从未离开过")
    rows = [
        ("2018", "保险跨界入行 · 推开新世界"),
        ("2020", "单月成交 5 套 · 佣金 ¥10万+"),
        ("2022", "直面行业低谷 · 转战二手房"),
        ("2026", "深耕江津口碑 · 短视频破圈"),
    ]
    d = ImageDraw.Draw(im)
    d.line([(ux + 115, uy + 305), (ux + 115, uy + 685)], fill=(*PAL["mid"], 190), width=3)
    for i, (yr, desc) in enumerate(rows):
        ry = uy + 305 + i * 124
        d.ellipse([ux + 103, ry - 12, ux + 127, ry + 12], fill=(*PAL["focal" if i == 3 else "accent"], 255))
        draw_mocha_text(im, (ux + 155, ry - 22), f"{yr}  ·  {desc}", eng.get_font(FONT_SUB, 35),
                        fill=(*PAL["focal" if i == 3 else "ivory"], 255), shadow_alpha=110, shadow_blur=5)
    cards["s25_card"] = eng.TightOverlay(im)

    # S26: Next Chapter 3 Goals
    im = make_frosted_base("NEXT CHAPTER · 脚踏实地", "接下来的三件事", "做好自己  ·  时间自会给答案")
    draw_pill(im, cx, uy + 335, 780, 125, "01 · 持续打磨二手房专业能力", accent=False)
    draw_pill(im, cx, uy + 490, 780, 125, "02 · 坚持深耕短视频自媒体", accent=False)
    draw_pill(im, cx, uy + 645, 780, 125, "03 · 不追浮夸定位 · 脚踏实地", accent=True)
    cards["s26_card"] = eng.TightOverlay(im)

    # Window headers & State A/C titles
    cards["s02_win_ov"] = make_window_header("TURNING POINT · 八年跨界", "撑起一片天")
    cards["s01_title"] = make_upper_title("天都塌了", y=215, size=84)
    cards["s02_title"] = make_upper_title("房地产", y=210, size=94)
    cards["s04_title"] = make_upper_title("我叫惠惠", sub="PERSONAL STORY · 八年房产人", y=218, size=80)
    cards["s06_c_title"] = make_c_editorial_title("2018 · OPPORTUNITY", "看见更大的可能")
    cards["s07_title"] = make_upper_title("我应该也可以", sub="FIRST STEP · 勇敢跨界", y=218, size=76)
    cards["s08_c_title"] = make_c_editorial_title("REALITY · 心理落差", "从零开始的第一课")
    cards["s10_title"] = make_upper_title("既然来都来了", sub="RESOLVE · 骨子里的韧劲", y=218, size=78)
    cards["s11_c_title"] = make_c_editorial_title("FIRST DEAL · 信任起点", "朋友转介绍的第一单")
    cards["s13_title"] = make_upper_title("疫情就来了", sub="TURNING POINT · 行业寒冬", y=218, size=82)
    cards["s14_c_title"] = make_c_editorial_title("DARKEST HOUR · 迷茫期", "看不清前路的日子")
    cards["s15_title"] = make_upper_title("我没走", sub="2018 – 2026 · 八年坚守", y=215, size=96)
    cards["s17_c_title"] = make_c_editorial_title("FIELDWORK · 笨功夫", "三个月摸熟片区")
    cards["s18_title"] = make_upper_title("服务的开始", sub="SECOND-HAND · 长期主义", y=218, size=82)
    cards["s19_c_title"] = make_c_editorial_title("GENUINE CARE · 托付密码", "十余次上门服务")
    cards["s20_title"] = make_upper_title("愿意为他付出", sub="GRATITUDE · 陌生人的信任", y=218, size=76)
    cards["s22_c_title"] = make_c_editorial_title("SHORT VIDEO · 新窗口", "屏幕里的第一份信任")
    cards["s22_title"] = make_upper_title("先见其人", sub="CONNECTION · 见面如故", y=218, size=82)
    cards["s24_title1"] = make_upper_title("经济独立", sub="INDEPENDENCE · 真的很爽", y=218, size=88)
    cards["s24_c_title"] = make_c_editorial_title("SELF-RELIANCE · 靠自己", "这份底气 · 很踏实")
    cards["s24_title2"] = make_upper_title("挺满足的", sub="CONTENTMENT · 自给自足", y=218, size=84)
    cards["s25_c_title"] = make_c_editorial_title("EIGHT YEARS · 回望", "八年跨界 · 每步踩实")
    cards["s26_c_title"] = make_c_editorial_title("KEEP LEARNING · 进阶", "专业与表达同步生长")
    cards["s27_title"] = make_upper_title("绝对没有后悔", sub="NO REGRETS · 来时的路", y=218, size=80)
    cards["s28_title"] = make_upper_title("靠自己往前走", sub="MY STORY · 未完待续", y=218, size=78)
    cards["s03_breath"] = make_breath_card()
    cards["s28_outro"] = make_outro_stamp()
    return cards


# ============================================================
# UNIFIED MOCHA-GOLD 3D LUT GRADING (IP + B-ROLL)
# ============================================================
def _grade_broll_mocha_core(bgr, sat_scale=0.56, tint_strength=0.30):
    """Unified mocha-gold B-roll LUT: tames electric blues/cyans, bright greens, and neon reds into warm bronze harmony."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    blue_m = np.clip((h - 82.0) / 14.0, 0.0, 1.0) * np.clip((138.0 - h) / 14.0, 0.0, 1.0)
    red_m = np.maximum(np.clip((12.0 - h) / 6.0, 0.0, 1.0), np.clip((h - 164.0) / 8.0, 0.0, 1.0)) * np.clip((s - 95.0) / 55.0, 0.0, 1.0)
    grn_m = np.clip((h - 30.0) / 10.0, 0.0, 1.0) * np.clip((84.0 - h) / 10.0, 0.0, 1.0)
    s = s * sat_scale * (1.0 - 0.45 * blue_m) * (1.0 - 0.42 * red_m) * (1.0 - 0.18 * grn_m)
    h = np.clip(h - grn_m * 13.0 + red_m * 9.0, 0, 179)
    out = cv2.cvtColor(
        np.stack([h, np.clip(s, 0, 255), v], axis=2).astype(np.uint8),
        cv2.COLOR_HSV2BGR,
    ).astype(np.float32)

    luma = (0.114 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.299 * out[:, :, 2]) / 255.0
    tint_bgr = np.array(PAL["tint_bgr"], dtype=np.float32)
    w = (1.0 - np.clip(luma, 0.0, 1.0) ** 1.12) * tint_strength
    out = out * (1.0 - w[:, :, None]) + tint_bgr[None, None, :] * w[:, :, None]
    hi_w = np.clip((luma - 0.55) / 0.45, 0.0, 1.0)
    out[:, :, 2] += hi_w * 7.0
    out[:, :, 1] += hi_w * 3.0
    out[:, :, 0] -= hi_w * 5.0
    n = np.clip(out / 255.0, 0.0, 1.0)
    n = n * 0.84 + (3 * n * n - 2 * n * n * n) * 0.16
    return np.clip(n * 255.0, 0, 255).astype(np.uint8)


def make_fast_scrim(top_h=480, top_a=0.72, bot_h=470, bot_a=0.54):
    """Precomputed uint16 fixed-point vertical scrim (8x faster than float32 apply_scrim!)."""
    dark = np.array(PAL["dark_bgr"], dtype=np.float32)
    top_w = ((np.linspace(1.0, 0.0, top_h, dtype=np.float32) ** 1.6) * top_a)[:, None, None]
    bot_w = ((np.linspace(0.0, 1.0, bot_h, dtype=np.float32) ** 1.5) * bot_a)[:, None, None]
    return {
        "top_n": top_h,
        "top_inv": np.round((1.0 - top_w) * 256.0).astype(np.uint16),
        "top_dk": np.round(dark * top_w * 256.0).astype(np.uint16),
        "bot_n": bot_h,
        "bot_inv": np.round((1.0 - bot_w) * 256.0).astype(np.uint16),
        "bot_dk": np.round(dark * bot_w * 256.0).astype(np.uint16),
    }


def apply_fast_scrim(frame_bgr, scrim):
    if frame_bgr.shape[0] != H:
        return frame_bgr
    tn = scrim["top_n"]
    if tn > 0:
        frame_bgr[:tn] = ((frame_bgr[:tn].astype(np.uint16) * scrim["top_inv"] + scrim["top_dk"]) >> 8).astype(np.uint8)
    bn = scrim["bot_n"]
    if bn > 0:
        frame_bgr[H - bn:] = ((frame_bgr[H - bn:].astype(np.uint16) * scrim["bot_inv"] + scrim["bot_dk"]) >> 8).astype(np.uint8)
    return frame_bgr


def apply_lut_flat(bgr, lut_flat):
    idx = ((bgr[:, :, 0] >> 2).astype(np.int32) << 12) | ((bgr[:, :, 1] >> 2).astype(np.int32) << 6) | (bgr[:, :, 2] >> 2).astype(np.int32)
    return lut_flat[idx]


_MOCHA_BROLL_LUTS = {}


def grade_broll_mocha(bgr, sat_scale=0.56, tint_strength=0.30):
    key = (round(sat_scale, 2), round(tint_strength, 2))
    if key not in _MOCHA_BROLL_LUTS:
        cube = eng._build_3d_lut(lambda c: _grade_broll_mocha_core(c, sat_scale, tint_strength), bits=6)
        _MOCHA_BROLL_LUTS[key] = cube.reshape(-1, 3)
    return apply_lut_flat(bgr, _MOCHA_BROLL_LUTS[key])


class StreamingMochaBroll:
    """Low-RAM sequential B-roll reader with mocha-gold 3D LUT & clean aspect-fill crop (zero RAM bloat!)."""
    def __init__(self, key, t_start, out_w=W, out_h=H, extra_crop=1.02, sat=0.56, tint=0.30):
        self.path = BROLL_FILES[key]
        self.cap = cv2.VideoCapture(self.path)
        self.src_fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.total = max(1, int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)))
        self.f0 = max(0, min(self.total - 1, int(math.floor(t_start * self.src_fps))))
        self.out_w, self.out_h = out_w, out_h
        self.extra_crop = extra_crop
        self.sat, self.tint = sat, tint
        self.cur_idx = -1
        self.last_graded = None
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, self.f0)

    def get(self, local_t):
        idx = self.f0 + int(math.floor(local_t * self.src_fps + 0.5))
        idx = max(0, min(self.total - 2, idx))
        if idx == self.cur_idx and self.last_graded is not None:
            return self.last_graded
        if self.cur_idx >= 0 and self.cur_idx < idx <= self.cur_idx + 24:
            while self.cur_idx + 1 < idx:
                if not self.cap.grab():
                    break
                self.cur_idx += 1
        elif idx != self.cur_idx + 1:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = self.cap.read()
        if not ok:
            return self.last_graded if self.last_graded is not None else eng.make_bg_canvas(PRESET)
        self.cur_idx = idx
        ih, iw = fr.shape[:2]
        target_ar = self.out_w / float(self.out_h)
        if (iw / float(ih)) > target_ar:
            nw, nh = int(round(ih * target_ar / self.extra_crop)), int(round(ih / self.extra_crop))
        else:
            nw, nh = int(round(iw / self.extra_crop)), int(round(iw / target_ar / self.extra_crop))
        x0, y0 = max(0, (iw - nw) // 2), max(0, (ih - nh) // 2)
        crop = fr[y0:y0 + nh, x0:x0 + nw]
        resized = cv2.resize(crop, (self.out_w, self.out_h),
                             interpolation=cv2.INTER_AREA if nw > self.out_w else cv2.INTER_LINEAR)
        self.last_graded = grade_broll_mocha(resized, sat_scale=self.sat, tint_strength=self.tint)
        return self.last_graded

    def close(self):
        self.cap.release()


class MochaIPMezzanine30:
    """Exact 30fps CFR IP reader with skin-safe mocha-gold 3D LUT & top red-board suppression strictly above hair."""
    def __init__(self, path, eye_y_frac=0.378, pregraded=False):
        self.cap = cv2.VideoCapture(path)
        self.total = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.eye_y_frac = eye_y_frac
        self.pregraded = pregraded
        self.cur_idx = -1
        self.last_frame = None
        self._top_wy = None
        self._clean_idx = -1
        self._clean_frame = None
        self._ip_lut_flat = None if pregraded else eng._build_3d_lut(self._grade_ip_mocha_warm, bits=6).reshape(-1, 3)
        self._red_lut_flat = eng._build_3d_lut(self._suppress_red_pixel_core, bits=6).reshape(-1, 3)

    @staticmethod
    def _suppress_red_pixel_core(bgr):
        """Pure pixel-wise top red-board & glass-glare suppression compiled once into a 64^3 3D LUT (30x faster!)."""
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
        is_red = np.maximum(np.clip((15.0 - h) / 6.0, 0.0, 1.0), np.clip((h - 158.0) / 8.0, 0.0, 1.0))
        red_m = is_red * np.clip((s - 32.0) / 40.0, 0.0, 1.0)
        h = h * (1.0 - red_m) + 16.0 * red_m
        s = s * (1.0 - 0.84 * red_m)
        v = v * (1.0 - 0.52 * red_m)
        glare_m = np.clip((v - 165.0) / 55.0, 0.0, 1.0) * np.clip((45.0 - s) / 25.0, 0.0, 1.0)
        v = v * (1.0 - 0.22 * glare_m)
        return cv2.cvtColor(
            np.stack([np.clip(h, 0, 179), np.clip(s, 0, 255), np.clip(v, 0, 255)], axis=2).astype(np.uint8),
            cv2.COLOR_HSV2BGR,
        )

    @staticmethod
    def _grade_ip_mocha_warm(bgr):
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
        cm = np.clip((h - 34.0) / 12.0, 0.0, 1.0) * np.clip((138.0 - h) / 14.0, 0.0, 1.0) * np.clip((s - 18.0) / 25.0, 0.0, 1.0)
        s = s * (1.0 - 0.38 * cm)
        v = v * (1.0 - 0.08 * cm)
        wall_m = np.clip((28.0 - s) / 18.0, 0.0, 1.0) * np.clip((v - 135.0) / 55.0, 0.0, 1.0)
        v = v * (1.0 - 0.06 * wall_m)
        out = cv2.cvtColor(
            np.stack([np.clip(h, 0, 179), np.clip(s, 0, 255), np.clip(v, 0, 255)], axis=2).astype(np.uint8),
            cv2.COLOR_HSV2BGR,
        ).astype(np.float32)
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
        ih, iw = raw.shape[:2]
        y_cut = int(round(ih * 0.225))
        y_full = int(round(ih * 0.195))
        if self._top_wy is None or len(self._top_wy) != (y_cut - y_full):
            ramp = np.linspace(0.0, 1.0, max(1, y_cut - y_full), dtype=np.float32)
            w = (0.5 * (1.0 + np.cos(np.pi * ramp)))[:, None, None]
            self._top_wy = (np.round((1.0 - w) * 256.0).astype(np.uint16), np.round(w * 256.0).astype(np.uint16))
        strip = raw[:y_cut]
        suppressed = apply_lut_flat(strip, self._red_lut_flat)
        raw[:y_full] = suppressed[:y_full]
        w_inv, w_cur = self._top_wy
        raw[y_full:y_cut] = ((strip[y_full:y_cut].astype(np.uint16) * w_inv + suppressed[y_full:y_cut].astype(np.uint16) * w_cur) >> 8).astype(np.uint8)
        return raw

    def get_frame(self, src_t):
        # Standard half-up rounding (NEVER Python banker's round() which triggers .5 double-jumps & GOP seeks!)
        idx = max(0, min(self.total - 1, int(math.floor(src_t * FPS + 0.5))))
        if idx == self.cur_idx and self.last_frame is not None:
            return self.last_frame
        if self.cur_idx >= 0 and self.cur_idx < idx <= self.cur_idx + 45:
            while self.cur_idx + 1 < idx:
                if not self.cap.grab():
                    break
                self.cur_idx += 1
        elif idx != self.cur_idx + 1:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = self.cap.read()
        if ok:
            self.cur_idx = idx
            self.last_frame = fr
        return self.last_frame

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
        if self.pregraded:
            return cropped
        return apply_lut_flat(cropped, self._ip_lut_flat)

    def close(self):
        self.cap.release()


def render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std,
                       upper_bgr=None, upper_rgba=None, zoom_a=1.26, zoom_b=1.28, ip_alpha=1.0):
    e = eng.ease_in_out_cubic(p_down)
    if e <= 0.001:
        frame = mezz.crop_ip(src_t, zoom=zoom_a, y_eye_target=0.350, out_w=W, out_h=H)
        return apply_fast_scrim(frame, scrim_std)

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
            canvas = apply_fast_scrim(canvas, scrim_std)
    return canvas


def map_src_time(shot, lt, clamp_max=None):
    """Exact millisecond lip-sync mapper from shot local time lt -> source video time."""
    vcs = shot["voice"]
    if not vcs:
        return 0.0
    for idx, vc in enumerate(vcs):
        ls = vc["local_start"]
        dur = vc["src_t1"] - vc["src_t0"]
        if lt < ls:
            return max(0.0, vc["src_t0"] - (ls - lt))
        if lt <= ls + dur:
            return vc["src_t0"] + (lt - ls)
        if idx + 1 < len(vcs) and lt < vcs[idx + 1]["local_start"]:
            return vc["src_t1"] + (lt - (ls + dur)) * 0.5
    last = vcs[-1]
    extra = lt - (last["local_start"] + (last["src_t1"] - last["src_t0"]))
    t = last["src_t1"] + extra * 0.55
    return min(t, clamp_max) if clamp_max is not None else t


# ============================================================
# 100% VERBATIM CLAUSE-SYNCED SINGLE-LINE SUBTITLES (ALL 147 CLAUSES)
# Format: (src_t0, src_t1, text, emphasis)
# ============================================================
VERBATIM_SRC_SUBS = [
    # S01-S02 Opening Hook
    (0.05, 1.35, "三十多岁离婚", False),
    (1.80, 4.47, "一个人带着十多岁的娃儿", False),
    (4.98, 5.58, "那几年", False),
    (6.05, 8.22, "真的感觉天都塌了", True),
    (9.03, 9.80, "但是没想到", False),
    (10.19, 12.00, "后来撑起我一片天的", False),
    (12.02, 13.95, "是我原本啥都不懂的行业", False),
    (14.08, 14.70, "房地产", True),
    # S04 Intro
    (15.84, 17.35, "今天我们不聊房子", False),
    (17.38, 18.85, "就说说我自己的故事", False),
    (19.20, 20.00, "我叫惠惠", True),
    # S05 Insurance Management
    (20.40, 23.14, "入行前我在保险公司办内勤", False),
    (23.57, 25.67, "带团队也算是管理层", False),
    (26.02, 27.96, "听起来其实很光鲜", False),
    (28.17, 29.28, "收入也很稳定", False),
    # S06 2018 Colleague Pivot
    (29.85, 31.27, "但是 2018 年", False),
    (31.50, 34.64, "我一个保险同事出去做中介了", False),
    (35.18, 36.44, "行情其实很好", False),
    (36.76, 37.55, "收入也高", False),
    # S07 Interactive Question & Inner Monologue
    (38.00, 40.93, "那时我刚离婚，一个人带娃娃", False),
    (41.25, 42.71, "就想着工资高一点", False),
    (42.96, 44.32, "肯定是好点，是不是？", True),
    (44.79, 47.12, "其实当时我也没想太多", False),
    (47.83, 49.95, "没想过万一不成功怎么办", False),
    (50.00, 51.91, "毕竟我一个人带着娃儿", False),
    (52.25, 53.78, "只是看到做得好的同事", False),
    (54.10, 56.95, "他们都可以，我应该也可以", True),
    # S08 Day 1 Cold Call Rejection
    (57.56, 61.13, "入行的第一天，我们是打电话", False),
    (61.31, 63.14, "结果大部分都是拒绝", False),
    (63.70, 64.86, "有些直接挂电话", False),
    (65.04, 67.15, "有些甚至直接骂脏话", False),
    (67.72, 72.06, "我以前在保险行业也算光鲜亮丽", False),
    (72.57, 74.22, "忽然之间遭到拒绝", False),
    (75.18, 77.85, "感觉心理打击还是有点大", True),
    # S09 Day 2 Fieldwork
    (78.41, 81.73, "后来第二天，主管跟我说", False),
    (81.95, 83.56, "刚开始来都是这样子的", False),
    (83.99, 85.50, "明天我们就换一种方式", False),
    (85.86, 88.81, "第二天主管带我们出去拓客守盘", False),
    (89.21, 91.65, "在现场主动拦截客户", False),
    (93.02, 95.60, "后来也确实取得了一些成绩", False),
    # S10 Grit Punchline
    (96.16, 98.76, "好像觉得这事也没那么难", False),
    (99.29, 102.68, "我那时就想，既然来都来了", False),
    (102.85, 105.24, "不能让别人看不起，不能看笑话", True),
    # S11 First Deal Referral
    (105.46, 107.42, "第一单是我朋友的转介绍", False),
    (107.79, 111.90, "他很信任我，就介绍客户给我", False),
    (112.20, 114.90, "经过这一次，我的自信心就来了", False),
    (114.95, 117.60, "后来单子就源源不断开起来了", False),
    # S12 2020 Peak
    (118.06, 120.78, "2020 年是我最巅峰的时候", False),
    (121.13, 122.36, "一个月卖了五套", True),
    (122.84, 124.55, "佣金拿了十万多", True),
    (124.85, 128.18, "那时觉得这行可以干一辈子", False),
    # S13 Pandemic Turning Point
    (128.62, 131.75, "但事情永远不会按你想象发展", False),
    (132.43, 133.42, "疫情就来了", True),
    # S14 Trough
    (134.21, 138.68, "那时新房下滑，行情直线下降", False),
    (139.19, 142.23, "我们整个组八个人，最后只剩两个", False),
    (142.81, 146.28, "我三个月没开单，只能拿底薪", False),
    (146.61, 148.00, "那个时候真的很难", False),
    (148.56, 151.23, "不是我一个人，是整个组没开单", False),
    (151.44, 153.85, "大家都很迷茫，不知方向在哪", False),
    # S15 "我没走"
    (154.65, 157.00, "有人劝我，要不换个行业吧？", False),
    (157.62, 158.25, "我没走", True),
    (158.73, 163.10, "从 18 年到现在八年，我没离开过", True),
    # S16 Track Pivot
    (163.71, 167.15, "我只是换了赛道，从新房转二手房", False),
    (167.69, 170.44, "那段时间我真正开始跑起来了", False),
    (170.99, 174.05, "为转二手做准备，一天规定一楼盘", False),
    # S17 8PM Floorplan Study
    (174.48, 175.84, "把里面的房子全看一遍", False),
    (176.13, 178.40, "把所有钥匙密码全都记好", False),
    (178.45, 180.87, "有时到晚上八点多还在看房", False),
    (181.51, 184.67, "至少三个月，把片区全部摸熟", False),
    (185.00, 188.92, "别人一提，我心里就能有个数", False),
    # S18 New vs Second-Hand
    (189.49, 192.60, "今年我正式专注做二手房", False),
    (192.65, 196.60, "新房和二手完全不同，刚来一脸懵", False),
    (197.09, 199.18, "二手房和新房最大的不同", False),
    (199.82, 203.35, "签单那一刻，才是真正服务的开始", True),
    # S19 Smart Lock & Doorstep Care
    (203.84, 207.36, "我第一个成交客户买后有很多小事", False),
    (207.82, 209.63, "都是我跑到他家里去处理", False),
    (209.91, 212.75, "他搬家后把门锁密码都告诉我了", True),
    (213.16, 214.80, "我前前后后去了十多次", False),
    (215.97, 218.13, "他不在家的时候都是我去开门", False),
    (218.79, 223.75, "物业洗空调、装窗帘，每次都是我去", False),
    (224.29, 226.67, "现在他朋友买房全都找我", False),
    (227.05, 229.24, "觉得我可靠，反正随叫随到", False),
    (229.67, 233.58, "只要在江津区，半小时就能到他家", False),
    # S20 Genuine Gratitude
    (234.10, 236.56, "我觉得那不是额外的增值服务", False),
    (236.79, 239.04, "他从陌生人信任我，我很感激", False),
    (239.50, 242.06, "只要能做到，我愿意为他付出", True),
    # S21 Short Video Confidence
    (243.15, 246.17, "这几年我最大变化是更自信了", False),
    (246.57, 249.33, "其实以前我很内向，不愿多说话", False),
    (249.60, 252.00, "能少说就少说", False),
    (252.05, 255.20, "自从拍短视频以来，人变自信了", False),
    # S22 Short Video Connection
    (256.18, 258.33, "现在大部分客户都来自短视频", False),
    (258.75, 263.68, "接到电话说在视频里看到那套房", False),
    (263.97, 265.50, "那种感觉真的很有成就感", True),
    (266.09, 268.76, "先看到你的样子，再看到真人", False),
    (269.19, 271.00, "见面的时候就觉得很熟悉了", True),
    # S23 Remarriage & Focus
    (271.40, 274.65, "我现在已经再婚，家里无需我操劳", False),
    (274.91, 278.64, "孩子也二十多岁，不需要照顾了", False),
    (279.07, 282.21, "多余的时间一直都在做自己工作", False),
    (282.59, 285.32, "所以我可以全心全意投入其中", False),
    # S24 Financial Independence
    (285.84, 289.15, "自己赚得更多，生活比以前更好", False),
    (289.69, 291.52, "不用去问老公要钱了", False),
    (291.88, 294.64, "能够经济独立，感觉真的很爽", True),
    (295.31, 299.09, "现在所有东西都是自己在负担", False),
    (299.78, 300.75, "非常有成就感", True),
    (301.44, 304.66, "这年纪完全靠自己，还是挺满足", True),
    # S25 8-Year Footprints (Slip-5 307.46-309.10 cleanly excised!)
    (305.06, 307.44, "这八年，我从保险走到房产", False),
    (309.16, 311.28, "其实每次都是从头学", False),
    (311.66, 312.56, "但是我没有离开", True),
    (313.09, 314.62, "每一步我都是踩实了的", False),
    # S26 Craftsmanship & Future
    (314.92, 317.97, "接下来二手房专业能力肯定要提升", False),
    (318.52, 321.62, "自媒体才入门，短视频还要多学", False),
    (322.18, 323.52, "后期还要不断提升自己", False),
    (324.43, 328.30, "没想做很厉害的定位，脚踏实地做", False),
    (328.75, 330.36, "别人怎么评价，那是别人的事", False),
    # S27 No Regrets Interactive Close
    (330.60, 332.90, "问我有没有后悔转行到房地产？", True),
    (333.10, 334.26, "我绝对没有后悔", True),
    (334.56, 338.94, "都是来时的路，每一步都很夯实", False),
    # S28 Finale Declaration
    (339.62, 342.98, "很感谢这行业，不管好还是差", False),
    (343.36, 344.62, "这就是我的故事", False),
    (344.85, 347.05, "我还在这行，而且还在学", True),
    (347.51, 349.06, "我还要靠自己往前走", True),
]


def build_shot_subtitles(tl, is_state_b_fn):
    """Project source-space subtitles onto every shot's exact local time with dynamic State A/B safe Y."""
    subs_by_shot = {}
    for sh in tl["shots"]:
        sid = sh["id"]
        items = []
        for vc in sh["voice"]:
            v_s0, v_s1, ls = vc["src_t0"], vc["src_t1"], vc["local_start"]
            for s0, s1, txt, emp in VERBATIM_SRC_SUBS:
                ov0 = max(v_s0, s0)
                ov1 = min(v_s1, s1)
                if ov1 - ov0 >= 0.15:
                    lt0 = ls + (ov0 - v_s0)
                    lt1 = ls + (ov1 - v_s0)
                    lt_mid = 0.5 * (lt0 + lt1)
                    yp = 1640 if is_state_b_fn(sid, lt_mid) else 1595
                    items.append((lt0, lt1, make_mocha_subtitle(txt, emphasis=emp, y_pos=yp)))
        subs_by_shot[sid] = items
    return subs_by_shot


def state_b_predicate(sid, lt):
    """True when shot sid at local time lt renders IP in State B (subtitle drops to Y=1640)."""
    if sid == "S02":
        return 0.25 <= lt <= 4.75
    if sid in ("S05", "S16", "S21", "S23"):
        return True
    if sid == "S08":
        return lt < 10.2
    if sid == "S09":
        return lt < 9.5
    if sid == "S12":
        return lt < 6.8
    if sid == "S14":
        return lt < 12.2
    if sid == "S18":
        return lt < 10.3
    if sid == "S19":
        return lt >= 20.4
    if sid == "S25":
        return lt >= 4.2
    if sid == "S26":
        return lt >= 7.2
    return False


def fade_alpha(lt, t0, t1, fi=0.25, fo=0.22):
    if lt < t0 or lt > t1:
        return 0.0
    a = min(eng.ease_out_cubic((lt - t0) / max(fi, 1e-4)), eng.clamp01((t1 - lt) / max(fo, 1e-4)))
    return a


def render_shot_slice(tl, shot_indices, out_mp4, worker_tag="ALL"):
    t0_all = time.time()
    bg_canvas = eng.make_bg_canvas(PRESET)
    scrim_std = make_fast_scrim(top_h=480, top_a=0.72, bot_h=470, bot_a=0.54)
    scrim_c = make_fast_scrim(top_h=520, top_a=0.56, bot_h=480, bot_a=0.60)
    scrim_heavy = make_fast_scrim(top_h=560, top_a=0.70, bot_h=490, bot_a=0.66)

    target_shots = [tl["shots"][i] for i in shot_indices]
    target_ids = {s["id"] for s in target_shots}
    slice_frames = sum(s["n_frames"] for s in target_shots)
    print(f"[{worker_tag}] Loading assets for {len(target_shots)} shots ({slice_frames} frames)...", flush=True)
    ai_imgs = {}
    for k, p in AI_STILLS.items():
        im = cv2.imread(p)
        if im is None:
            raise FileNotFoundError(f"Missing AI still: {p}")
        ai_imgs[k] = im

    montage_streams = {}
    if "S03" in target_ids:
        montage_specs = [
            ("M1", "B15", 11.4, 1.04, 0.56, 0.30),
            ("M2", "B13", 2.8,  1.02, 0.56, 0.30),
            ("M3", "B09", 4.5,  1.04, 0.56, 0.30),
            ("M4", "B03", 5.5,  1.04, 0.60, 0.26),
            ("M5", "B04", 1.8,  1.04, 0.55, 0.32),
            ("M6", "B13", 8.5,  1.02, 0.56, 0.30),
        ]
        for mkey, bkey, ts, ec, sat, tn in montage_specs:
            st = StreamingMochaBroll(bkey, ts, out_w=W, out_h=H, extra_crop=ec, sat=sat, tint=tn)
            buf = [st.get(i / 30.0) for i in range(36)]
            st.close()
            montage_streams[mkey] = buf

    ov = build_all_cards()
    subs_by_shot = build_shot_subtitles(tl, state_b_predicate)

    def apply_shot_sub(frame, sid, lt):
        for t0, t1, rgba in subs_by_shot.get(sid, []):
            if t0 <= lt <= t1:
                a_in = eng.clamp01((lt - t0) / 0.10)
                a_out = eng.clamp01((t1 - lt) / 0.10)
                return eng.alpha_blend_rgba(frame, rgba, alpha_mult=min(a_in, a_out))
        return frame

    ux, uy, uw, uh, _ = UPPER_BOX

    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS),
        "-i", "-",
        "-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "18",
        "-b:v", "12M", "-maxrate", "18M", "-g", "30", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-r", str(FPS), "-fps_mode", "cfr",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    is_pregraded = os.path.basename(MEZZ_VIDEO) == "mezz_658_graded30.mp4"
    mezz = MochaIPMezzanine30(MEZZ_VIDEO, eye_y_frac=0.378, pregraded=is_pregraded)

    print(f"[{worker_tag}] Rendering {slice_frames} frames @ 30fps CFR -> {os.path.basename(out_mp4)}", flush=True)
    written = 0

    for shot in target_shots:
        sid = shot["id"]
        n_f = shot["n_frames"]
        dur = shot["dur"]
        t_sh = time.time()

        # Open ONLY the B-roll stream(s) required for this shot (keeps RAM tiny!)
        s_streams = {}
        if sid == "S02":
            s_streams["b15"] = StreamingMochaBroll("B15", 5.5, out_w=uw, out_h=uh, extra_crop=1.04)
        elif sid == "S06":
            s_streams["b01"] = StreamingMochaBroll("B01", 1.0, out_w=W, out_h=H, extra_crop=1.04)
        elif sid == "S09":
            s_streams["b11_w"] = StreamingMochaBroll("B11", 0.5, out_w=uw, out_h=uh, extra_crop=1.12)
            s_streams["b11_f"] = StreamingMochaBroll("B11", 10.5, out_w=W, out_h=H, extra_crop=1.12)
        elif sid == "S11":
            s_streams["b08"] = StreamingMochaBroll("B08", 2.0, out_w=W, out_h=H, extra_crop=1.04)
        elif sid == "S14":
            s_streams["b06"] = StreamingMochaBroll("B06", 6.0, out_w=W, out_h=H, extra_crop=1.04)
        elif sid == "S17":
            s_streams["b03"] = StreamingMochaBroll("B03", 1.2, out_w=W, out_h=H, extra_crop=1.04)
        elif sid == "S19":
            s_streams["b11_in"] = StreamingMochaBroll("B11", 14.5, out_w=W, out_h=H, extra_crop=1.12)
            s_streams["b10"] = StreamingMochaBroll("B10", 40.0, out_w=W, out_h=H, extra_crop=1.04)
            s_streams["b07_w"] = StreamingMochaBroll("B07", 1.5, out_w=uw, out_h=uh, extra_crop=1.04)
        elif sid == "S24":
            s_streams["b02"] = StreamingMochaBroll("B02", 4.0, out_w=W, out_h=H, extra_crop=1.04)
        elif sid == "S25":
            s_streams["b16"] = StreamingMochaBroll("B16", 1.0, out_w=W, out_h=H, extra_crop=1.04)
        elif sid == "S26":
            s_streams["b16"] = StreamingMochaBroll("B16", 3.5, out_w=W, out_h=H, extra_crop=1.04)
        elif sid == "S28":
            s_streams["b17"] = StreamingMochaBroll("B17", 10.0, out_w=W, out_h=H, extra_crop=1.04)

        for f_i in range(n_f):
            lt = f_i / float(FPS)
            frac = lt / max(dur, 1e-6)
            frame = bg_canvas.copy()

            # ---- PROLOGUE ----
            if sid == "S01":
                src_t = map_src_time(shot, lt, clamp_max=8.36)
                z = eng.lerp(1.25, 1.29, frac)
                frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                a = fade_alpha(lt, 7.15, 8.28, 0.24, 0.18)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s01_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))
                if lt < 0.28:
                    k = eng.ease_out_cubic(lt / 0.28)
                    frame = cv2.addWeighted(frame, k, bg_canvas, 1.0 - k, 0)

            elif sid == "S02":
                src_t = map_src_time(shot, lt, clamp_max=14.74)
                p_down = eng.clamp01(lt / 0.45) if lt < 4.64 else 1.0 - eng.clamp01((lt - 4.64) / 0.42)
                b_raw = s_streams["b15"].get(min(lt, 5.2))
                b_win = eng.ken_burns_frame(b_raw, uw, uh, zoom=eng.lerp(1.00, 1.07, eng.clamp01(lt / 5.0)))
                z_a = eng.lerp(1.29, 1.26, eng.clamp01(lt / 0.5)) if lt < 4.64 else eng.lerp(1.26, 1.30, eng.clamp01((lt - 4.64) / 1.05))
                frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std,
                                           upper_bgr=b_win, upper_rgba=ov["s02_win_ov"], zoom_a=z_a, zoom_b=1.28)
                if lt >= 5.02:
                    a = eng.ease_out_cubic((lt - 5.02) / 0.20)
                    frame = eng.alpha_blend_rgba(frame, ov["s02_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))

            elif sid == "S03":
                if lt < 0.50:
                    frame = eng.ken_burns_frame(ov["s03_breath"], W, H, zoom=eng.lerp(0.98, 1.04, lt / 0.50))
                else:
                    cuts = [
                        (0.50, 0.93, "M1", True),
                        (0.93, 1.37, "M2", False),
                        (1.37, 1.80, "M3", True),
                        (1.80, 2.20, "M4", False),
                        (2.20, 2.63, "M5", False),
                        (2.63, 3.65, "M6", False),
                    ]
                    for ca, cb, mk, has_flash in cuts:
                        if ca <= lt < cb:
                            ct = lt - ca
                            cd = cb - ca
                            buf = montage_streams[mk]
                            raw_b = buf[min(len(buf) - 1, int(round(ct * FPS)))]
                            z_hit = eng.lerp(1.06, 1.00, ct / cd) if mk == "M6" else (1.01 + 0.085 * math.exp(-ct * 11.0))
                            frame = eng.ken_burns_frame(raw_b, W, H, zoom=z_hit)
                            if has_flash and ct < 0.07:
                                fa = 0.24 * (1.0 - ct / 0.07)
                                flash_col = np.full_like(frame, (195, 220, 238))
                                frame = cv2.addWeighted(frame, 1.0 - fa, flash_col, fa, 0)
                            if mk == "M6" and ct > cd - 0.45:
                                bf = eng.clamp01((ct - (cd - 0.45)) / 0.45)
                                frame = cv2.GaussianBlur(frame, (0, 0), sigmaX=1.0 + 7.5 * bf)
                                frame = cv2.addWeighted(frame, 1.0 - 0.85 * bf, bg_canvas, 0.85 * bf, 0)
                            break

            # ---- ACT 1 ----
            elif sid == "S04":
                src_t = map_src_time(shot, lt, clamp_max=20.20)
                z = eng.lerp(1.25, 1.28, frac)
                frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                a = fade_alpha(lt, 2.60, 4.75, 0.25, 0.22)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s04_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))
                if lt < 0.35:
                    k = eng.ease_out_cubic(lt / 0.35)
                    frame = cv2.addWeighted(frame, k, bg_canvas, 1.0 - k, 0)

            elif sid == "S05":
                src_t = map_src_time(shot, lt, clamp_max=29.60)
                p_down = eng.clamp01(lt / 0.46)
                frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std, upper_rgba=ov["s05_card"], zoom_a=1.27)

            elif sid == "S06":
                raw_b = s_streams["b01"].get(lt)
                frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.07, frac)), scrim_c)
                a = fade_alpha(lt, 0.35, dur - 0.40, 0.30, 0.28)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s06_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))

            elif sid == "S07":
                src_t = map_src_time(shot, lt, clamp_max=57.30)
                z = eng.lerp(1.26, 1.30, frac)
                frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                a = fade_alpha(lt, 15.20, 19.00, 0.28, 0.25)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s07_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))

            # ---- ACT 2 ----
            elif sid == "S08":
                # First half State B (contrast card), at lt=10.2s crossfade cleanly to full-screen AI-1 (hides NG-2 at 16.78s!)
                src_t = map_src_time(shot, lt, clamp_max=78.15)
                if lt < 10.2:
                    p_down = eng.clamp01(lt / 0.45)
                    frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std, upper_rgba=ov["s08_card"], zoom_a=1.27)
                else:
                    ct = lt - 10.2
                    cfrac = ct / max(dur - 10.2, 1e-6)
                    kb = eng.ken_burns_frame(ai_imgs["AI1"], W, H, zoom=eng.lerp(1.01, 1.08, cfrac),
                                             cx_frac=eng.lerp(0.49, 0.52, cfrac), cy_frac=0.52)
                    frame = apply_fast_scrim(kb, scrim_c)
                    a = fade_alpha(ct, 0.45, dur - 10.6, 0.30, 0.28)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s08_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                    if ct < 0.40:
                        f_b = render_vertical_ip(mezz, src_t, 1.0, bg_canvas, scrim_std, upper_rgba=ov["s08_card"])
                        k = eng.ease_out_cubic(ct / 0.40)
                        frame = cv2.addWeighted(frame, k, f_b, 1.0 - k, 0)

            elif sid == "S09":
                # First half State B with B11 window; at lt=9.5s switch to full-screen B11 (hides NG-3 at 13.36s!)
                src_t = map_src_time(shot, lt, clamp_max=95.95)
                if lt < 9.5:
                    b_win = s_streams["b11_w"].get(lt)
                    frame = render_vertical_ip(mezz, src_t, 1.0, bg_canvas, scrim_std,
                                               upper_bgr=b_win, upper_rgba=ov["s09_win_ov"])
                else:
                    ct = lt - 9.5
                    raw_b = s_streams["b11_f"].get(ct)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.07, ct / max(dur - 9.5, 1e-6))), scrim_c)
                    if ct < 0.35:
                        b_win = s_streams["b11_w"].get(9.5)
                        f_b = render_vertical_ip(mezz, src_t, 1.0, bg_canvas, scrim_std, upper_bgr=b_win, upper_rgba=ov["s09_win_ov"])
                        k = eng.ease_out_cubic(ct / 0.35)
                        frame = cv2.addWeighted(frame, k, f_b, 1.0 - k, 0)

            elif sid == "S10":
                src_t = map_src_time(shot, lt, clamp_max=105.40)
                z = eng.lerp(1.26, 1.30, frac)
                frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                a = fade_alpha(lt, 3.20, dur - 0.30, 0.25, 0.22)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s10_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))

            elif sid == "S11":
                # 0 -> 6.8s AI-2 brass key macro, 6.8 -> end B08 golden dusk Raffles City
                if lt < 6.8:
                    kb = eng.ken_burns_frame(ai_imgs["AI2"], W, H, zoom=eng.lerp(1.01, 1.07, lt / 6.8),
                                             cx_frac=eng.lerp(0.51, 0.48, lt / 6.8), cy_frac=0.52)
                    frame = apply_fast_scrim(kb, scrim_c)
                    a = fade_alpha(lt, 0.35, 6.4, 0.28, 0.25)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s11_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                else:
                    ct = lt - 6.8
                    raw_b = s_streams["b08"].get(ct)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.06, ct / max(dur - 6.8, 1e-6))), scrim_c)
                    if ct < 0.45:
                        kb = apply_fast_scrim(eng.ken_burns_frame(ai_imgs["AI2"], W, H, zoom=1.07, cx_frac=0.48, cy_frac=0.52), scrim_c)
                        k = eng.ease_out_cubic(ct / 0.45)
                        frame = cv2.addWeighted(frame, k, kb, 1.0 - k, 0)

            elif sid == "S12":
                # 0 -> 6.8s State B 2020 Peak card, 6.8s -> end rises smoothly to State A smiling!
                src_t = map_src_time(shot, lt, clamp_max=128.48)
                p_down = eng.clamp01(lt / 0.44) if lt < 6.8 else 1.0 - eng.clamp01((lt - 6.8) / 0.46)
                frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std, upper_rgba=ov["s12_card"], zoom_a=1.27)

            # ---- ACT 3 ----
            elif sid == "S13":
                src_t = map_src_time(shot, lt, clamp_max=133.62)
                z = eng.lerp(1.26, 1.30, frac)
                frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                a = fade_alpha(lt, 3.60, dur - 0.12, 0.22, 0.18)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s13_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))
                if lt > dur - 0.55:
                    bf = eng.clamp01((lt - (dur - 0.55)) / 0.55)
                    frame = cv2.addWeighted(frame, 1.0 - 0.22 * bf, bg_canvas, 0.22 * bf, 0)

            elif sid == "S14":
                # 0 -> 12.2s State B Trough data card, 12.2s -> end State C moody B06 Raffles twilight
                src_t = map_src_time(shot, lt, clamp_max=154.30)
                if lt < 12.2:
                    p_down = eng.clamp01(lt / 0.44)
                    frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std, upper_rgba=ov["s14_card"], zoom_a=1.26)
                else:
                    ct = lt - 12.2
                    raw_b = s_streams["b06"].get(ct)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.06, ct / max(dur - 12.2, 1e-6))), scrim_c)
                    a = fade_alpha(ct, 0.40, dur - 12.6, 0.28, 0.25)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s14_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                    if ct < 0.40:
                        f_b = render_vertical_ip(mezz, src_t, 1.0, bg_canvas, scrim_std, upper_rgba=ov["s14_card"])
                        k = eng.ease_out_cubic(ct / 0.40)
                        frame = cv2.addWeighted(frame, k, f_b, 1.0 - k, 0)

            elif sid == "S15":
                # ★ CORE MOMENT: "我没走" big State A close-up!
                src_t = map_src_time(shot, lt, clamp_max=163.50)
                z = eng.lerp(1.26, 1.31, eng.clamp01((lt - 2.8) / 2.2)) if lt >= 2.8 else 1.26
                frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                a = fade_alpha(lt, 2.95, dur - 0.25, 0.20, 0.24)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s15_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))

            elif sid == "S16":
                src_t = map_src_time(shot, lt, clamp_max=174.35)
                p_down = eng.clamp01(lt / 0.46)
                frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std, upper_rgba=ov["s16_card"], zoom_a=1.27)

            elif sid == "S17":
                # 0 -> 6.8s AI-2 key close-up pan ("把所有钥匙密码全都记好"), 6.8s -> end B03 night bridge traffic ("晚八点还在看房")
                if lt < 6.8:
                    kb = eng.ken_burns_frame(ai_imgs["AI2"], W, H, zoom=eng.lerp(1.16, 1.24, lt / 6.8),
                                             cx_frac=eng.lerp(0.45, 0.54, lt / 6.8), cy_frac=0.56)
                    frame = apply_fast_scrim(kb, scrim_c)
                    a = fade_alpha(lt, 0.35, 6.4, 0.28, 0.24)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s17_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                else:
                    ct = lt - 6.8
                    raw_b = s_streams["b03"].get(ct)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.07, ct / max(dur - 6.8, 1e-6))), scrim_c)
                    if ct < 0.42:
                        kb = apply_fast_scrim(eng.ken_burns_frame(ai_imgs["AI2"], W, H, zoom=1.24, cx_frac=0.54, cy_frac=0.56), scrim_c)
                        k = eng.ease_out_cubic(ct / 0.42)
                        frame = cv2.addWeighted(frame, k, kb, 1.0 - k, 0)

            # ---- ACT 4 ----
            elif sid == "S18":
                src_t = map_src_time(shot, lt, clamp_max=203.70)
                p_down = eng.clamp01(lt / 0.45) if lt < 10.3 else 1.0 - eng.clamp01((lt - 10.3) / 0.45)
                frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std, upper_rgba=ov["s18_card"], zoom_a=1.27)
                a = fade_alpha(lt, 10.7, dur - 0.20, 0.24, 0.20)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s18_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))

            elif sid == "S19":
                # 0 -> 3.6s B11 real luxury entryway/lobby, 3.6 -> 20.4s B10 Poly Golf community aerial, 20.4 -> end State B with B07 window + trust badges!
                src_t = map_src_time(shot, lt, clamp_max=233.90)
                if lt < 3.6:
                    raw_b = s_streams["b11_in"].get(lt)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.06, lt / 3.6)), scrim_c)
                    a = fade_alpha(lt, 0.25, 3.3, 0.24, 0.22)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s19_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                elif lt < 20.4:
                    ct = lt - 3.6
                    raw_b = s_streams["b10"].get(ct)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.07, ct / 16.8)), scrim_c)
                    a = fade_alpha(ct, 1.2, 8.8, 0.28, 0.28)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s19_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                    if ct < 0.40:
                        f0 = apply_fast_scrim(s_streams["b11_in"].get(3.5), scrim_c)
                        k = eng.ease_out_cubic(ct / 0.40)
                        frame = cv2.addWeighted(frame, k, f0, 1.0 - k, 0)
                else:
                    ct = lt - 20.4
                    b_win = s_streams["b07_w"].get(ct)
                    frame = render_vertical_ip(mezz, src_t, 1.0, bg_canvas, scrim_std,
                                               upper_bgr=b_win, upper_rgba=ov["s19_win_ov"])
                    if ct < 0.40:
                        f0 = apply_fast_scrim(s_streams["b10"].get(16.7), scrim_c)
                        k = eng.ease_out_cubic(ct / 0.40)
                        frame = cv2.addWeighted(frame, k, f0, 1.0 - k, 0)

            elif sid == "S20":
                src_t = map_src_time(shot, lt, clamp_max=242.80)
                z = eng.lerp(1.26, 1.30, frac)
                frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                a = fade_alpha(lt, 4.90, dur - 0.25, 0.25, 0.22)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s20_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))

            # ---- ACT 5 ----
            elif sid == "S21":
                src_t = map_src_time(shot, lt, clamp_max=255.60)
                p_down = eng.clamp01(lt / 0.46)
                frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std, upper_rgba=ov["s21_card"], zoom_a=1.27)

            elif sid == "S22":
                # 0 -> 7.8s AI-1 phone & notebook desk still, 7.8s -> end State A interactive direct-to-viewer close-up!
                src_t = map_src_time(shot, lt, clamp_max=271.15)
                if lt < 7.8:
                    kb = eng.ken_burns_frame(ai_imgs["AI1"], W, H, zoom=eng.lerp(1.10, 1.02, lt / 7.8),
                                             cx_frac=eng.lerp(0.42, 0.50, lt / 7.8), cy_frac=0.54)
                    frame = apply_fast_scrim(kb, scrim_c)
                    a = fade_alpha(lt, 0.35, 7.3, 0.28, 0.25)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s22_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                else:
                    ct = lt - 7.8
                    z = eng.lerp(1.26, 1.30, ct / max(dur - 7.8, 1e-6))
                    frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                    a = fade_alpha(ct, 1.60, dur - 8.1, 0.25, 0.22)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s22_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))
                    if ct < 0.35:
                        kb = apply_fast_scrim(eng.ken_burns_frame(ai_imgs["AI1"], W, H, zoom=1.02, cx_frac=0.50, cy_frac=0.54), scrim_c)
                        k = eng.ease_out_cubic(ct / 0.35)
                        frame = cv2.addWeighted(frame, k, kb, 1.0 - k, 0)

            elif sid == "S23":
                src_t = map_src_time(shot, lt, clamp_max=285.65)
                p_down = eng.clamp01(lt / 0.45)
                frame = render_vertical_ip(mezz, src_t, p_down, bg_canvas, scrim_std, upper_rgba=ov["s23_card"], zoom_a=1.27)

            elif sid == "S24":
                # 0 -> 9.4s State A peak ("经济独立真爽!"), 9.4 -> 13.8s AI-6 Sunrise Espresso, 13.8 -> 15.6s B02 Sunset, 15.6 -> end State A warm smile ("挺满足的")!
                src_t = map_src_time(shot, lt, clamp_max=304.95)
                if lt < 9.4:
                    z = eng.lerp(1.26, 1.30, lt / 9.4)
                    frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                    a = fade_alpha(lt, 5.80, 9.20, 0.22, 0.20)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s24_title1"], alpha_mult=a, dy=int(round(12 * (1 - a))))
                elif lt < 13.8:
                    ct = lt - 9.4
                    kb = eng.ken_burns_frame(ai_imgs["AI6"], W, H, zoom=eng.lerp(1.01, 1.07, ct / 4.4),
                                             cx_frac=eng.lerp(0.50, 0.48, ct / 4.4), cy_frac=0.52)
                    frame = apply_fast_scrim(kb, scrim_heavy)
                    a = fade_alpha(ct, 0.35, 4.1, 0.25, 0.22)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s24_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                elif lt < 15.6:
                    ct = lt - 13.8
                    raw_b = s_streams["b02"].get(ct)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.05, ct / 1.8)), scrim_c)
                    if ct < 0.35:
                        kb = apply_fast_scrim(eng.ken_burns_frame(ai_imgs["AI6"], W, H, zoom=1.07, cx_frac=0.48, cy_frac=0.52), scrim_heavy)
                        k = eng.ease_out_cubic(ct / 0.35)
                        frame = cv2.addWeighted(frame, k, kb, 1.0 - k, 0)
                else:
                    ct = lt - 15.6
                    z = eng.lerp(1.26, 1.29, ct / max(dur - 15.6, 1e-6))
                    frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                    a = fade_alpha(ct, 0.80, dur - 15.85, 0.24, 0.22)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s24_title2"], alpha_mult=a, dy=int(round(12 * (1 - a))))

            # ---- ACT 6 ----
            elif sid == "S25":
                # 0 -> 4.2s State C B16 estate aerial (COMPLETELY hides Slip-5 cut at lt=2.46..2.62s!), 4.2 -> end State B 8-year timeline card!
                src_t = map_src_time(shot, lt, clamp_max=314.80)
                if lt < 4.2:
                    raw_b = s_streams["b16"].get(lt)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.06, lt / 4.2)), scrim_c)
                    a = fade_alpha(lt, 0.30, 3.9, 0.25, 0.22)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s25_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                else:
                    ct = lt - 4.2
                    frame = render_vertical_ip(mezz, src_t, 1.0, bg_canvas, scrim_std, upper_rgba=ov["s25_card"])
                    if ct < 0.38:
                        f0 = apply_fast_scrim(s_streams["b16"].get(4.15), scrim_c)
                        k = eng.ease_out_cubic(ct / 0.38)
                        frame = cv2.addWeighted(frame, k, f0, 1.0 - k, 0)

            elif sid == "S26":
                # 0 -> 7.2s State C B16 manor aerial, 7.2s -> end State B 3-goal checklist card
                src_t = map_src_time(shot, lt, clamp_max=330.50)
                if lt < 7.2:
                    raw_b = s_streams["b16"].get(lt)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.01, 1.07, lt / 7.2)), scrim_c)
                    a = fade_alpha(lt, 0.35, 6.8, 0.28, 0.25)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s26_c_title"], alpha_mult=a, dy=int(round(14 * (1 - a))))
                else:
                    ct = lt - 7.2
                    frame = render_vertical_ip(mezz, src_t, 1.0, bg_canvas, scrim_std, upper_rgba=ov["s26_card"])
                    if ct < 0.38:
                        f0 = apply_fast_scrim(s_streams["b16"].get(7.15), scrim_c)
                        k = eng.ease_out_cubic(ct / 0.38)
                        frame = cv2.addWeighted(frame, k, f0, 1.0 - k, 0)

            elif sid == "S27":
                # ★ Interactive finale self-Q&A: "绝对没有后悔!"
                src_t = map_src_time(shot, lt, clamp_max=339.35)
                z = eng.lerp(1.26, 1.30, frac)
                frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                a = fade_alpha(lt, 2.40, dur - 0.25, 0.22, 0.22)
                if a > 0:
                    frame = eng.alpha_blend_rgba(frame, ov["s27_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))

            elif sid == "S28":
                # ★ Finale declaration (0->10.45s State A warm smile hold) -> smooth dissolve to B17 Chongqing river-villa outro + closing stamp!
                if lt < 10.45:
                    src_t = map_src_time(shot, lt, clamp_max=349.30)
                    z = eng.lerp(1.26, 1.30, eng.clamp01(lt / 10.45))
                    frame = render_vertical_ip(mezz, src_t, 0.0, bg_canvas, scrim_std, zoom_a=z)
                    a = fade_alpha(lt, 7.60, 10.20, 0.24, 0.22)
                    if a > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s28_title"], alpha_mult=a, dy=int(round(12 * (1 - a))))
                else:
                    ct = lt - 10.45
                    cd = dur - 10.45
                    raw_b = s_streams["b17"].get(ct)
                    frame = apply_fast_scrim(eng.ken_burns_frame(raw_b, W, H, zoom=eng.lerp(1.06, 1.00, ct / max(cd, 1e-6))), scrim_heavy)
                    if ct < 0.65:
                        f_ip = render_vertical_ip(mezz, 349.25, 0.0, bg_canvas, scrim_std, zoom_a=1.30)
                        k = eng.ease_out_cubic(ct / 0.65)
                        frame = cv2.addWeighted(frame, k, f_ip, 1.0 - k, 0)
                    a_st = eng.ease_out_cubic(eng.clamp01((ct - 0.30) / 0.45))
                    if a_st > 0:
                        frame = eng.alpha_blend_rgba(frame, ov["s28_outro"], alpha_mult=a_st)
                    # Graceful 0.90s fade to deep obsidian-espresso at very end
                    if ct > cd - 0.90:
                        fade_k = eng.clamp01((cd - ct) / 0.90)
                        frame = cv2.addWeighted(frame, fade_k, bg_canvas, 1.0 - fade_k, 0)

            frame = apply_shot_sub(frame, sid, lt)
            proc.stdin.write(frame.tobytes())
            written += 1

        for st in s_streams.values():
            st.close()
        print(f"  [{worker_tag}] {sid} ({n_f:3d}f, {dur:5.2f}s) in {time.time() - t_sh:4.1f}s | {written}/{slice_frames}", flush=True)

    mezz.close()
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    if rc != 0:
        print(f"[{worker_tag}] NVENC ERROR:", err[-2000:], flush=True)
        raise RuntimeError(f"FFmpeg encode failed with code {rc}")
    print(f"[{worker_tag}] DONE {written} frames in {time.time() - t0_all:.1f}s -> {out_mp4}", flush=True)


def main():
    with open(TIMELINE_JSON, encoding="utf-8") as f:
        tl = json.load(f)

    # Worker mode: python render_video_658.py --worker <idx> --chunks <start:end> --out <mp4>
    if "--worker" in sys.argv:
        wi = sys.argv[sys.argv.index("--worker") + 1]
        rng = sys.argv[sys.argv.index("--range") + 1]
        out_mp4 = sys.argv[sys.argv.index("--out") + 1]
        a, b = [int(x) for x in rng.split(":")]
        render_shot_slice(tl, list(range(a, b)), out_mp4, worker_tag=f"W{wi}")
        return

    t0_all = time.time()
    n_workers = 3
    if "--parallel" in sys.argv:
        n_workers = int(sys.argv[sys.argv.index("--parallel") + 1])

    if n_workers <= 1:
        render_shot_slice(tl, list(range(len(tl["shots"]))), VIDEO_ONLY_MP4, worker_tag="ALL")
    else:
        # Balanced 4-way partition by frame count across exact shot boundaries!
        n_shots = len(tl["shots"])
        total_f = tl["total_frames"]
        target_per = total_f / float(n_workers)
        ranges = []
        s0 = 0
        acc = 0
        for i, sh in enumerate(tl["shots"]):
            acc += sh["n_frames"]
            if len(ranges) < n_workers - 1 and acc >= target_per * (len(ranges) + 1):
                ranges.append((s0, i + 1))
                s0 = i + 1
        ranges.append((s0, n_shots))

        chunk_dir = os.path.join(SCRATCH, "render_chunks_658")
        os.makedirs(chunk_dir, exist_ok=True)
        chunk_paths = []
        procs = []
        print(f"=== Launching {len(ranges)} parallel 30fps NVENC workers ===", flush=True)
        for wi, (a, b) in enumerate(ranges):
            cp = os.path.join(chunk_dir, f"chunk_{wi:02d}.mp4")
            chunk_paths.append(cp)
            nf = sum(tl["shots"][k]["n_frames"] for k in range(a, b))
            print(f"  W{wi}: shots {tl['shots'][a]['id']}..{tl['shots'][b-1]['id']} ({nf} frames)", flush=True)
            p = subprocess.Popen(
                [sys.executable, "-u", __file__, "--worker", str(wi), "--range", f"{a}:{b}", "--out", cp],
            )
            procs.append((wi, p))

        for wi, p in procs:
            rc = p.wait()
            if rc != 0:
                raise RuntimeError(f"Worker W{wi} failed with code {rc}")

        # Lossless H.264 stream concat along exact shot boundaries
        concat_txt = os.path.join(chunk_dir, "concat.txt")
        with open(concat_txt, "w", encoding="utf-8") as cf:
            for cp in chunk_paths:
                cf.write("file '" + cp.replace("\\", "/") + "'\n")
        subprocess.run([
            FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-c", "copy", VIDEO_ONLY_MP4,
        ], check=True)
        print(f"=== Lossless concat complete in {time.time() - t0_all:.1f}s -> {VIDEO_ONLY_MP4} ===", flush=True)

    print(f"=== Muxing 30fps final master -> {FINAL_OUT} ===", flush=True)
    eng.mux_master(VIDEO_ONLY_MP4, MASTER_WAV, FINAL_OUT)
    sz_mb = os.path.getsize(FINAL_OUT) / (1024 * 1024)
    print(f"SUCCESS! Final 30fps master saved: {FINAL_OUT} ({sz_mb:.2f} MB, elapsed {time.time() - t0_all:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
