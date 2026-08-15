# -*- coding: utf-8 -*-
"""全局配置：窗口、配色、字体路径与界面布局。

本模块只存放"数据与几何"，不包含任何游戏逻辑或绘制逻辑，
其他所有模块都可以安全地引用它（不会产生循环导入）。
想调整界面外观，优先改这里。
"""

import pygame

# ---------- 窗口 ----------
WINDOW_WIDTH, WINDOW_HEIGHT = 720, 960
WINDOW_TITLE = "猜数字 · 儿童谜题游戏"

# ---------- 配色（暖白 × 珊瑚橙 × 葡萄紫） ----------
BG_TOP = (250, 247, 241)
BG_BOTTOM = (241, 237, 248)
CARD = (255, 255, 255)
INK = (54, 48, 66)
INK_SOFT = (120, 112, 138)
INK_FAINT = (196, 189, 205)
CORAL = (255, 108, 88)
CORAL_DEEP = (233, 84, 66)
CORAL_SOFT = (255, 224, 216)
CORAL_TINT = (255, 243, 239)
GRAPE = (142, 100, 240)
GRAPE_DEEP = (114, 74, 214)
GRAPE_SOFT = (240, 236, 253)
GRAPE_TINT = (248, 246, 255)
AMBER = (250, 178, 66)
TEAL = (64, 186, 173)
SUCCESS = (70, 172, 118)
SUCCESS_SOFT = (228, 246, 234)
BORDER = (236, 230, 240)
SHADOW = (92, 74, 112)

# 消息提示的语义色（game_logic 中用作"提示类型"标记，绘制层据此决定配色）
RESULT_COLOR = (46, 150, 84)
ERROR_COLOR = (222, 66, 92)

# ---------- 字体候选路径（按优先级排列） ----------
FONT_ROUND = [
    "C:/Windows/Fonts/SIMYOU.TTF",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/Deng.ttf",
    "C:/Windows/Fonts/simhei.ttf",
]
FONT_DISPLAY = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/simhei.ttf",
]
FONT_NAMES = ["SimHei", "Microsoft YaHei", "SimSun", "KaiTi"]

# ---------- 顶部标题区 ----------
TITLE_Y = 42
SUBTITLE_Y = 116
ROUND_CHIP_Y = 140
ROUND_CHIP_H = 40

# ---------- 输入区（四个数字槽） ----------
INPUT_CARD = pygame.Rect(80, 198, 560, 130)
DIGIT_W, DIGIT_H, DIGIT_GAP = 96, 74, 24

# 提示消息（toast）的垂直中心
TOAST_Y = 356

# ---------- 键盘区与提交按钮 ----------
KEYPAD_CARD = pygame.Rect(80, 380, 430, 336)
SUBMIT_RECT = pygame.Rect(524, 380, 116, 336)
KEY_W, KEY_H, KEY_GAP = 128, 68, 14
KEY_START_X = KEYPAD_CARD.x + 7
KEY_START_Y = KEYPAD_CARD.y + 16

# ---------- 历史记录面板 ----------
HISTORY_CARD = pygame.Rect(80, 730, 560, 214)
HISTORY_ROWS_Y = HISTORY_CARD.y + 48
HISTORY_ROW_H = 28
HISTORY_VISIBLE = 6

# ---------- 胜利卡片里的"再来一局"按钮 ----------
RESTART_RECT = pygame.Rect(0, 0, 220, 44)
RESTART_RECT.center = (WINDOW_WIDTH // 2, 900)

# ---------- 其它常量 ----------
MUTE_RECT = pygame.Rect(WINDOW_WIDTH - 62, 18, 44, 44)
POP_MAX = 12  # 数字"弹跳"动画的总帧数

KEYPAD_BTNS = [
    ("1", 0, 0), ("2", 0, 1), ("3", 0, 2),
    ("4", 1, 0), ("5", 1, 1), ("6", 1, 2),
    ("7", 2, 0), ("8", 2, 1), ("9", 2, 2),
    ("清空", 3, 0), ("0", 3, 1), ("退格", 3, 2),
]


# ---------- 布局几何 ----------
def get_digit_slots():
    """计算四个输入数字槽的矩形（与绘制、点击检测共用同一套几何）。"""
    total_w = 4 * DIGIT_W + 3 * DIGIT_GAP
    start_x = INPUT_CARD.centerx - total_w // 2
    y = INPUT_CARD.y + 30
    return [pygame.Rect(start_x + i * (DIGIT_W + DIGIT_GAP), y, DIGIT_W, DIGIT_H) for i in range(4)]


def get_key_rects():
    """计算键盘区所有按键的矩形，返回 [(Rect, 文本), ...]。"""
    out = []
    for text, row, col in KEYPAD_BTNS:
        x = KEY_START_X + col * (KEY_W + KEY_GAP)
        y = KEY_START_Y + row * (KEY_H + KEY_GAP)
        out.append((pygame.Rect(x, y, KEY_W, KEY_H), text))
    return out


def btn_rect(btn_id):
    """按按钮 id 查矩形（键盘键位、确定、静音、再来一局）。"""
    for r, t in get_key_rects():
        if t == btn_id:
            return r
    if btn_id == "mute":
        return MUTE_RECT
    if btn_id == "确定":
        return SUBMIT_RECT
    if btn_id == "restart":
        return RESTART_RECT
    return pygame.Rect(0, 0, 0, 0)
