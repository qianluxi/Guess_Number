# -*- coding: utf-8 -*-
"""基础 UI 组件：可复用的绘制单元。

包括：颜色插值、圆角矩形、透明叠加、星星/对勾、缓动函数、
渐变/光斑/噪点/阴影的生成、整体背景、卡片与按钮组件。
这里的函数都只做"绘制"，不修改任何游戏状态。
"""

import math
import random

import pygame

from guess_game import settings as S
from guess_game.fonts import key_font, chip_font

# ---------- 颜色与数值工具 ----------
def lerp_color(a, b, k):
    """在两个 RGB 颜色之间线性插值，k 取值 0~1。"""
    k = max(0.0, min(1.0, k))
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def ease_out_cubic(x):
    return 1 - (1 - x) ** 3


def ease_out_back(x):
    """带一点回弹的缓出，适合弹跳入场动画。"""
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ---------- 基础绘制 ----------
def draw_rounded_rect(surface, color, rect, radius):
    pygame.draw.rect(surface, color, rect, border_radius=radius)


def draw_rounded_rect_alpha(surface, color, rect, radius, alpha):
    """带透明度的圆角矩形（叠加到目标表面）。"""
    tmp = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(tmp, (*color, max(0, min(255, int(alpha)))), tmp.get_rect(), border_radius=radius)
    surface.blit(tmp, rect.topleft)


def draw_circle_alpha(surface, color, center, r, alpha):
    tmp = pygame.Surface((int(r) * 2 + 2, int(r) * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(tmp, (*color, max(0, min(255, int(alpha)))), (int(r) + 1, int(r) + 1), int(r))
    surface.blit(tmp, (center[0] - int(r) - 1, center[1] - int(r) - 1))


def draw_ring_alpha(surface, color, center, r, width, alpha):
    """带透明度的空心圆环（冲击波效果用）。"""
    tmp = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(tmp, (*color, max(0, min(255, int(alpha)))),
                       (r + 1, r + 1), max(1, int(r)), max(1, int(width)))
    surface.blit(tmp, (center[0] - r - 1, center[1] - r - 1))


def star_points(cx, cy, r_out, r_in, points=5, rot=-math.pi / 2):
    """生成五角星顶点坐标。"""
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / points
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_checkmark(surface, color, center, size=10, width=5):
    x, y = center
    pygame.draw.lines(surface, color, False,
                      [(x - size, y), (x - size * 0.3, y + size * 0.65),
                       (x + size, y - size * 0.85)], width)


def make_badge():
    """主页左上角的小徽章：圆徽 + 五角星 + 彩带（暖白 × 珊瑚橙 × 葡萄紫主题）。

    一次性预渲染成带透明通道的 Surface，绘制时直接 blit，
    保证与整体 UI 的圆角/渐变/星形风格完全一致。
    """
    size = 84
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx, cy = 42, 34

    # 底部柔和投影：多层半透明圆模拟虚化边缘
    for i, a in enumerate((24, 42, 60, 76)):
        pygame.draw.circle(surf, (*S.SHADOW, a), (cx + 2, cy + 5 + i), max(2, 29 - i))

    # 外圈：葡萄紫，带描边
    pygame.draw.circle(surf, S.GRAPE, (cx, cy), 29)
    pygame.draw.circle(surf, S.GRAPE_DEEP, (cx, cy), 29, 2)
    # 中圈：白色过渡环
    pygame.draw.circle(surf, (255, 255, 255), (cx, cy), 23)
    # 内盘：珊瑚橙，带深色细描边
    pygame.draw.circle(surf, S.CORAL, (cx, cy), 17)
    pygame.draw.circle(surf, S.CORAL_DEEP, (cx, cy), 17, 1)

    # 内盘顶部高光（弧形反光）
    pygame.draw.arc(surf, (255, 255, 255, 150),
                    pygame.Rect(cx - 12, cy - 12, 24, 24), -2.5, -0.7, 3)

    # 中央五角星（琥珀色，加一圈提亮描边）
    pygame.draw.polygon(surf, S.AMBER, star_points(cx, cy, 8.5, 4.0))
    pygame.draw.polygon(surf, (255, 230, 170), star_points(cx, cy, 8.5, 4.0), 1)

    # 两侧小星光（四角星）
    pygame.draw.polygon(surf, (255, 255, 255), star_points(cx + 17, cy - 12, 3.8, 1.2, points=4))
    pygame.draw.polygon(surf, (255, 255, 255, 190), star_points(cx - 16, cy - 14, 2.7, 0.9, points=4))

    # 底部彩带：左珊瑚、右葡萄
    pygame.draw.polygon(surf, S.CORAL,
                        [(cx - 16, cy + 15), (cx - 2, cy + 19),
                         (cx - 9, cy + 43), (cx - 23, cy + 37)])
    pygame.draw.polygon(surf, S.GRAPE,
                        [(cx + 2, cy + 19), (cx + 16, cy + 15),
                         (cx + 23, cy + 37), (cx + 9, cy + 43)])
    # 彩带收口小结
    pygame.draw.circle(surf, S.CORAL_DEEP, (cx - 9, cy + 28), 2)
    pygame.draw.circle(surf, S.GRAPE_DEEP, (cx + 9, cy + 28), 2)
    return surf


BADGE = make_badge()


# ---------- 纹理与阴影 ----------
def make_gradient(top, bottom, w, h):
    """垂直渐变背景。"""
    surf = pygame.Surface((w, h))
    for y in range(h):
        k = y / max(1, h - 1)
        pygame.draw.line(surf, lerp_color(top, bottom, k), (0, y), (w, y))
    return surf


def make_glow(color, radius, alpha):
    """径向渐变光斑。"""
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -1):
        a = alpha * (1 - r / radius) ** 2
        pygame.draw.circle(s, (*color, int(a)), (radius, radius), r)
    return s


def make_noise(size=128, alpha_max=8):
    """极淡的颗粒质感纹理。"""
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    for x in range(size):
        for y in range(size):
            s.set_at((x, y), (0, 0, 0, random.randint(0, alpha_max)))
    return s


def make_shadow(w, h, radius, depth=7):
    """预渲染一张柔和卡片阴影。"""
    surf = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
    for i in range(depth, 0, -1):
        a = 6 + i * 3
        r = radius + (depth - i)
        pygame.draw.rect(surf, (*S.SHADOW, a),
                         (i, i + 5, w + 10 - 2 * i, h + 10 - 2 * i - 5),
                         border_radius=r)
    return surf


def _build_background():
    """拼装整张静态背景：渐变 + 光晕 + 噪点。"""
    bg = make_gradient(S.BG_TOP, S.BG_BOTTOM, S.WINDOW_WIDTH, S.WINDOW_HEIGHT)
    bg.blit(make_glow((255, 170, 140), 200, 34), (-100, -120))
    bg.blit(make_glow((160, 140, 245), 220, 30), (S.WINDOW_WIDTH - 280, S.WINDOW_HEIGHT - 300))
    noise = make_noise()
    for x in range(0, S.WINDOW_WIDTH, noise.get_width()):
        for y in range(0, S.WINDOW_HEIGHT, noise.get_height()):
            bg.blit(noise, (x, y))
    return bg


BG = _build_background()

# ---------- 卡片阴影资源 ----------
CARD_SHADOWS = {
    "input": make_shadow(S.INPUT_CARD.w, S.INPUT_CARD.h, 24),
    "keypad": make_shadow(S.KEYPAD_CARD.w, S.KEYPAD_CARD.h, 24),
    "submit": make_shadow(S.SUBMIT_RECT.w, S.SUBMIT_RECT.h, 24),
    "history": make_shadow(S.HISTORY_CARD.w, S.HISTORY_CARD.h, 22),
}
SLOT_SHADOW = make_shadow(S.DIGIT_W, S.DIGIT_H, 18)


def draw_card(surface, rect, radius=24, shadow=None):
    """白色圆角卡片：阴影 + 本体 + 描边 + 顶部高光。"""
    if shadow:
        surface.blit(shadow, (rect.x - 5, rect.y - 5))
    draw_rounded_rect(surface, S.CARD, rect, radius)
    pygame.draw.rect(surface, S.BORDER, rect, width=1, border_radius=radius)
    draw_rounded_rect_alpha(surface, (255, 255, 255),
                            pygame.Rect(rect.x + 12, rect.y + 2, rect.w - 24, 8), radius, 130)


# ---------- 按钮 ----------
def _make_mask(w, h, radius):
    """圆角矩形遮罩：用于把渐变纹理裁剪成按钮形状。"""
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, (255, 255, 255, 255), s.get_rect(), border_radius=radius)
    return s


def _make_grad_tile(top, bottom, h=256):
    """预渲染一张竖直渐变纹理（按钮背景用）。"""
    s = pygame.Surface((4, h), pygame.SRCALPHA)
    for y in range(h):
        c = lerp_color(top, bottom, y / (h - 1))
        pygame.draw.line(s, (*c, 255), (0, y), (3, y))
    return s


MASK_KEY = _make_mask(S.KEY_W, S.KEY_H, 18)
MASK_SUBMIT = _make_mask(S.SUBMIT_RECT.w - 12, S.SUBMIT_RECT.h - 12, 24)
MASK_RESTART = _make_mask(S.RESTART_RECT.w, S.RESTART_RECT.h, 22)


class BtnStyle:
    """按钮的视觉配置：渐变起止色、描边、文字颜色与字体。"""

    __slots__ = ("top", "bottom", "border", "border_hover", "text", "radius", "font", "tile")

    def __init__(self, top, bottom, border, border_hover, text, radius, font):
        self.top = top
        self.bottom = bottom
        self.border = border
        self.border_hover = border_hover
        self.text = text
        self.radius = radius
        self.font = font
        self.tile = _make_grad_tile(top, bottom)


# 数字键：白底墨字；功能键（清空/退格）：淡紫底紫字；提交：珊瑚渐变白字
STYLE_DIGIT = BtnStyle(
    (255, 255, 255), (246, 240, 246),
    (234, 227, 237), (255, 196, 182),
    S.INK, 18, key_font,
)
STYLE_FUNC = BtnStyle(
    (249, 247, 255), (235, 229, 250),
    (228, 221, 246), (204, 188, 244),
    S.GRAPE_DEEP, 18, key_font,
)
STYLE_SUBMIT = BtnStyle(
    (255, 148, 112), (255, 99, 76),
    (240, 90, 70), (255, 140, 112),
    (255, 255, 255), 24, chip_font,
)


def draw_btn(surface, rect, text, style, ui, btn_id, mask):
    """绘制一个带悬停/按压动画的渐变按钮。

    ui 负责提供 btn_hover / btn_press 两个 0~1 的动画值，
    本函数只负责把当前值画出来。
    """
    hover = ui.btn_hover.get(btn_id, 0.0)
    press = ui.btn_press.get(btn_id, 0.0)
    lift = int(round(hover * 2))
    sink = int(round(press * 3))
    r = rect.move(0, lift - sink)
    rad = min(style.radius, r.h // 2, r.w // 2)

    sh = r.move(0, 4 + sink)
    draw_rounded_rect_alpha(surface, S.SHADOW, sh, rad, 42 - int(16 * press))

    grad = pygame.transform.smoothscale(style.tile, (r.w, r.h))
    grad.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    surface.blit(grad, r.topleft)

    if hover > 0.01:
        draw_rounded_rect_alpha(surface, (255, 255, 255), r, rad, int(50 * hover))
    if press > 0.01:
        draw_rounded_rect_alpha(surface, (42, 30, 54), r, rad, int(38 * press))

    border = lerp_color(style.border, style.border_hover, hover)
    pygame.draw.rect(surface, border, r, width=1, border_radius=rad)
    draw_rounded_rect_alpha(surface, (255, 255, 255),
                            pygame.Rect(r.x + 10, r.y + 5, r.w - 20, 6), 3, 80)

    surf = style.font.render(text, True, style.text)
    surface.blit(surf, surf.get_rect(center=r.center))
