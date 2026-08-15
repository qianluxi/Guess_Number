# 猜数字游戏 · 编程入门范例

一个用 pygame 编写的儿童猜数字游戏。代码按"真实工程"的方式拆分成
多个职责单一的文件，适合作为学习"如何组织一个 Python 项目"的入门范例。

## 运行

```bash
pip install -r requirements.txt
python main.py
```

操作：鼠标点击数字键输入 4 位不重复数字，点"确定"提交；
点击输入框可修改某一位；历史记录用滚轮翻看；右上角可开关音效；
按 ESC 退出。玩法规则：秘密数 4 位不重复，提交后返回 A/B 提示，
A=数字与位置都对，B=数字对位置不对，4A0B 获胜。

## 目录结构

```
guess_Numv1/
├── main.py                  # 程序入口：事件分发与主循环（总调度）
├── requirements.txt         # 依赖清单
├── README.md                # 本文档
└── guess_game/              # 游戏核心包
    ├── __init__.py          # 包说明与版本号
    ├── settings.py          # 配置：窗口、配色、字体路径、布局（最底层）
    ├── game_logic.py        # 核心玩法：Game 类（纯逻辑，无绘制）
    ├── fonts.py             # 字体加载：带字形校验的中文字体选择
    ├── audio.py             # 音频：程序化合成音效与背景音乐
    ├── widgets.py           # 基础 UI 组件：圆角/渐变/阴影/卡片/按钮
    ├── effects.py           # 动效：光斑、彩纸、烟花、冲击波、UIState
    └── screens.py           # 画面绘制：把游戏状态画成一帧
```

## 模块职责与依赖方向

依赖关系是单向的、没有循环导入：

```
main
 ├─ game_logic ── settings
 ├─ audio       （独立）
 ├─ fonts    ── settings
 ├─ widgets  ── fonts ── settings
 ├─ effects  ── widgets ── settings
 └─ screens  ── widgets / effects / fonts / audio ── settings
```

规则：**settings 可以被任何人引用，但 settings 不引用任何项目模块**。
这样修改任何一个模块时，影响范围都是可控的。

## 几个值得学习的点

1. **逻辑与界面分离**：`game_logic.py` 不调用任何 pygame 绘制 API，
   它可以脱离窗口单独测试。如果你要给游戏"加电脑 AI 自动猜"，
   也只需要改这一个文件。
2. **配置集中**：所有颜色、尺寸、位置都集中在 `settings.py`。
   想改主题色、调窗口大小、改布局，只需要动这一个文件。
3. **单一职责**：每个文件只回答一个问题——"规则是什么"
   （game_logic）、"声音怎么做"（audio）、"怎么画按钮"
   （widgets）、"动画怎么动"（effects）。
4. **先初始化再导入**：`main.py` 里先 `pygame.init()` 再导入会创建
   字体/音效资源的模块，避免"字体子系统未初始化"的错误。

## 动手练习建议

- 想换配色：改 `settings.py` 里的颜色常量。
- 想加新音效：在 `audio.py` 的 `_build_sounds()` 里加一项。
- 想改按钮外观：看 `widgets.py` 的 `BtnStyle` 与 `draw_btn`。
- 想改玩法（比如允许重复数字）：改 `game_logic.py` 的规则判定。
- 想加"电脑自动猜"：写一个新模块，复用 `game_logic.Game` 即可。
