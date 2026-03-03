#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComfyUI 文生图技能 - 使用示例
"""

import os
import sys

# 添加当前目录到路径
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from comfyui_client import SimpleComfyUIClient, get_config, ComfyUIConfig


def example_basic():
    """基础示例：生成单张图片"""
    print("=" * 60)
    print("示例 1: 基础图片生成")
    print("=" * 60)

    # 创建客户端
    client = SimpleComfyUIClient(server_address="127.0.0.1:8000")

    # 检查连接
    if not client.check_connection():
        print("请先启动 ComfyUI 服务器！")
        print("运行命令: python main.py --listen 127.0.0.1 --port 8000")
        return

    print("连接成功！")

    # 生成图片
    output_dir = os.path.join(script_dir, "output")
    image_path = client.generate_image(
        prompt_text="一只可爱的猫咪在花园里玩耍，阳光明媚，色彩鲜艳",
        width=1024,
        height=1024,
        filename_prefix="cat_example",
        output_dir=output_dir
    )

    if image_path:
        print(f"图片已生成: {image_path}")


def example_custom_size():
    """示例：自定义尺寸"""
    print("\n" + "=" * 60)
    print("示例 2: 自定义图片尺寸")
    print("=" * 60)

    client = SimpleComfyUIClient()

    if not client.check_connection():
        print("ComfyUI 未运行")
        return

    # 竖屏（9:16）
    print("\n生成竖屏图片 (1080x1920)...")
    image_path = client.generate_image(
        prompt_text="中国传统山水画，云雾缭绕，古代建筑",
        width=1080,
        height=1920,
        filename_prefix="vertical_landscape",
        output_dir=os.path.join(script_dir, "output")
    )

    if image_path:
        print(f"竖屏图片: {image_path}")

    # 横屏（16:9）
    print("\n生成横屏图片 (1920x1080)...")
    image_path = client.generate_image(
        prompt_text="未来城市夜景，霓虹灯，赛博朋克风格",
        width=1920,
        height=1080,
        filename_prefix="cyberpunk_city",
        output_dir=os.path.join(script_dir, "output")
    )

    if image_path:
        print(f"横屏图片: {image_path}")


def example_with_seed():
    """示例：使用固定种子"""
    print("\n" + "=" * 60)
    print("示例 3: 使用固定种子生成")
    print("=" * 60)

    client = SimpleComfyUIClient()

    if not client.check_connection():
        return

    # 使用相同的种子会生成相似的图片
    seed = 12345

    print(f"使用种子: {seed}")
    image_path = client.generate_image(
        prompt_text="一个神秘的森林，魔法光芒，奇幻风格",
        width=1024,
        height=1024,
        seed=seed,
        filename_prefix=f"forest_seed{seed}",
        output_dir=os.path.join(script_dir, "output")
    )

    if image_path:
        print(f"图片已生成: {image_path}")
        print(f"提示：再次使用相同种子会生成相似图片")


def example_batch():
    """示例：批量生成"""
    print("\n" + "=" * 60)
    print("示例 4: 批量生成多张图片")
    print("=" * 60)

    client = SimpleComfyUIClient()

    if not client.check_connection():
        return

    prompts = [
        ("春天的花园", "spring_garden"),
        ("夏日海滩", "summer_beach"),
        ("秋天的森林", "autumn_forest"),
        ("冬日雪景", "winter_snow"),
    ]

    output_dir = os.path.join(script_dir, "output", "seasons")

    for i, (prompt, prefix) in enumerate(prompts):
        print(f"\n生成第 {i+1}/{len(prompts)} 张: {prompt}")
        image_path = client.generate_image(
            prompt_text=prompt,
            width=1024,
            height=1024,
            filename_prefix=prefix,
            output_dir=output_dir
        )
        if image_path:
            print(f"  已保存: {image_path}")


def example_with_env_vars():
    """示例：使用环境变量配置"""
    print("\n" + "=" * 60)
    print("示例 5: 使用环境变量配置")
    print("=" * 60)

    print("\n前置条件: 先设置环境变量")
    print("  Windows:")
    print("    set COMFYUI_SERVER=127.0.0.1:8000")
    print("    set COMFYUI_WORKFLOW=comfyui_text_to_img.json")
    print("  Linux/Mac:")
    print("    export COMFYUI_SERVER=127.0.0.1:8000")
    print("    export COMFYUI_WORKFLOW=comfyui_text_to_img.json")

    # 使用环境变量（无需传参）
    print("\n直接创建客户端，自动读取环境变量:")
    client = SimpleComfyUIClient()
    print(f"  服务器地址: {client.config.server_address}")
    print(f"  工作流路径: {client.config.workflow_path}")


def example_with_config_file():
    """示例：使用配置文件"""
    print("\n" + "=" * 60)
    print("示例 6: 使用配置文件")
    print("=" * 60)

    # 配置文件路径
    config_file = os.path.join(script_dir, "..", "comfyui_config.example.json")

    # 方式一：通过 config_file 参数
    print("\n方式一: 通过 config_file 参数")
    client = SimpleComfyUIClient(config_file=config_file)
    print(f"  服务器地址: {client.config.server_address}")

    # 方式二：先获取配置管理器
    print("\n方式二: 使用 ConfigManager")
    cfg_mgr = get_config(config_file)
    config = cfg_mgr.get_config()
    print(f"  服务器地址: {config.server_address}")
    print(f"  超时时间: {config.timeout}秒")
    print(f"  轮询间隔: {config.poll_interval}秒")

    # 方式三：保存自定义配置
    print("\n方式三: 创建并保存自定义配置")
    custom_config = ComfyUIConfig(
        server_address="192.168.1.100:8188",
        workflow_path="my_workflow.json",
        timeout=600.0,
        poll_interval=0.5
    )
    # 直接传入配置对象
    client = SimpleComfyUIClient(config=custom_config)
    print(f"  自定义服务器: {client.config.server_address}")


def example_mixed_config():
    """示例：混合配置（参数优先于配置）"""
    print("\n" + "=" * 60)
    print("示例 7: 混合配置（优先级）")
    print("=" * 60)
    print("\n优先级: 直接传参 > 配置文件 > 环境变量 > 默认值")

    config_file = os.path.join(script_dir, "..", "comfyui_config.example.json")

    # 配置文件中是 127.0.0.1:8000，但直接传参会覆盖
    client = SimpleComfyUIClient(
        server_address="192.168.1.50:8000",  # 这个优先级最高
        config_file=config_file
    )
    print(f"\n最终使用的服务器: {client.config.server_address}")
    print("  (直接传参覆盖了配置文件)")


if __name__ == "__main__":
    print("=" * 60)
    print("ComfyUI 文生图技能 - 使用示例")
    print("=" * 60)

    # 运行示例
    example_basic()

    # 取消注释以运行更多示例
    # example_custom_size()
    # example_with_seed()
    # example_batch()

    # 配置相关示例（不实际生成图片）
    print("\n" + "=" * 60)
    print("配置示例（仅展示，不生成图片）")
    print("=" * 60)
    example_with_env_vars()
    example_with_config_file()
    example_mixed_config()

    print("\n" + "=" * 60)
    print("示例完成！")
    print("=" * 60)
