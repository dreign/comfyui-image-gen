#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ComfyUI 客户端
用于通过 ComfyUI API 生成 AI 图片
"""

import json
import time
import random
import urllib.request
import urllib.parse
import os
from typing import Optional, Dict, Any
from dataclasses import dataclass, field, asdict


@dataclass
class ComfyUIConfig:
    """ComfyUI 配置"""
    server_address: str = "127.0.0.1:8000"
    workflow_path: Optional[str] = None
    client_id: str = "comfyui_image_gen_skill"
    timeout: float = 300.0
    poll_interval: float = 1.0


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file
        self.config = ComfyUIConfig()
        self._load_config()

    def _load_config(self):
        """加载配置：优先从环境变量加载，然后从配置文件加载"""
        # 从环境变量加载
        self._load_from_env()

        # 从配置文件加载（如果存在）
        if self.config_file and os.path.exists(self.config_file):
            self._load_from_file(self.config_file)

    def _load_from_env(self):
        """从环境变量加载配置"""
        if os.getenv("COMFYUI_SERVER"):
            self.config.server_address = os.getenv("COMFYUI_SERVER")
        if os.getenv("COMFYUI_WORKFLOW"):
            self.config.workflow_path = os.getenv("COMFYUI_WORKFLOW")
        if os.getenv("COMFYUI_CLIENT_ID"):
            self.config.client_id = os.getenv("COMFYUI_CLIENT_ID")
        if os.getenv("COMFYUI_TIMEOUT"):
            self.config.timeout = float(os.getenv("COMFYUI_TIMEOUT"))
        if os.getenv("COMFYUI_POLL_INTERVAL"):
            self.config.poll_interval = float(os.getenv("COMFYUI_POLL_INTERVAL"))

    def _load_from_file(self, filepath: str):
        """从 JSON 配置文件加载"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if 'server_address' in data:
                self.config.server_address = data['server_address']
            if 'workflow_path' in data:
                self.config.workflow_path = data['workflow_path']
            if 'client_id' in data:
                self.config.client_id = data['client_id']
            if 'timeout' in data:
                self.config.timeout = float(data['timeout'])
            if 'poll_interval' in data:
                self.config.poll_interval = float(data['poll_interval'])
        except Exception as e:
            print(f"警告: 加载配置文件失败 {filepath}: {e}")

    def save_to_file(self, filepath: Optional[str] = None):
        """保存配置到文件"""
        save_path = filepath or self.config_file
        if not save_path:
            save_path = "comfyui_config.json"

        data = asdict(self.config)
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return save_path

    def get_config(self) -> ComfyUIConfig:
        """获取配置对象"""
        return self.config


def get_config(config_file: Optional[str] = None) -> ConfigManager:
    """获取全局配置管理器"""
    return ConfigManager(config_file)


class SimpleComfyUIClient:
    """简化的 ComfyUI 客户端"""

    def __init__(
        self,
        server_address: Optional[str] = None,
        workflow_path: Optional[str] = None,
        config_file: Optional[str] = None,
        config: Optional[ComfyUIConfig] = None
    ):
        """
        初始化客户端

        Args:
            server_address: 服务器地址（优先级最高）
            workflow_path: 工作流文件路径（优先级最高）
            config_file: 配置文件路径
            config: 配置对象
        """
        # 加载配置
        if config:
            self.config = config
        else:
            cfg_mgr = get_config(config_file)
            self.config = cfg_mgr.get_config()

        # 参数覆盖配置
        if server_address:
            self.config.server_address = server_address
        if workflow_path:
            self.config.workflow_path = workflow_path

        self.client_id = self.config.client_id

    def check_connection(self) -> bool:
        """检查 ComfyUI 服务器是否可连接"""
        try:
            url = f"http://{self.config.server_address}/history"
            with urllib.request.urlopen(url, timeout=5):
                return True
        except Exception:
            return False

    def _get_simple_workflow(self) -> Dict[str, Any]:
        """获取一个简单的工作流（使用 Qwen 模型）"""
        return {
            "104": {
                "class_type": "CLIPLoader",
                "inputs": {
                    "clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors",
                    "type": "qwen_image",
                    "device": "default"
                }
            },
            "103": {
                "class_type": "VAELoader",
                "inputs": {"vae_name": "qwen_image_vae.safetensors"}
            },
            "105": {
                "class_type": "UNETLoader",
                "inputs": {
                    "unet_name": "qwen_image_2512_fp8_e4m3fn.safetensors",
                    "weight_dtype": "default"
                }
            },
            "114": {
                "class_type": "LoraLoaderModelOnly",
                "inputs": {
                    "model": ["105", 0],
                    "lora_name": "Wuli-Qwen-Image-2512-Turbo-LoRA-2steps-V1.0-bf16.safetensors",
                    "strength_model": 1.0
                }
            },
            "110": {
                "class_type": "ModelSamplingAuraFlow",
                "inputs": {"model": ["114", 0], "shift": 3}
            },
            "107": {
                "class_type": "EmptySD3LatentImage",
                "inputs": {"width": 1024, "height": 1024, "batch_size": 1}
            },
            "108": {
                "class_type": "CLIPTextEncode",
                "inputs": {"clip": ["104", 0], "text": "placeholder"}
            },
            "128": {
                "class_type": "ConditioningZeroOut",
                "inputs": {"conditioning": ["108", 0]}
            },
            "106": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["110", 0],
                    "positive": ["108", 0],
                    "negative": ["128", 0],
                    "latent_image": ["107", 0],
                    "seed": 12345,
                    "steps": 2,
                    "cfg": 1.0,
                    "sampler_name": "euler",
                    "scheduler": "simple",
                    "denoise": 1.0
                }
            },
            "109": {
                "class_type": "VAEDecode",
                "inputs": {"samples": ["106", 0], "vae": ["103", 0]}
            },
            "123": {
                "class_type": "SaveImage",
                "inputs": {"images": ["109", 0], "filename_prefix": "ComfyUI"}
            }
        }

    def _load_workflow(self) -> Dict[str, Any]:
        """加载工作流，优先使用指定的文件，否则使用内置简单工作流"""
        if self.config.workflow_path and os.path.exists(self.config.workflow_path):
            try:
                with open(self.config.workflow_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return self._get_simple_workflow()

    def queue_prompt(self, prompt: Dict[str, Any]) -> str:
        """提交任务到队列"""
        data = json.dumps({"prompt": prompt, "client_id": self.client_id}).encode('utf-8')
        req = urllib.request.Request(f"http://{self.config.server_address}/prompt", data=data)
        resp = json.loads(urllib.request.urlopen(req).read())
        return resp["prompt_id"]

    def get_history(self, prompt_id: str) -> Dict[str, Any]:
        """获取执行历史"""
        with urllib.request.urlopen(f"http://{self.config.server_address}/history/{prompt_id}") as resp:
            return json.loads(resp.read())

    def get_image(self, filename: str, subfolder: str = "", folder_type: str = "output") -> bytes:
        """获取图片数据"""
        params = {"filename": filename, "subfolder": subfolder, "type": folder_type}
        url = f"http://{self.config.server_address}/view?{urllib.parse.urlencode(params)}"
        with urllib.request.urlopen(url) as resp:
            return resp.read()

    def wait_for_completion(
        self,
        prompt_id: str,
        poll_interval: Optional[float] = None,
        timeout: Optional[float] = None
    ) -> Dict[str, Any]:
        """等待任务完成"""
        poll_interval = poll_interval or self.config.poll_interval
        timeout = timeout or self.config.timeout
        start_time = time.time()
        while True:
            history = self.get_history(prompt_id)
            if prompt_id in history:
                return history[prompt_id]
            if time.time() - start_time > timeout:
                raise TimeoutError(f"Task timeout: {timeout}s")
            time.sleep(poll_interval)

    def generate_image(
        self,
        prompt_text: str,
        width: int = 1024,
        height: int = 1024,
        seed: Optional[int] = None,
        filename_prefix: str = "comfyui_image",
        output_dir: Optional[str] = None
    ) -> Optional[str]:
        """
        生成单张图片

        Args:
            prompt_text: 提示词
            width: 宽度
            height: 高度
            seed: 随机种子
            filename_prefix: 文件名前缀
            output_dir: 输出目录

        Returns:
            生成的图片文件路径，失败返回 None
        """
        # 加载工作流
        workflow = self._load_workflow()
        wf = json.loads(json.dumps(workflow))  # 深拷贝

        # 查找并更新文本编码节点
        text_node_id = None
        empty_latent_node_id = None
        ksampler_node_id = None
        save_node_id = None

        for node_id, node in wf.items():
            class_type = node.get("class_type", "")
            if "CLIPTextEncode" in class_type:
                text_node_id = node_id
            elif "EmptySD3LatentImage" in class_type or "EmptyLatentImage" in class_type:
                empty_latent_node_id = node_id
            elif "KSampler" in class_type:
                ksampler_node_id = node_id
            elif "SaveImage" in class_type:
                save_node_id = node_id

        # 更新提示词
        if text_node_id and text_node_id in wf:
            wf[text_node_id]["inputs"]["text"] = prompt_text

        # 更新图片尺寸
        if empty_latent_node_id and empty_latent_node_id in wf:
            if "width" in wf[empty_latent_node_id]["inputs"]:
                wf[empty_latent_node_id]["inputs"]["width"] = width
            if "height" in wf[empty_latent_node_id]["inputs"]:
                wf[empty_latent_node_id]["inputs"]["height"] = height

        # 更新种子
        if ksampler_node_id and ksampler_node_id in wf:
            if seed is not None:
                wf[ksampler_node_id]["inputs"]["seed"] = seed
            else:
                wf[ksampler_node_id]["inputs"]["seed"] = random.randint(0, 2**31 - 1)

        # 更新文件名前缀
        if save_node_id and save_node_id in wf:
            if "filename_prefix" in wf[save_node_id]["inputs"]:
                wf[save_node_id]["inputs"]["filename_prefix"] = filename_prefix

        # 提交任务
        prompt_id = self.queue_prompt(wf)
        print(f"  Task submitted, Prompt ID: {prompt_id}")

        # 等待完成
        result = self.wait_for_completion(prompt_id)

        # 获取生成的图片
        output_images = []
        for node_id, node_output in result.get("outputs", {}).items():
            if "images" in node_output:
                for img_info in node_output["images"]:
                    output_images.append(img_info)

        if not output_images:
            print("  Error: No generated image found")
            return None

        first_image = output_images[0]

        # 如果指定了输出目录，保存文件
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            image_data = self.get_image(
                first_image["filename"],
                first_image.get("subfolder", ""),
                first_image.get("type", "output")
            )
            output_path = os.path.join(output_dir, first_image["filename"])
            with open(output_path, 'wb') as f:
                f.write(image_data)
            return output_path

        # 否则返回 ComfyUI 中的文件名
        return first_image["filename"]
