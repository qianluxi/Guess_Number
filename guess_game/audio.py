# -*- coding: utf-8 -*-
"""音频系统：程序化合成音效与背景音乐。

所有声音都由 numpy 在内存中合成，不依赖任何外部音频文件。
若设备没有音频输出（例如无头测试环境），SoundManager.available 为 False，
游戏会自动静默运行，不会报错。
"""

import io
import wave

import numpy as np
import pygame
import pygame.sndarray

SAMPLE_RATE = 44100


def _tone(freq, dur, kind="sine", vol=0.4, decay=4.0):
    """生成单音。kind: sine / square / triangle / saw"""
    n = max(1, int(SAMPLE_RATE * dur))
    t = np.arange(n) / SAMPLE_RATE
    phase = 2 * np.pi * freq * t
    if kind == "square":
        w = np.sign(np.sin(phase))
    elif kind == "triangle":
        w = 2 * np.abs(2 * (freq * t - np.floor(freq * t + 0.5))) - 1
    elif kind == "saw":
        w = 2 * (freq * t - np.floor(freq * t + 0.5))
    else:
        w = np.sin(phase)
    env = np.exp(-decay * t / max(dur, 1e-6))
    atk = max(1, int(0.008 * SAMPLE_RATE))
    if n > atk * 2:
        env[:atk] = np.linspace(0, 1, atk)
    return (w * env * vol).astype(np.float32)


def _sweep(f0, f1, dur, kind="sine", vol=0.4, decay=4.0):
    """滑音（频率从 f0 平滑过渡到 f1）。"""
    n = max(1, int(SAMPLE_RATE * dur))
    t = np.arange(n) / SAMPLE_RATE
    freq = np.linspace(f0, f1, n)
    phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    if kind == "square":
        w = np.sign(np.sin(phase))
    else:
        w = np.sin(phase)
    env = np.exp(-decay * t / max(dur, 1e-6))
    atk = max(1, int(0.006 * SAMPLE_RATE))
    if n > atk * 2:
        env[:atk] = np.linspace(0, 1, atk)
    return (w * env * vol).astype(np.float32)


def _seq(notes, gap=0.04):
    """把多个音符按顺序拼接。notes: [(freq, dur, kind, vol), ...]"""
    parts = []
    for freq, dur, kind, vol in notes:
        parts.append(_tone(freq, dur, kind, vol))
        parts.append(np.zeros(int(SAMPLE_RATE * gap), dtype=np.float32))
    return np.concatenate(parts) if parts else np.zeros(int(SAMPLE_RATE * 0.05), dtype=np.float32)


def _chord(freqs, dur, kind="sine", vol=0.3):
    """多个频率同时发声（和弦）。"""
    mono = np.zeros(int(SAMPLE_RATE * dur), dtype=np.float32)
    for f in freqs:
        mono += _tone(f, dur, kind, vol)
    return mono / max(1, len(freqs))


def _to_sound(mono):
    mono = np.clip(mono, -1, 1)
    data16 = (mono * 32767).astype(np.int16)
    stereo = np.column_stack([data16, data16])
    return pygame.sndarray.make_sound(np.ascontiguousarray(stereo))


def _make_music():
    """轻快的背景音乐循环（C-Am-F-G 琶音）。"""
    sr = SAMPLE_RATE
    chords = [
        [261.63, 329.63, 392.00],
        [220.00, 261.63, 329.63],
        [174.61, 220.00, 261.63],
        [196.00, 246.94, 293.66],
    ]
    bar = 1.6
    out = np.zeros(int(sr * bar * len(chords) + sr * 0.2), dtype=np.float32)
    for ci, chord in enumerate(chords):
        base = int(ci * bar * sr)
        for ni, f in enumerate(chord):
            dur = bar * 1.05
            start = base + int(ni * 0.53 * sr)
            n = int(sr * dur)
            t = np.arange(n) / sr
            w = np.sin(2 * np.pi * f * t)
            env = np.ones(n)
            a = int(0.25 * sr)
            r = int(0.55 * sr)
            env[:a] = np.linspace(0, 1, a)
            env[-r:] *= np.linspace(1, 0, r)
            w = w * env * 0.16
            end = min(len(out), start + n)
            if start < len(out):
                out[start:end] += w[:end - start]
    peak = max(1e-6, float(np.max(np.abs(out))))
    return out / peak * 0.7


class SoundManager:
    """available: 音频设备是否可用；on: 用户是否静音。"""

    def __init__(self):
        self.available = False
        self.on = True
        self.sounds = {}
        self.music_ok = False
        self.error = ""
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            pygame.mixer.set_num_channels(16)
            self.sounds = self._build_sounds()
            self._setup_music()
            self.available = True
        except Exception as e:
            self.available = False
            self.sounds = {}
            self.error = repr(e)

    def _build_sounds(self):
        return {
            "digit": _to_sound(_seq([(620, 0.07, "sine", 0.32), (930, 0.10, "sine", 0.28)], gap=0.02)),
            "select": _to_sound(_tone(880, 0.05, "sine", 0.22)),
            "erase": _to_sound(_sweep(540, 300, 0.14, "sine", 0.30)),
            "error": _to_sound(_seq([(160, 0.16, "square", 0.15), (120, 0.18, "square", 0.13)], gap=0.03)),
            "submit": _to_sound(_seq([(523.25, 0.09, "sine", 0.30), (783.99, 0.14, "sine", 0.28)], gap=0.03)),
            "win": _to_sound(np.concatenate([
                _seq([
                    (523.25, 0.11, "sine", 0.30),
                    (659.25, 0.11, "sine", 0.30),
                    (783.99, 0.11, "sine", 0.30),
                    (1046.5, 0.30, "sine", 0.32),
                ], gap=0.02),
                _chord([523.25, 659.25, 783.99, 1046.5], 0.6, "sine", 0.16),
            ])),
            "start": _to_sound(_seq([(659.25, 0.08, "sine", 0.28), (880.0, 0.16, "sine", 0.28)], gap=0.02)),
            "toggle": _to_sound(_tone(740, 0.06, "sine", 0.25)),
        }

    def _setup_music(self):
        try:
            mono = _make_music()
            buf = io.BytesIO()
            with wave.open(buf, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(SAMPLE_RATE)
                wf.writeframes((np.clip(mono, -1, 1) * 32767).astype(np.int16).tobytes())
            buf.seek(0)
            pygame.mixer.music.load(buf)
            pygame.mixer.music.set_volume(0.12)
            pygame.mixer.music.play(loops=-1)
            self.music_ok = True
        except Exception:
            self.music_ok = False

    def play(self, name):
        if not (self.available and self.on):
            return
        s = self.sounds.get(name)
        if s:
            s.play()

    def toggle(self):
        """静音开关：无论当前状态如何，都可以来回切换。"""
        self.on = not self.on
        if self.available:
            if self.music_ok:
                if self.on:
                    pygame.mixer.music.play(loops=-1)
                else:
                    pygame.mixer.music.stop()
            if self.on:
                self.play("toggle")


# 全局唯一的音效管理实例
SFX = SoundManager()
