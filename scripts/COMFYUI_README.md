# ComfyUI 文生图调用程序

调用本地 ComfyUI 实现文生图功能

## 文件说明

- `comfyui_text_to_image.py` - 主程序模块
- `example.py` - 使用示例
- `comfyui_text_to_img.json` - ComfyUI 工作流文件

## 使用前准备

1. 确保 ComfyUI 已启动并运行在 `127.0.0.1:8000`

2. 确保所需模型已安装：
   - `text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors`
   - `diffusion_models/qwen_image_2512_fp8_e4m3fn.safetensors`
   - `vae/qwen_image_vae.safetensors`
   - `loras/Wuli-Qwen-Image-2512-Turbo-LoRA-2steps-V1.0-bf16.safetensors`

## 快速开始

### 方式1: 命令行使用

```bash
# 基本使用
python comfyui_text_to_image.py --prompt "一只可爱的猫咪"

# 自定义参数
python comfyui_text_to_image.py ^
    --prompt "赛博朋克城市夜景" ^
    --width 1920 ^
    --height 1088 ^
    --seed 12345 ^
    --steps 2 ^
    --cfg 1.0 ^
    --output-dir "D:\claudetask\output"
```

### 方式2: Python 代码调用

```python
from comfyui_text_to_image import ComfyUITextToImage

# 创建客户端
client = ComfyUITextToImage(server_address="127.0.0.1:8000")

# 生成图片
output_path = client.generate_image(
    prompt_text="美丽的山水风景",
    width=1024,
    height=1024,
    seed=42,
    steps=2,
    cfg=1.0,
    filename_prefix="my_artwork",
    output_dir=r"D:\claudetask\output"
)

print(f"图片已保存到:", output_path)
```

### 方式3: 运行示例

```bash
python example.py
```

## API 说明

### ComfyUITextToImage 类

#### `__init__(server_address="127.0.0.1:8000")`

初始化客户端，指定 ComfyUI 服务器地址

#### `generate_image()` 方法参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `prompt_text` | str | 必填 | 提示词文本 |
| `width` | int | 1920 | 图片宽度 |
| `height` | int | 1088 | 图片高度 |
| `seed` | int | None | 随机种子（None 表示随机） |
| `steps` | int | 2 | 采样步数 |
| `cfg` | float | 1.0 | CFG Scale |
| `filename_prefix` | str | "ComfyUI_TextToImg" | 文件名前缀 |
| `output_dir` | str | "D:\\claudetask\\output" | 输出目录 |

### 常用尺寸参考

| 宽高比 | 尺寸 | 说明 |
|--------|------|------|
| 1:1 | 1328x1328 | 正方形 |
| 16:9 | 1664x928 | 横版 |
| 9:16 | 928x1664 | 竖版 |
| 4:3 | 1472x1104 | 标准 |
| 3:4 | 1104x1472 | 竖版标准 |

## 工作原理

1. 加载 ComfyUI 工作流 JSON 文件
2. 将工作流转换为 API 格式
3. 更新提示词、尺寸等参数
4. 提交任务到 ComfyUI 队列
5. 等待生成完成
6. 获取并保存生成的图片
