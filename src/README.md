# 通用选择题生成器 v2.0

一个使用 CustomTkinter 构建的现代化 GUI 应用程序，用于从题库中随机选择题目并生成 PDF 试卷。

**通用型设计**：支持任意主题的 CSV 题库，系统自动检测分类结构。

## 项目结构

```
src/
├── main.py                 # 程序入口
├── __init__.py
│
├── gui/                    # 图形用户界面模块
│   ├── __init__.py
│   ├── main_window.py      # 主窗口
│   ├── sidebar.py          # 侧边栏导航
│   ├── styles.py           # 样式定义（颜色、字体、间距）
│   │
│   ├── tabs/               # 选项卡组件
│   │   ├── __init__.py
│   │   ├── basic_tab.py    # 基本设置选项卡
│   │   ├── advanced_tab.py # 高级设置选项卡
│   │   ├── display_tab.py  # 显示设置选项卡
│   │   ├── layout_tab.py   # 页面设置选项卡
│   │   └── watermark_tab.py # 水印设置选项卡
│   │
│   └── components/         # 可复用 UI 组件
│       ├── __init__.py
│       ├── progress_panel.py  # 进度显示面板
│       ├── log_panel.py       # 日志输出面板
│       ├── csv_selector.py    # CSV 文件选择器
│       ├── labeled_entry.py   # 带标签的输入框
│       └── color_picker.py    # 颜色选择器
│
├── logic/                  # 业务逻辑模块
│   ├── __init__.py
│   ├── settings.py         # 应用设置管理
│   ├── question_manager.py # 题目管理和选题逻辑
│   └── pdf_generator.py    # PDF 生成控制器
│
└── utils/                  # 工具模块
    ├── __init__.py
    ├── csv_handler.py      # CSV 文件读写
    ├── file_utils.py       # 文件操作工具
    └── latex_compiler.py   # LaTeX 编译器封装
```

## 架构设计

本项目采用 **MVC（Model-View-Controller）** 设计模式：

- **Model（模型）**: `logic/` 目录下的模块
  - `settings.py`: 数据模型，管理应用配置
  - `question_manager.py`: 题目数据管理
  - `pdf_generator.py`: PDF 生成业务逻辑

- **View（视图）**: `gui/` 目录下的模块
  - 所有 UI 组件继承自 `customtkinter.CTkFrame`
  - 通过回调函数与 Controller 通信

- **Controller（控制器）**: `main_window.py`
  - 协调 Model 和 View 之间的交互
  - 处理用户事件

## 组件间通信

组件间采用 **回调函数（Callback）** 模式进行通信：

```python
# 示例：PDF 生成器设置回调
self.pdf_generator.set_callbacks(
    progress_callback=self._on_progress,  # 进度更新
    log_callback=self._on_log             # 日志输出
)
```

## 依赖安装

```bash
pip install -r requirements.txt
```

主要依赖：
- `customtkinter >= 5.2.0` - 现代化 GUI 框架
- `Pillow >= 10.0.0` - 图像处理

系统依赖：
- XeLaTeX - 用于 PDF 生成

## 运行方式

```bash
# 从项目根目录运行
python -m src.main

# 或直接运行
python src/main.py
```

## CSV 题库格式

程序支持任意主题的 CSV 题库，基本格式如下：

```csv
题目,选项A,选项B,选项C,选项D,答案,题源,难度
这是一道示例题目？,选项1,选项2,选项3,选项4,A,分类名称,2
```

### 分类自动检测

系统会自动检测题库分类：

1. **目录分类**：不同子目录下的 CSV 文件自动归为不同分类
   ```
   题库/
   ├── 历史/
   │   ├── 古代史.csv
   │   └── 近代史.csv
   └── 地理/
       └── 中国地理.csv
   ```

2. **文件名前缀分类**：同一目录下以 `分类_` 开头的文件
   ```
   题库/
   ├── 历史_古代.csv
   ├── 历史_近代.csv
   └── 地理_中国.csv
   ```

## 视觉风格

本应用追求 macOS 原生美感：

- **动态 Dark/Light 模式**：自动跟随系统或手动切换
- **圆角矩形设计**：符合 macOS 设计语言
- **SF Pro 风格字体**：优先使用 SF Pro Text/Display
- **蓝色强调色**：默认使用 macOS 系统蓝色

## 主要功能

1. **题库管理**
   - 扫描 CSV 题库文件
   - 支持选择性加载
   - 自动检测分类结构

2. **随机选题**
   - 支持按分类选题
   - 可配置分类比例和顺序
   - 支持生成多份不重复试卷

3. **PDF 生成**
   - 使用 LaTeX 模板
   - 支持自定义主题颜色
   - 支持水印设置
   - 支持 A3 双页打印

4. **显示设置**
   - 显示/隐藏答案
   - 显示/隐藏题源
   - 难度等级设置

## 扩展指南

### 添加新的选项卡

1. 在 `gui/tabs/` 创建新的选项卡类
2. 继承 `ctk.CTkFrame`
3. 在 `main_window.py` 中注册

### 添加新的设置项

1. 在 `logic/settings.py` 添加数据类字段
2. 在对应的选项卡中添加 UI 控件
3. 实现 `sync_from_settings()` 和 `sync_to_settings()` 方法

## 许可证

MIT License
