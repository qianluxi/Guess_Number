# -*- coding: utf-8 -*-
"""动效与界面状态：与玩法无关的动画都收在这里。

包括：背景光斑装饰、彩纸、烟花粒子、冲击波圆环，以及统筹所有
动画状态的 UIState（按钮悬停/按压、数字弹跳、提示淡入淡出、
胜利庆祝时间线等）。
"""

import math
import random

import pygame

from guess_game import settings as S
from guess_game.widgets import (
    star_points,
    draw_circle_alpha,
    ease_out_cubic,
    draw_ring_alpha,
    make_glow,
)

# ---------- 背景装饰（柔和光斑，避开文字区域） ----------
class Orb:
    """一块缓慢漂浮的虚化光斑。"""

    def __init__(self, sprite, base_x, base_y, speed, amp_x, amp_y, phase):
        self.sprite = sprite
        self.base_x = base_x
        self.base_y = base_y
        self.speed = speed
        self.amp_x = amp_x
        self.amp_y = amp_y
        self.phase = phase

    def draw(self, surface, t):
        x = self.base_x + math.sin(t * self.speed + self.phase) * self.amp_x
        y = self.base_y + math.cos(t * self.speed * 0.7 + self.phase) * self.amp_y
        surface.blit(self.sprite, self.sprite.get_rect(center=(x, y)))


def make_decorations():
    items = []
    palette = [
        (make_glow((255, 205, 188), 62, 26), (620, 300)),
        (make_glow((255, 225, 160), 50, 24), (70, 560)),
        (make_glow((180, 224, 214), 68, 26), (660, 640)),
        (make_glow((204, 198, 244), 56, 24), (60, 880)),
        (make_glow((255, 208, 220), 46, 22), (690, 900)),
        (make_glow((230, 216, 250), 42, 22), (560, 250)),
    ]
    for i, (spr, (bx, by)) in enumerate(palette):
        items.append(Orb(spr, bx, by, 0.18 + i * 0.03, 8, 5, i * 1.1))
    return items


DECOR = make_decorations()

# ---------- 胜利庆祝粒子 ----------
CONFETTI_COLORS = [S.CORAL, S.AMBER, S.GRAPE, S.TEAL, S.SUCCESS, (255, 140, 180)]


def _make_confetti_sprites():
    sp = {}
    for c in CONFETTI_COLORS:
        r = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.rect(r, c, (1, 1, 8, 8), border_radius=2)
        sp[(c, "rect")] = r
        st = pygame.Surface((18, 18), pygame.SRCALPHA)
        pygame.draw.polygon(st, c, star_points(9, 9, 7, 3))
        sp[(c, "star")] = st
        ci = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.circle(ci, c, (6, 6), 5)
        sp[(c, "circle")] = ci
    return sp


CONFETTI_SPRITES = _make_confetti_sprites()


class Confetti:
    """从上往下飘落的彩纸（带摇摆与旋转）。"""

    __slots__ = ("x", "y", "vx", "vy", "color", "shape", "rot", "vr", "phase", "sway")

    def __init__(self):
        self.x = random.uniform(0, S.WINDOW_WIDTH)
        self.y = random.uniform(-60, -10)
        self.vx = random.uniform(-30, 30)
        self.vy = random.uniform(90, 230)
        self.color = random.choice(CONFETTI_COLORS)
        self.shape = random.choice(["rect", "star", "circle"])
        self.rot = random.uniform(0, math.tau)
        self.vr = random.uniform(-6, 6)
        self.phase = random.uniform(0, math.tau)
        self.sway = random.uniform(0.5, 1.5)

    def update(self, dt):
        self.phase += dt * self.sway * 2
        self.x += (self.vx + math.sin(self.phase) * 45) * dt
        self.y += self.vy * dt
        self.vy += 120 * dt
        self.rot += self.vr * dt

    def draw(self, surface):
        spr = CONFETTI_SPRITES[(self.color, self.shape)]
        if self.shape == "circle":
            surface.blit(spr, spr.get_rect(center=(int(self.x), int(self.y))))
        else:
            rot = pygame.transform.rotate(spr, math.degrees(self.rot))
            surface.blit(rot, rot.get_rect(center=(int(self.x), int(self.y))))


def spawn_confetti(count=110):
    return [Confetti() for _ in range(count)]


class BurstParticle:
    """胜利时从中心向外爆开的烟花粒子。"""

    __slots__ = ("x", "y", "vx", "vy", "color", "size", "ttl", "life", "shape", "rot")

    def __init__(self, x, y):
        ang = random.uniform(0, math.tau)
        speed = random.uniform(180, 640)
        self.x = x
        self.y = y
        self.vx = math.cos(ang) * speed
        self.vy = math.sin(ang) * speed - 90
        self.color = random.choice(CONFETTI_COLORS)
        self.size = random.uniform(3, 7)
        self.ttl = random.uniform(0.6, 1.3)
        self.life = 0.0
        self.shape = random.choice(["circle", "star", "rect"])
        self.rot = random.uniform(0, math.tau)

    @property
    def alive(self):
        return self.life < self.ttl

    def update(self, dt):
        self.life += dt
        self.vy += 430 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rot += 9 * dt

    def draw(self, surface):
        k = 1 - self.life / self.ttl
        if self.shape == "circle":
            draw_circle_alpha(surface, self.color, (int(self.x), int(self.y)),
                              max(1, int(self.size * k + 1)), int(255 * k))
        else:
            spr = CONFETTI_SPRITES[(self.color, self.shape)].copy()
            try:
                spr.set_alpha(int(255 * k))
            except Exception:
                pass
            rot = pygame.transform.rotate(spr, math.degrees(self.rot))
            surface.blit(rot, rot.get_rect(center=(int(self.x), int(self.y))))


class Ring:
    """胜利时扩散的冲击波圆环。"""

    __slots__ = ("cx", "cy", "life", "ttl", "max_r", "width")

    def __init__(self, center, ttl, max_r=290, width=6):
        self.cx, self.cy = center
        self.life = 0.0
        self.ttl = ttl
        self.max_r = max_r
        self.width = width

    @property
    def alive(self):
        return self.life < self.ttl

    def update(self, dt):
        self.life += dt

    def draw(self, surface):
        k = min(1.0, self.life / self.ttl)
        r = int(18 + (self.max_r - 18) * ease_out_cubic(k))
        draw_ring_alpha(surface, S.CORAL, (self.cx, self.cy), r, self.width, int(130 * (1 - k)))


# ---------- 界面动画状态 ----------
class UIState:
    """所有"与玩法无关"的动画状态，统一在 update() 中推进。"""

    def __init__(self):
        self.t = 0.0
        self.btn_hover = {}
        self.btn_press = {}
        self.pops = [0] * 4
        self.toast_alpha = 0.0
        self.toast_text = ""
        self.toast_color = S.RESULT_COLOR
        self.confetti = []
        self.burst = []
        self.rings = []
        self.flash = 0.0
        self.win_time = 0.0
        self.win_card_anim = 0.0

    def start_win(self, secret):
        """胜利庆祝：烟花爆破 + 冲击波 + 闪光 + 彩纸。"""
        self.win_time = 0.0
        self.win_card_anim = 0.0
        self.confetti = spawn_confetti(120)
        cx, cy = S.WINDOW_WIDTH // 2, S.INPUT_CARD.centery
        self.burst = [BurstParticle(cx, cy) for _ in range(52)]
        self.rings = [Ring((cx, cy), 0.35), Ring((cx, cy), 0.55), Ring((cx, cy), 0.85)]
        self.flash = 0.28

    def update(self, dt, mouse_pos, game):
        self.t += dt
        ids = [t for _, t in S.get_key_rects()] + ["确定", "restart", "mute"]
        for b in ids:
            rect = S.btn_rect(b)
            target = 1.0 if rect.collidepoint(mouse_pos) else 0.0
            cur = self.btn_hover.get(b, 0.0)
            self.btn_hover[b] = cur + (target - cur) * min(1.0, dt * 14)
            p = self.btn_press.get(b, 0.0)
            self.btn_press[b] = max(0.0, p - dt * 6)
        for i in range(4):
            if self.pops[i] > 0:
                self.pops[i] -= 1
        target_a = 1.0 if game.message else 0.0
        self.toast_alpha += (target_a - self.toast_alpha) * min(1.0, dt * 10)
        if abs(target_a - self.toast_alpha) < 0.02:
            self.toast_alpha = target_a
        if game.message:
            # 缓存文本与颜色，消息消失后仍可完成淡出动画
            self.toast_text = game.message
            self.toast_color = game.msg_color
        for p in self.confetti:
            p.update(dt)
        self.confetti = [p for p in self.confetti if p.y < S.WINDOW_HEIGHT + 30]

        if game.win:
            self.win_time += dt
            self.win_card_anim = min(1.0, self.win_card_anim + dt * 2.0)
        else:
            if self.burst or self.rings or self.flash or self.confetti:
                self.burst.clear()
                self.rings.clear()
                self.flash = 0.0
                self.confetti.clear()
            self.win_time = 0.0
            self.win_card_anim = 0.0

        self.flash = max(0.0, self.flash - dt)
        for p in self.burst:
            p.update(dt)
        self.burst = [p for p in self.burst if p.alive]
        for ring in self.rings:
            ring.update(dt)
        self.rings = [r for r in self.rings if r.alive]
