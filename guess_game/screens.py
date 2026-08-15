# -*- coding: utf-8 -*-
"""画面绘制：把游戏状态绘制成一帧完整界面。

本模块只负责"画"，不修改任何游戏状态；所有交互都在 main.py 处理。
draw_game() 是唯一入口，其它 draw_* 都是它的组成部分。
"""

import math

import pygame

from guess_game import settings as S
from guess_game import widgets as W
from guess_game import fonts as F
from guess_game import effects as E
from guess_game.audio import SFX


def draw_title(surface):
    parts = [("猜", S.INK), ("数字", S.CORAL), ("游戏", S.INK)]
    widths = [F.title_font.size(p)[0] for p, _ in parts]
    total = sum(widths) + 10 * (len(parts) - 1)
    x = S.WINDOW_WIDTH // 2 - total // 2
    for (p, c), w in zip(parts, widths):
        surf = F.title_font.render(p, True, c)
        surface.blit(surf, (x, S.TITLE_Y))
        x += w + 10

    sub = F.subtitle_font.render("猜一个 4 位不重复的数字小谜题", True, S.INK_SOFT)
    surface.blit(sub, sub.get_rect(center=(S.WINDOW_WIDTH // 2, S.SUBTITLE_Y)))


def draw_round_chip(surface, game):
    win = game.win
    w = 210 if not win else 150
    rect = pygame.Rect(0, S.ROUND_CHIP_Y, w, S.ROUND_CHIP_H)
    rect.centerx = S.WINDOW_WIDTH // 2
    W.draw_rounded_rect(surface, (255, 255, 255), rect, S.ROUND_CHIP_H // 2)
    pygame.draw.rect(surface, S.BORDER, rect, width=1, border_radius=S.ROUND_CHIP_H // 2)

    if win:
        pygame.draw.polygon(surface, S.AMBER, W.star_points(rect.x + 26, rect.centery, 9, 4.5))
        surf = F.chip_font.render("获胜啦", True, S.AMBER)
        surface.blit(surf, surf.get_rect(center=(rect.centerx + 10, rect.centery)))
        return

    W.draw_circle_alpha(surface, S.GRAPE, (rect.x + 26, rect.centery), 5, 230)
    pre = F.chip_font.render("第 ", True, S.INK_SOFT)
    num = F.chip_font.render(str(game.round), True, S.GRAPE_DEEP)
    post = F.chip_font.render(" 轮", True, S.INK_SOFT)
    tw = pre.get_width() + num.get_width() + post.get_width()
    x = rect.centerx - tw // 2
    y = rect.y + 7
    surface.blit(pre, (x, y))
    x += pre.get_width()
    surface.blit(num, (x, y))
    x += num.get_width()
    surface.blit(post, (x, y))


def draw_mute(surface, ui, mouse_pos):
    rect = S.MUTE_RECT
    hover = ui.btn_hover.get("mute", 0.0)
    press = ui.btn_press.get("mute", 0.0)
    W.draw_rounded_rect_alpha(surface, (255, 255, 255), rect.move(0, int(round(press * 2))), 22,
                              165 + int(70 * hover))
    border = W.lerp_color(S.BORDER, S.CORAL_SOFT, hover)
    pygame.draw.rect(surface, border, rect, width=1, border_radius=22)

    cx, cy = rect.centerx, rect.centery
    color = S.CORAL_DEEP if SFX.on else S.INK_SOFT
    pygame.draw.rect(surface, color, (cx - 10, cy - 6, 7, 12), border_radius=2)
    pygame.draw.polygon(surface, color, [(cx - 3, cy - 8), (cx + 4, cy - 13), (cx + 4, cy + 13), (cx - 3, cy + 8)])
    if SFX.on:
        for r in (7, 11):
            pygame.draw.arc(surface, color, pygame.Rect(cx + 2, cy - r, r * 2, r * 2), -0.85, 0.85, 2)
    else:
        pygame.draw.line(surface, S.ERROR_COLOR, (cx - 6, cy + 8), (cx + 11, cy - 9), 4)


def draw_input_card(surface, game, ui):
    rect = S.INPUT_CARD
    W.draw_card(surface, rect, 24, W.CARD_SHADOWS["input"])

    glow = 0.5 + 0.5 * math.sin(ui.t * 4)
    for i, r in enumerate(S.get_digit_slots()):
        surface.blit(W.SLOT_SHADOW, (r.x - 5, r.y - 5))
        ch = game.guess[i] if i < len(game.guess) else ""
        selected = i == game.selected_index

        if selected:
            W.draw_rounded_rect_alpha(surface, S.CORAL, r.inflate(10, 10), 22, int(20 + 28 * glow))
            W.draw_rounded_rect(surface, (255, 252, 249), r, 18)
            pygame.draw.rect(surface, S.CORAL, r, width=3, border_radius=18)
        else:
            W.draw_rounded_rect(surface, (255, 255, 255), r, 18)
            pygame.draw.rect(surface, S.BORDER if not ch else (240, 233, 243), r, width=2, border_radius=18)
            W.draw_rounded_rect_alpha(surface, S.SHADOW,
                                      pygame.Rect(r.x + 6, r.bottom - 5, r.w - 12, 3), 2, 26)

        if ch:
            pop = ui.pops[i]
            if pop > 0:
                s = 1 + 0.16 * (pop / S.POP_MAX)
                base = F.digit_pop_font.render(ch, True, S.INK)
                scaled = pygame.transform.smoothscale(
                    base,
                    (int(base.get_width() * s), int(base.get_height() * s)),
                )
                surface.blit(scaled, scaled.get_rect(center=r.center))
            else:
                surf = F.digit_font.render(ch, True, S.INK)
                surface.blit(surf, surf.get_rect(center=r.center))
        else:
            W.draw_circle_alpha(surface, S.INK_FAINT, r.center, 4, 210)

    # 胜利时：答案从第 1 位开始逐位点亮
    if game.win and ui.win_time > 0:
        for i, r in enumerate(S.get_digit_slots()):
            t_i = 0.10 + i * 0.18
            if ui.win_time < t_i:
                continue
            ch = str(game.secret[i])
            k = min(1.0, max(0.0, (ui.win_time - t_i) / 0.24))
            scale = W.ease_out_back(k)
            W.draw_rounded_rect_alpha(surface, S.CORAL, r.inflate(12, 12), 22, int(70 * k))
            W.draw_rounded_rect(surface, (255, 252, 249), r, 18)
            pygame.draw.rect(surface, S.CORAL, r, width=3, border_radius=18)
            base = F.digit_pop_font.render(ch, True, S.CORAL_DEEP)
            scaled = pygame.transform.smoothscale(
                base,
                (int(base.get_width() * scale), int(base.get_height() * scale)),
            )
            surface.blit(scaled, scaled.get_rect(center=r.center))

    hint = F.small_font.render("点击数字框可修改，每位数字不重复", True, S.INK_FAINT)
    surface.blit(hint, hint.get_rect(center=(S.INPUT_CARD.centerx, S.INPUT_CARD.y + 118)))


def draw_toast(surface, game, ui):
    if ui.toast_alpha < 0.01 or not ui.toast_text:
        return
    is_error = ui.toast_color == S.ERROR_COLOR
    border = S.ERROR_COLOR if is_error else S.SUCCESS
    surf = F.result_font.render(ui.toast_text, True, ui.toast_color)
    rect = pygame.Rect(0, 0, surf.get_width() + 44, 42)
    rect.center = (S.WINDOW_WIDTH // 2, S.TOAST_Y + int((1 - ui.toast_alpha) * 6))
    a = int(ui.toast_alpha * 255)
    W.draw_rounded_rect_alpha(surface, (255, 255, 255), rect, 21, a)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=21)
    txt = surf.copy()
    try:
        txt.set_alpha(a)
    except Exception:
        pass
    surface.blit(txt, txt.get_rect(center=rect.center))


def draw_keypad(surface, ui, mouse_pos):
    rect = S.KEYPAD_CARD
    W.draw_card(surface, rect, 24, W.CARD_SHADOWS["keypad"])
    for r, text in S.get_key_rects():
        style = W.STYLE_FUNC if text in ("清空", "退格") else W.STYLE_DIGIT
        W.draw_btn(surface, r, text, style, ui, text, W.MASK_KEY)


def draw_submit(surface, ui, mouse_pos):
    W.draw_card(surface, S.SUBMIT_RECT, 24, W.CARD_SHADOWS["submit"])
    inner = S.SUBMIT_RECT.inflate(-12, -12)
    hover = ui.btn_hover.get("确定", 0.0)
    press = ui.btn_press.get("确定", 0.0)
    lift = int(round(hover * 2))
    sink = int(round(press * 3))
    r = inner.move(0, lift - sink)
    rad = 24

    sh = r.move(0, 4 + sink)
    W.draw_rounded_rect_alpha(surface, S.SHADOW, sh, rad, 42 - int(16 * press))
    grad = pygame.transform.smoothscale(W.STYLE_SUBMIT.tile, (r.w, r.h))
    grad.blit(W.MASK_SUBMIT, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    surface.blit(grad, r.topleft)

    if hover > 0.01:
        W.draw_rounded_rect_alpha(surface, (255, 255, 255), r, rad, int(50 * hover))
    if press > 0.01:
        W.draw_rounded_rect_alpha(surface, (42, 30, 54), r, rad, int(38 * press))

    border = W.lerp_color(W.STYLE_SUBMIT.border, W.STYLE_SUBMIT.border_hover, hover)
    pygame.draw.rect(surface, border, r, width=1, border_radius=rad)
    W.draw_rounded_rect_alpha(surface, (255, 255, 255),
                              pygame.Rect(r.x + 10, r.y + 6, r.w - 20, 7), 3, 70)

    W.draw_checkmark(surface, (255, 255, 255), (r.centerx, r.centery - 30), size=11, width=5)
    txt = F.chip_font.render("确定", True, (255, 255, 255))
    surface.blit(txt, txt.get_rect(center=(r.centerx, r.centery + 26)))


def draw_history(surface, game):
    rect = S.HISTORY_CARD
    W.draw_card(surface, rect, 22, W.CARD_SHADOWS["history"])

    W.draw_rounded_rect(surface, S.GRAPE, (rect.x + 18, rect.y + 16, 5, 20), 3)
    title = F.chip_font.render("猜测记录", True, S.INK)
    surface.blit(title, (rect.x + 32, rect.y + 14))
    hint = F.small_font.render("滚轮翻看，依据记录推理", True, S.INK_FAINT)
    surface.blit(hint, (rect.x + 32, rect.y + 40))

    total = len(game.history)
    count_pill = pygame.Rect(0, 0, 76, 26)
    count_pill.center = (rect.right - 46, rect.y + 26)
    W.draw_rounded_rect(surface, S.GRAPE_TINT, count_pill, 13)
    c = F.body_font.render(f"共 {total} 次", True, S.GRAPE_DEEP)
    surface.blit(c, c.get_rect(center=count_pill.center))

    if total > 0:
        start_idx = max(0, total - game.scroll_offset - S.HISTORY_VISIBLE)
        end_idx = total - game.scroll_offset
        for i in range(start_idx, end_idx):
            rnd, gs, res = game.history[i]
            y = S.HISTORY_ROWS_Y + (i - start_idx) * S.HISTORY_ROW_H
            # 只有停在最底部（offset=0）时，才把最新一条高亮
            is_latest = (game.scroll_offset == 0 and i == end_idx - 1)
            if is_latest:
                row_bg = pygame.Rect(rect.x + 14, y - 4, rect.w - 28, S.HISTORY_ROW_H + 2)
                W.draw_rounded_rect(surface, S.GRAPE_TINT, row_bg, 14)

            badge_rect = pygame.Rect(rect.x + 22, y - 5, 44, 26)
            W.draw_rounded_rect(surface, S.GRAPE_SOFT, badge_rect, 13)
            b = F.history_font.render(f"{rnd:02d}", True, S.GRAPE_DEEP)
            surface.blit(b, b.get_rect(center=badge_rect.center))

            spaced = "  ".join(gs)
            gs_surf = F.body_font.render(spaced, True, S.INK)
            surface.blit(gs_surf, (rect.x + 80, y))

            is_win = res == "4A0B"
            pill = pygame.Rect(0, 0, 66, 26)
            pill.center = (rect.right - 58, y + 9)
            bgc = S.SUCCESS_SOFT if is_win else (244, 241, 247)
            W.draw_rounded_rect(surface, bgc, pill, 13)
            rc = S.SUCCESS if is_win else S.INK_SOFT
            r_surf = F.history_font.render(res, True, rc)
            surface.blit(r_surf, r_surf.get_rect(center=pill.center))
    else:
        empty = F.body_font.render("还没有记录，来猜第一次吧", True, S.INK_FAINT)
        surface.blit(empty, (rect.x + 22, rect.y + 88))

    if total > S.HISTORY_VISIBLE:
        area_h = rect.h - 40
        bar_h = max(16, int(area_h * S.HISTORY_VISIBLE / total))
        max_off = total - S.HISTORY_VISIBLE
        # offset=0 时看到的是最新记录（内容底部），滑块应停在轨道底部
        bar_y = rect.y + 20 + int((area_h - bar_h) * (1 - game.scroll_offset / max_off))
        W.draw_rounded_rect(surface, S.GRAPE_SOFT, (rect.right - 14, bar_y, 7, bar_h), 4)


def draw_win_card(surface, ui, mouse_pos):
    rect = S.HISTORY_CARD
    anim = ui.win_card_anim
    off = int((1 - W.ease_out_cubic(min(1.0, anim))) * (rect.h + 60))
    r = rect.move(0, off)
    surface.blit(W.CARD_SHADOWS["history"], (r.x - 5, r.y - 5))
    W.draw_rounded_rect(surface, S.CARD, r, 22)
    border_color = W.lerp_color(S.AMBER, S.CORAL, 0.5 + 0.5 * math.sin(ui.win_time * 6))
    pygame.draw.rect(surface, border_color, r, width=2, border_radius=22)

    scale = W.ease_out_back(min(1.0, ui.win_time / 0.45))
    big = F.result_font.render("太棒了，你赢啦！", True, S.CORAL_DEEP)
    if scale < 1.0:
        big = pygame.transform.smoothscale(
            big,
            (max(1, int(big.get_width() * scale)), max(1, int(big.get_height() * scale))),
        )
    surface.blit(big, big.get_rect(center=(r.centerx, r.y + 42)))
    tip = F.small_font.render("或点击任意数字按钮，也可以重新开始", True, S.INK_FAINT)
    surface.blit(tip, tip.get_rect(center=(r.centerx, r.y + 68)))

    restart = S.RESTART_RECT.move(0, off)
    W.draw_btn(surface, restart, "再来一局", W.STYLE_SUBMIT, ui, "restart", W.MASK_RESTART)

    for sx, sy, star_r in [
        (r.x + 40, r.y + 30, 9),
        (r.right - 40, r.y + 26, 11),
        (r.x + 48, r.y + 96, 6),
        (r.right - 48, r.y + 100, 8),
        (r.centerx, r.y + 16, 6),
        (r.x + 120, r.y + 60, 5),
        (r.right - 120, r.y + 60, 5),
    ]:
        pygame.draw.polygon(surface, S.AMBER, W.star_points(sx, sy, star_r, star_r * 0.55))


def draw_game(surface, game, mouse_pos, ui):
    surface.blit(W.BG, (0, 0))
    for orb in E.DECOR:
        orb.draw(surface, ui.t)

    # 主页左上角的小徽章
    surface.blit(W.BADGE, (16, 12))
    draw_title(surface)
    draw_round_chip(surface, game)
    draw_mute(surface, ui, mouse_pos)
    draw_input_card(surface, game, ui)
    draw_toast(surface, game, ui)
    draw_keypad(surface, ui, mouse_pos)
    draw_submit(surface, ui, mouse_pos)
    if game.win:
        draw_win_card(surface, ui, mouse_pos)
        for p in ui.confetti:
            p.draw(surface)
        for ring in ui.rings:
            ring.draw(surface)
        for p in ui.burst:
            p.draw(surface)
    else:
        draw_history(surface, game)

    if ui.flash > 0:
        a = int(150 * ui.flash / 0.28)
        W.draw_rounded_rect_alpha(surface, (255, 255, 255),
                                  pygame.Rect(0, 0, S.WINDOW_WIDTH, S.WINDOW_HEIGHT), 0, a)
