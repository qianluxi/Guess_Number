# -*- coding: utf-8 -*-
"""程序入口：初始化窗口、处理事件、驱动游戏循环。

main.py 只负责"总调度"，不实现具体功能：
  事件  →  game_logic 修改游戏状态 / audio 播放音效
        →  effects 推进动画状态
        →  screens 把状态绘制成一帧画面
"""

import sys

import pygame

pygame.init()  # 先初始化，再导入会创建字体/音效资源的模块

from guess_game import settings as S
from guess_game.audio import SFX
from guess_game.effects import UIState
from guess_game.game_logic import Game
from guess_game.screens import draw_game


def _changed_index(before, after):
    """找出数字串中第一个发生变化的位（用于触发弹跳动画）。"""
    for i in range(4):
        b = before[i] if i < len(before) else None
        a = after[i] if i < len(after) else None
        if b != a:
            return i
    return -1


def handle_click(game, ui, mouse_pos):
    """把一次鼠标点击分发到对应的游戏操作，并触发相应音效/动画。"""
    # 输入槽：仅选中
    for i, r in enumerate(S.get_digit_slots()):
        if r.collidepoint(mouse_pos):
            before = game.selected_index
            game.select_position(i)
            if game.selected_index != before and not game.win:
                SFX.play("select")
            return

    # 静音开关
    if S.MUTE_RECT.collidepoint(mouse_pos):
        ui.btn_press["mute"] = 1.0
        SFX.toggle()
        return

    # 获胜时"再来一局"按钮
    if game.win and S.RESTART_RECT.collidepoint(mouse_pos):
        ui.btn_press["restart"] = 1.0
        game.reset()
        SFX.play("start")
        return

    # 键盘区
    for rect, text in S.get_key_rects():
        if rect.collidepoint(mouse_pos):
            ui.btn_press[text] = 1.0
            if game.win and text.isdigit():
                game.reset()
                SFX.play("start")
                return
            if game.win:
                return
            if text.isdigit():
                before = game.guess
                game.add_digit(text)
                if game.guess != before:
                    idx = _changed_index(before, game.guess)
                    if idx >= 0:
                        ui.pops[idx] = S.POP_MAX
                    SFX.play("digit")
                else:
                    SFX.play("error")
            elif text == "清空":
                before = game.guess
                game.clear_guess()
                if before:
                    SFX.play("erase")
            elif text == "退格":
                before = game.guess
                game.delete_digit()
                if before and game.guess != before:
                    SFX.play("erase")
            return

    # 提交按钮
    if S.SUBMIT_RECT.collidepoint(mouse_pos):
        ui.btn_press["确定"] = 1.0
        if game.win:
            return
        before = (len(game.history), game.win)
        game.submit_guess()
        if len(game.history) != before[0]:
            if game.win:
                SFX.play("win")
                ui.start_win(game.secret)
            else:
                SFX.play("submit")
        else:
            SFX.play("error")
        return

    # 点空白处：获胜状态下重新开始（与原版一致）
    if game.win:
        game.reset()
        SFX.play("start")


def main():
    clock = pygame.time.Clock()
    game = Game()
    ui = UIState()
    screen = pygame.display.set_mode((S.WINDOW_WIDTH, S.WINDOW_HEIGHT))
    pygame.display.set_caption(S.WINDOW_TITLE)
    running = True

    while running:
        mouse_pos = pygame.mouse.get_pos()
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.MOUSEWHEEL:
                # 滚轮向上（event.y 为正）查看更早记录，向下查看更近记录
                game.scroll_offset += event.y
                max_offset = max(0, len(game.history) - S.HISTORY_VISIBLE)
                game.scroll_offset = max(0, min(game.scroll_offset, max_offset))
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                handle_click(game, ui, mouse_pos)

        game.update()
        ui.update(dt, mouse_pos, game)
        draw_game(screen, game, mouse_pos, ui)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
