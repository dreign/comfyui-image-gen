---
name: comfyui-image-gen
description: ComfyUI 文生图技能，用于通过 ComfyUI API 生成 AI 图片。使用此技能当用户想要使用 ComfyUI 生成图片、调用本地文生图服务、使用工作流生成图像、或者提到 ComfyUI、stable diffusion、文生图等关键词时。支持自定义提示词、图片尺寸、工作流配置等。
---

# ComfyUI 文生图 Skill

通过 ComfyUI API 生成高质量 AI 图片的技能。

## 功能特性

- 🎨 **简单图片生成** - 一键生成单张图片
- 🔧 **工作流支持** - 加载并使用 ComfyUI 工作流 JSON 文件
- ⚙️ **灵活配置** - 自定义尺寸、种子、采样参数等
- 📁 **文件保存** - 自动保存生成的图片到指定目录
- 🔍 **状态查询** - 检查 ComfyUI 连接状态和任务进度

## 何时使用此技能

当用户说以下内容时触发：
- "用 ComfyUI 生成一张图片"
- "帮我生成一张山水画"
- "调用本地文生图服务"
- "使用 stable diffusion 生成图像"
- "加载这个工作流生成图片"
- "ComfyUI 能生成什么图？"

或者任何提到 ComfyUI、文生图、AI 画图、stable diffusion 等相关内容的场景。

## 使用方法

### 基本用法

```python
from comfyui_client import SimpleComfyUIClient

# 创建客户端
client = SimpleComfyUIClient(server_address="127.0.0.1:8000")

# 生成图片
image_path = client.generate_image(
    prompt_text="中国传统山水画，云雾缭绕，古代建筑",
    width=1080,
    height=1920,
    output_dir="output"
)
```

### 完整示例

```python
from comfyui_client import SimpleComfyUIClient
import os

# 1. 初始化客户端
client = SimpleComfyUIClient(
    server_address="127.0.0.1:8000",
    workflow_path="workflow.json"
)

# 2. 检查连接
if not client.check_connection():
    print("请先启动 ComfyUI 服务器")
    exit(1)

# 3. 生成图片
result = client.generate_image(
    prompt_text="一只可爱的猫咪在花园里玩耍",
    width=1024,
    height=1024,
    seed=12345,
    filename_prefix="cat",
    output_dir="generated_images"
)

print(f"图片已生成: {result}")
```

## 配置说明

### 三种配置方式（优先级从高到低）

1. **直接传参** - 代码中直接指定
2. **环境变量** - 通过系统环境变量配置
3. **配置文件** - JSON 配置文件

---

### 方式一：直接传参

```python
from comfyui_client import SimpleComfyUIClient

# 自定义服务器地址
client = SimpleComfyUIClient(server_address="192.168.1.100:8188")

# 自定义工作流
client = SimpleComfyUIClient(workflow_path="my_workflow.json")

# 同时配置
client = SimpleComfyUIClient(
    server_address="127.0.0.1:8000",
    workflow_path="workflow.json"
)
```

---

### 方式二：环境变量

```bash
# Windows
set COMFYUI_SERVER=127.0.0.1:8000
set COMFYUI_WORKFLOW=comfyui_text_to_img.json
set COMFYUI_TIMEOUT=300
set COMFYUI_POLL_INTERVAL=1

# Linux/Mac
export COMFYUI_SERVER=127.0.0.1:8000
export COMFYUI_WORKFLOW=comfyui_text_to_img.json
export COMFYUI_TIMEOUT=300
export COMFYUI_POLL_INTERVAL=1
```

然后代码中无需传参：
```python
from comfyui_client import SimpleComfyUIClient

client = SimpleComfyUIClient()  # 自动读取环境变量
```

---

### 方式三：配置文件

创建 `comfyui_config.json`：
```json
{
  "server_address": "127.0.0.1:8000",
  "workflow_path": "comfyui_text_to_img.json",
  "client_id": "comfyui_image_gen_skill",
  "timeout": 300.0,
  "poll_interval": 1.0
}
```

使用配置文件：
```python
from comfyui_client import SimpleComfyUIClient

client = SimpleComfyUIClient(config_file="comfyui_config.json")
```

---

### 工作流文件

工作流 JSON 可以从 ComfyUI UI 中保存（Save -> Export workflow）。

## API 参考

### SimpleComfyUIClient 类

#### 初始化

```python
SimpleComfyUIClient(
    server_address: Optional[str] = None,
    workflow_path: Optional[str] = None,
    config_file: Optional[str] = None,
    config: Optional[ComfyUIConfig] = None
)
```

**参数说明:**
- `server_address`: 服务器地址（优先级最高）
- `workflow_path`: 工作流文件路径（优先级最高）
- `config_file`: 配置文件路径
- `config`: 配置对象

#### 配置类: ComfyUIConfig

```python
@dataclass
class ComfyUIConfig:
    server_address: str = "127.0.0.1:8000"
    workflow_path: Optional[str] = None
    client_id: str = "comfyui_image_gen_skill"
    timeout: float = 300.0
    poll_interval: float = 1.0
```

#### 配置管理器: ConfigManager

```python
# 获取配置管理器
cfg_mgr = get_config(config_file="comfyui_config.json")

# 获取配置对象
config = cfg_mgr.get_config()

# 保存配置
cfg_mgr.save_to_file("comfyui_config.json")
```

#### 环境变量列表

| 环境变量 | 说明 | 默认值 |
|---------|------|--------|
| `COMFYUI_SERVER` | 服务器地址 | `127.0.0.1:8000` |
| `COMFYUI_WORKFLOW` | 工作流文件路径 | `None` |
| `COMFYUI_CLIENT_ID` | 客户端 ID | `comfyui_image_gen_skill` |
| `COMFYUI_TIMEOUT` | 超时时间(秒) | `300.0` |
| `COMFYUI_POLL_INTERVAL` | 轮询间隔(秒) | `1.0` |

#### 方法

**check_connection()**
- 检查 ComfyUI 服务器是否可连接
- 返回: bool

**generate_image()**
```python
generate_image(
    prompt_text: str,
    width: int = 1024,
    height: int = 1024,
    seed: Optional[int] = None,
    filename_prefix: str = "comfyui_image",
    output_dir: Optional[str] = None
) -> Optional[str]
```
- 生成单张图片
- 返回: 生成的图片文件路径，失败返回 None

**queue_prompt()**
```python
queue_prompt(prompt: Dict) -> str
```
- 提交自定义工作流到队列
- 返回: prompt_id

**wait_for_completion()**
```python
wait_for_completion(
    prompt_id: str,
    poll_interval: Optional[float] = None,
    timeout: Optional[float] = None
) -> Dict
```
- 等待任务完成（使用配置中的默认值）
- 返回: 执行结果

## 图片参数建议

### 常用尺寸

| 用途 | 宽度 | 高度 | 比例 |
|------|------|------|------|
| 方形 | 1024 | 1024 | 1:1 |
| 横屏 | 1920 | 1080 | 16:9 |
| 竖屏 | 1080 | 1920 | 9:16 |
| 壁纸 | 2560 | 1440 | 16:9 |

### 提示词技巧

好的提示词格式：
```
[风格], [主体], [场景], [细节], [光影], [画质]
```

示例：
```
中国传统工笔画，一只仙鹤站在松树上，云雾缭绕的仙山背景，
清晨的阳光，细腻的笔触，高品质，8k分辨率
```

## 完整工作流程

1. **检查 ComfyUI 状态**
   - 确认服务器运行在 `127.0.0.1:8000`
   - 检查模型文件是否正确加载

2. **准备提示词**
   - 用中文或英文描述想要的图片
   - 包含风格、主体、场景等元素

3. **生成图片**
   - 调用 `generate_image()` 方法
   - 等待任务完成

4. **保存结果**
   - 图片自动保存到指定目录
   - 返回完整文件路径

## 故障排除

### 连接失败

**问题**: 无法连接到 ComfyUI

**解决方案**:
```python
# 1. 确认 ComfyUI 已启动
# 在 ComfyUI 目录运行:
python main.py --listen 127.0.0.1 --port 8000

# 2. 检查防火墙设置
# 3. 确认地址和端口正确
client = SimpleComfyUIClient(server_address="127.0.0.1:8000")
```

### 生成失败

**问题**: 任务提交但生成失败

**解决方案**:
- 检查 ComfyUI 控制台错误信息
- 确认所有模型文件存在
- 尝试使用不同的提示词
- 降低图片尺寸

## 示例：批量生成

```python
from comfyui_client import SimpleComfyUIClient

client = SimpleComfyUIClient()

prompts = [
    "春天的花园，百花盛开",
    "夏日海滩，阳光明媚",
    "秋天的森林，落叶纷飞",
    "冬日雪景，银装素裹"
]

for i, prompt in enumerate(prompts):
    image_path = client.generate_image(
        prompt_text=prompt,
        width=1024,
        height=1024,
        filename_prefix=f"season_{i}",
        output_dir="seasons"
    )
    print(f"已生成: {image_path}")
```

## 技能文件结构

```
comfyui-image-gen/
├── SKILL.md                      # 本文件
├── comfyui_config.example.json   # 配置文件示例
└── scripts/
    ├── comfyui_client.py         # ComfyUI 客户端模块
    └── example.py                # 使用示例
```

---

记住：此技能用于通过 ComfyUI 生成 AI 图片。总是先检查 ComfyUI 连接状态，然后再生成图片。提供清晰、详细的提示词以获得更好的生成效果。
