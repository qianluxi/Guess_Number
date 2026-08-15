# -*- coding: utf-8 -*-
"""核心玩法逻辑：Game 类。

刻意不依赖 pygame 的任何绘制功能，只使用标准库 random 与 settings 中的
两个"消息颜色"常量（在这里只作为提示类型的标记，与渲染无关）。
因此本模块可以在没有窗口的环境下单独测试（见 README）。
"""

import random

from guess_game.settings import RESULT_COLOR, ERROR_COLOR


class Game:
    """一局猜数字游戏的完整状态与规则。

    规则：秘密数是 4 个不重复数字；每次提交 4 位猜测后给出 A/B 提示，
    A 表示位置与数字都对，B 表示数字对但位置不对，4A0B 即获胜。
    """

    def __init__(self):
        self.secret = random.sample(range(10), 4)
        self.round = 1
        self.guess = ""               # 已经输入的数字字符串，例如 "13"
        self.message = ""
        self.msg_color = RESULT_COLOR
        self.history = []             # (轮次, 猜测数字串, 结果)
        self.win = False
        self.error_timer = 0
        self.scroll_offset = 0
        self.selected_index = -1      # -1 表示没有选中，0~3 选中对应位置

    def reset(self):
        self.__init__()

    def add_digit(self, digit):
        """添加数字（无选中时追加，选中时替换）"""
        if self.win:
            return
        s = str(digit)

        # 情况1：有选中的位置 -> 替换该位置数字
        if self.selected_index >= 0 and self.selected_index < len(self.guess):
            other_chars = [ch for i, ch in enumerate(self.guess) if i != self.selected_index]
            if s in other_chars:
                self.show_temp_message("数字不能重复哦~", ERROR_COLOR)
                return
            guess_list = list(self.guess)
            guess_list[self.selected_index] = s
            self.guess = "".join(guess_list)
            return

        # 情况2：没有选中，或选中的位置超出当前长度（视为追加）
        if len(self.guess) >= 4:
            self.show_temp_message("已经输入4个数字啦！", ERROR_COLOR)
            return
        if s in self.guess:
            self.show_temp_message("数字不能重复哦~", ERROR_COLOR)
            return
        self.guess += s
        self.selected_index = -1

    def delete_digit(self):
        if self.win:
            return
        if self.selected_index >= 0 and self.selected_index < len(self.guess):
            guess_list = list(self.guess)
            del guess_list[self.selected_index]
            self.guess = "".join(guess_list)
            self.selected_index = -1
        else:
            self.guess = self.guess[:-1]

    def clear_guess(self):
        if self.win:
            return
        self.guess = ""
        self.selected_index = -1

    def select_position(self, index):
        """在输入区点击某个数字框，设置选中"""
        if self.win:
            return
        if index < len(self.guess):
            if self.selected_index == index:
                self.selected_index = -1
            else:
                self.selected_index = index
        else:
            self.selected_index = -1

    def submit_guess(self):
        if self.win:
            return
        if len(self.guess) != 4:
            self.show_temp_message("要输入4个数字哟！", ERROR_COLOR)
            return
        guess_list = [int(ch) for ch in self.guess]
        A = sum(1 for i in range(4) if guess_list[i] == self.secret[i])
        B = len(set(guess_list) & set(self.secret)) - A
        result_str = f"{A}A{B}B"
        self.history.append((self.round, self.guess, result_str))
        if A == 4:
            self.message = f"太棒了！就是{self.guess}！你赢啦！"
            self.msg_color = RESULT_COLOR
            self.win = True
        else:
            self.message = f"结果是 {result_str} ，再试试吧！"
            self.msg_color = RESULT_COLOR
            self.round += 1
        self.guess = ""
        self.selected_index = -1
        self.scroll_offset = 0

    def show_temp_message(self, txt, color):
        self.message = txt
        self.msg_color = color
        self.error_timer = 60

    def update(self):
        if self.error_timer > 0:
            self.error_timer -= 1
            if self.error_timer == 0:
                self.message = ""
                self.msg_color = RESULT_COLOR
