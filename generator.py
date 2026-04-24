import torch
import random
from comfy import model_management

class CustomResolutionGenerator:
    """
    自定义分辨率生成器 - 支持随机模式和预设分辨率选择
    包含832x1216、1216x832、1280x720、1280x960等您指定的分辨率
    """


  # 完整的预设分辨率库 (已移除所有512x分辨率，更新640系列)
    PRESET_RESOLUTIONS = [  # 这里需要缩进
        # 您指定的核心分辨率
        (832, 1216),   # 竖屏比例
        (1216, 832),   # 横屏比例  
        (1280, 720),   # 16:9横屏
        (1280, 960),   # 4:3横屏
        (1440, 960),   # 3:2横屏
        (640, 1280),   # 竖屏1:2比例
        (1280, 640),   # 横屏2:1比例
        # 其他常用分辨率 (不含512x系列)
        (768, 768),    # 方形高清
        (768, 1344),   # 竖屏9:16
        (960, 1440),   # 2:3横屏
        (1344, 768),   # 横屏16:9
        (1024, 1024),  # 方形高清
        (1216, 1216),  # 方形高清
    ]   
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["random", "sequential", "custom"], {
                    "default": "random",
                    "description": "random:随机选择 preset:顺序选择 custom:自定义尺寸"
                }),
                "batch_size": ("INT", {
                    "default": 1, 
                    "min": 1, 
                    "max": 64,
                    "description": "生成的批次大小"
                }),
            },
            "optional": {
                "seed": ("INT", {
                    "default": 0, 
                    "min": 0, 
                    "max": 0xffffffffffffffff,
                    "description": "随机种子(0表示真随机)"
                }),
                "custom_width": ("INT", {
                    "default": 512, 
                    "min": 64, 
                    "max": 2048,
                    "description": "自定义宽度"
                }),
                "custom_height": ("INT", {
                    "default": 512, 
                    "min": 64, 
                    "max": 2048,
                    "description": "自定义高度"
                }),
                "resolution_index": ("INT", {
                    "default": 0, 
                    "min": 0, 
                    "max": len(cls.PRESET_RESOLUTIONS)-1,
                    "description": "预设分辨率索引(sequential模式使用)"
                }),
            }
        }
    
    RETURN_TYPES = ("LATENT", "INT", "INT", "STRING")
    RETURN_NAMES = ("latent", "width", "height", "resolution_info")
    FUNCTION = "generate"
    CATEGORY = "image/generation"
    DESCRIPTION = "生成包含指定分辨率的潜在向量"
    
    def generate(self, mode, batch_size, seed=0, custom_width=512, custom_height=512, resolution_index=0):
        # 设置随机种子
        if seed != 0:
            random.seed(seed)
            torch.manual_seed(seed)
        
        # 分辨率选择逻辑
        if mode == "random":
            width, height = random.choice(self.PRESET_RESOLUTIONS)
            resolution_source = f"random_{self.PRESET_RESOLUTIONS.index((width, height))}"
        elif mode == "sequential":
            if 0 <= resolution_index < len(self.PRESET_RESOLUTIONS):
                width, height = self.PRESET_RESOLUTIONS[resolution_index]
                resolution_source = f"sequential_{resolution_index}"
            else:
                width, height = self.PRESET_RESOLUTIONS
                resolution_source = "sequential_0(default)"
        else:  # custom模式
            width, height = custom_width, custom_height
            resolution_source = "custom"
        
        # 确保分辨率能被8整除（兼容模型要求）
        width = (width // 8) * 8
        height = (height // 8) * 8
        
        # 生成潜在向量
        latent = torch.zeros([batch_size, 4, height // 8, width // 8])
        
        # 构建分辨率信息
        aspect_ratio = round(width / height, 2)
        resolution_info = f"{width}x{height} (宽高比:{aspect_ratio}, 模式:{resolution_source})"
        
        print(f"分辨率生成器: {resolution_info}")
        
        return ({"samples": latent}, width, height, resolution_info)
