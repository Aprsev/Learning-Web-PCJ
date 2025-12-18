# PyLearn Pro - AI 编程学习平台

PyLearn Pro 是一个集成了 **AI 辅助教学**、**多语言代码沙箱** 和 **自动化题库管理** 的在线编程学习平台。它支持 Python、C 和 Java 三种语言的学习流程，提供 VS Code 风格的在线编辑器和智能化的判题系统。

## ✨ 核心功能

  * **多语言支持**：支持 Python (数据分析)、C (系统编程)、Java (工程开发) 三种语言的在线编写与运行。
  * **安全沙箱**：基于 Docker 或本地子进程的隔离执行环境，支持标准输入输出判题。
  * **AI 助教**：集成 DeepSeek/OpenAI 模型，提供实时问答、代码纠错和“一键求助”功能。
  * **智能题库导入**：支持输入 GitHub 仓库地址，自动爬取代码文件并利用 AI 生成题目描述、测试用例和知识点标签。
  * **学习路线图**：自动生成可视化的关卡式学习路径。

-----

## 🛠️ 环境配置与运行

您可以选择 **Docker 容器化运行（推荐）** 或 **本地 Python 直接运行**。

### 方法一：使用 Docker 运行（推荐）

Docker 方式无需手动配置 GCC/JDK 环境，最为省心。

1.  **安装 Docker**：确保本机已安装 Docker Desktop。
2.  **构建镜像**：
    在项目根目录下打开终端，运行：
    ```bash
    docker build -t pylearn_app .
    ```
3.  **启动容器**：
    ```bash
    # 映射端口 8000，后台运行
    docker run -d -p 8000:8000 --name pylearn_container pylearn_app
    ```
4.  **访问**：打开浏览器访问 `http://localhost:8000`。

### 方法二：本地 Python 直接运行

如果您需要在本地调试，请确保您的电脑满足以下要求。

#### 1\. 前置依赖

由于沙箱直接调用系统编译器，您必须安装：

  * **Python 3.9+**
  * **GCC 编译器** (用于 C 语言，需加入环境变量 PATH)
  * **JDK (Java Development Kit)** (用于 Java，需加入环境变量 PATH)

#### 2\. 安装 Python 库

```bash
pip install fastapi uvicorn jinja2 pydantic requests httpx openai bcrypt python-multipart python-dotenv
```

#### 3\. 配置文件

在项目根目录下新建 `config.py` 文件，填入您的 AI 服务配置：

```python
# config.py
AI_API_KEY = "sk-xxxxxxxx"      # 您的 API Key
AI_BASE_URL = "https://..."     # API 接口地址 (如 DeepSeek 或 OpenAI)
AI_MODEL_NAME = "deepseek-coder" # 模型名称
DB_NAME = "database.db"         # 数据库文件名
```

#### 4\. 启动服务

```bash
python main.py
```

启动后，终端会显示 `Uvicorn running on http://127.0.0.1:8000`。

-----

## 💻 界面说明与使用指南

### 1\. 学员端：如何答题

1.  **选择语言**：
      * 进入首页 `http://localhost:8000`，在欢迎页选择 Python、C 或 Java。
      * 或者通过路线图页面点击具体的关卡节点进入 IDE。
2.  **编写代码**：
      * **左侧**：查看题目描述（Markdown 格式）。
      * **右侧**：Monaco 编辑器。系统会根据选择的语言自动加载对应的“Hello World”模板（例如 Java 会自动生成 `public class Main` 结构）。
3.  **运行测试**：
      * 点击编辑器右上角的 **`▶ 运行代码`** 按钮。
      * 后端沙箱会编译并运行您的代码，将输出结果显示在右下角的“终端输出”面板中。
      * 系统会自动对比您的输出与预设的测试用例，提示 `Accepted` 或 `Wrong Answer`。

### 2\. 查看参考答案

如果您卡住了，可以点击编辑器右上角的 **`👀 对比答案`** 按钮。

  * 此时编辑器会切换为**分屏模式**。
  * 左侧为您当前的代码，右侧为数据库中存储的 `Sample Code`（标准答案）。
  * 再次点击该按钮可关闭对比模式。

### 3\. 与 AI 助教对话

平台提供两种 AI 交互方式：

1.  **自由对话**：
      * 在左下角的“AI 助教”面板输入问题，点击发送。AI 会结合当前题目上下文进行回答。
2.  **一键求助**：
      * 当代码运行报错（Runtime Error / Compile Error）时，终端面板会出现 **`🧠 一键求助`** 按钮。
      * 点击后，系统会将您的**代码**和**具体的报错信息**打包发送给 AI，AI 会分析错误原因并给出修复建议。

### 4\. 管理端：修改题库与导入题目

管理员后台用于管理题目数据。

1.  **进入后台**：
      * 点击侧边栏顶部的 `后台 >` 链接，或直接访问 `/admin`。
2.  **登录**：
      * 默认管理员账号：`admin`
      * 默认密码：`123456`
      * *(注：首次运行时系统会自动创建此账号)*
3.  **导入新题目 (GitHub 爬虫)**：
      * 在后台首页输入公开的 GitHub 仓库地址（例如包含 .c 或 .py 练习题的仓库）。
      * 点击 **`📡 连接仓库`**，等待扫描文件结构。
      * 勾选需要导入的代码文件，点击 **`🚀 开始 AI 分析入库`**。系统会自动生成题目描述和测试点。
4.  **修改题目**：
      * 在题目列表中，点击对应题目的 **`✏️ 编辑`** 按钮。
      * 您可以手动修改标题、难度、题目描述（Markdown）、参考代码以及时间限制。
      * 支持点击 **`🛠️ 检查依赖库`** 来检测 Python 代码是否依赖了未安装的包。

-----

## 📁 项目结构概览

  * `main.py`: FastAPI 后端入口，定义路由和 API。
  * `sandbox.py`: 代码沙箱，处理 Python/C/Java 的编译与子进程执行。
  * `crawler.py`: GitHub 仓库爬虫与文件解析逻辑。
  * `ai_service.py`: 封装 LLM API 调用，负责生成题目元数据和对话。
  * `database.py`: SQLite 数据库操作，包含用户、题目、提交记录表。
  * `templates/`: 前端 HTML 模板 (`index.html`, `admin.html`, `roadmap.html` 等)。
