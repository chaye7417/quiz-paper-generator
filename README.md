# 选择题试卷生成器

一个现代化的 GUI 应用程序，用于从 CSV 题库中随机选题并生成专业排版的 PDF 试卷。

**通用型设计**：支持任意主题的 CSV 题库，系统自动检测分类结构。

![应用界面](screenshots/gui.png)

---

## 功能特性

- **题库管理**
  - 支持 CSV 格式题库
  - 自动检测分类（根据目录结构或文件名前缀）
  - 支持选择性加载多个题库文件

- **随机选题**
  - 支持按分类选题
  - 可配置分类比例和顺序
  - 支持生成多份不重复试卷
  - 支持随机打乱选项顺序

- **PDF 生成**
  - 使用 LaTeX 模板，专业排版
  - 支持单栏/双栏布局
  - 支持自定义主题颜色
  - 支持水印设置
  - 支持 A3/A4 纸张
  - 支持答案分离（试卷 + 答案卷）

- **界面设计**
  - macOS 原生风格
  - 支持 Dark/Light 模式
  - 现代化 CustomTkinter 界面

---

## 效果预览

### 双栏排版试卷
![双栏试卷](screenshots/pdf-dual-column.png)

### 单栏排版试卷
![单栏试卷](screenshots/pdf-single-column.png)

---

## 系统要求

| 项目 | 要求 |
|------|------|
| 操作系统 | macOS 13+ / Windows 10+ / Linux |
| Python | 3.10+ |
| LaTeX | XeLaTeX（用于 PDF 生成） |

### macOS 安装 LaTeX

```bash
# 使用 Homebrew
brew install --cask mactex

# 或安装精简版
brew install --cask basictex
```

### Windows 安装 LaTeX

下载 [MiKTeX](https://miktex.org/download) 或 [TeX Live](https://tug.org/texlive/)

---

## 安装

### 方式一：直接运行 macOS 应用（推荐）

下载 `dist/选择题生成器.app`，双击运行即可。

### 方式二：从源码运行

```bash
# 克隆仓库
git clone https://github.com/chaye7417/quiz-paper-generator.git
cd quiz-paper-generator

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 运行程序
python -m src.main
```

---

## 使用方法

### 1. 准备题库

创建 CSV 文件，格式如下：

```csv
题号,问题,选项A,选项B,选项C,正确答案,题源,难度
1,问题内容？,选项1,选项2,选项3,A,分类名称,2
```

| 字段 | 说明 |
|------|------|
| 题号 | 题目编号 |
| 问题 | 题目内容 |
| 选项A/B/C | 选项内容（支持 3-4 个选项） |
| 正确答案 | A/B/C/D |
| 题源 | 题目分类/来源 |
| 难度 | 难度等级（1-5） |

### 2. 分类自动检测

程序支持两种分类方式：

**方式一：目录分类**
```
题库/
├── 历史/
│   ├── 古代史.csv
│   └── 近代史.csv
└── 地理/
    └── 中国地理.csv
```

**方式二：文件名前缀分类**
```
题库/
├── 历史_古代.csv
├── 历史_近代.csv
└── 地理_中国.csv
```

### 3. 生成试卷

1. 打开程序
2. 选择 CSV 文件或文件夹
3. 设置输出目录和文件名
4. 配置试卷标题、命题人等信息
5. 点击「生成 PDF」

---

## 高级设置

点击「设置」按钮可配置：

### 基本设置
- 试卷标题
- 命题人
- 题目数量
- 随机打乱选项

### 页面设置
- 纸张大小（A3/A4）
- 单栏/双栏布局
- 页边距

### 显示设置
- 显示/隐藏答案
- 显示/隐藏题源
- 难度筛选

### 水印设置
- 自定义水印文字
- 水印图片

### 主题颜色
- 标题颜色
- 题号颜色
- 强调色

---

## 项目结构

```
quiz-paper-generator/
├── src/                    # 源代码
│   ├── gui/               # 图形界面模块
│   │   ├── components/    # 可复用 UI 组件
│   │   └── tabs/          # 设置选项卡
│   ├── logic/             # 业务逻辑模块
│   └── utils/             # 工具模块
├── templates/              # LaTeX 模板
├── assets/                 # 资源文件（图标）
├── examples/               # 示例题库
├── dist/                   # 编译产物
└── screenshots/            # 截图
```

---

## 自行打包

使用 PyInstaller 打包为独立应用：

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包（使用现有配置）
pyinstaller 选择题生成器.spec

# 或手动打包
pyinstaller --onedir --windowed \
    --name "选择题生成器" \
    --icon assets/icon.icns \
    src/main.py
```

---

## 常见问题

### Q: PDF 生成失败？
确保已安装 XeLaTeX，并且在系统 PATH 中可用：
```bash
xelatex --version
```

### Q: 中文显示乱码？
确保 LaTeX 安装了中文字体支持，macOS 通常自带。

### Q: 如何修改试卷模板？
编辑 `templates/question_paper.tex` 文件。

---

## 许可证

MIT License

---

## 致谢

- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - 现代化 GUI 框架
- [LaTeX](https://www.latex-project.org/) - 专业排版系统
