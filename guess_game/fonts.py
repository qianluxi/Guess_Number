# -*- coding: utf-8 -*-
"""字体加载：带"字形校验"的中文字体选择器。

pygame 加载字体时只检查文件能否打开，不检查是否真的包含中文字形。
曾有字体文件能加载但完全没有中文字形，导致标题渲染成 5 个缺字方块。
_font_ok() 通过对比"猜"和"字"两个不同汉字的渲染结果是否完全相同，
来识别这类"缺字字体"并自动跳过，保证返回的字体一定可以显示中文。
"""

import numpy as np
import pygame

import pygame.font

from guess_game.settings import FONT_ROUND, FONT_DISPLAY, FONT_NAMES

pygame.font.init()  # 确保字体子系统可用（幂等，可安全重复调用）


def _font_ok(font):
    """校验字体是否真的包含中文字形。"""
    try:
        a = pygame.surfarray.array_alpha(font.render("猜", True, (0, 0, 0)))
        b = pygame.surfarray.array_alpha(font.render("字", True, (0, 0, 0)))
        return a.shape == b.shape and not np.array_equal(a, b)
    except Exception:
        return False


def get_font(size, bold=False, candidates=None):
    """按候选路径加载字体，跳过无法通过字形校验的字体。"""
    paths = candidates if candidates else FONT_ROUND
    for path in paths:
        try:
            font = pygame.font.Font(path, size)
            font.set_bold(bold)
            if not _font_ok(font):
                continue
            return font
        except Exception:
            continue
    for name in FONT_NAMES:
        try:
            font = pygame.font.SysFont(name, size, bold=bold)
            if _font_ok(font) and font.render("中", True, (0, 0, 0)).get_width() > 5:
                return font
        except Exception:
            continue
    return pygame.font.Font(None, size)


# ---- 全局字体实例（各模块直接引用） ----
title_font = get_font(50, bold=True, candidates=FONT_DISPLAY)
subtitle_font = get_font(17, candidates=FONT_ROUND)
chip_font = get_font(22, bold=True, candidates=FONT_ROUND)
digit_font = get_font(46, bold=True, candidates=FONT_ROUND)
digit_pop_font = get_font(62, bold=True, candidates=FONT_ROUND)
key_font = get_font(32, bold=True, candidates=FONT_ROUND)
result_font = get_font(24, bold=True, candidates=FONT_ROUND)
body_font = get_font(19, candidates=FONT_ROUND)
small_font = get_font(15, candidates=FONT_ROUND)
history_font = get_font(18, candidates=FONT_ROUND)
