"""
水稻病虫害识别 - YOLOv8 分类训练脚本
使用GPU: NVIDIA RTX 3090 24GB
目标: 最大化分类准确度
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from ultralytics import YOLO
import torch

# ==================== 配置参数 ====================
class Config:
    """训练配置参数 - 针对3090 24G优化，追求最高准确度"""

    # 数据集路径
    DATA_ROOT = r"/root/xx1963743926/paddy-disease-classification"
    TRAIN_IMAGES = os.path.join(DATA_ROOT, "train_images")

    # 模型配置 - 使用最大模型获取最高精度
    MODEL_NAME = "yolov8x-cls"  # 最大模型，3090 24G完全够用

    # 训练参数
    EPOCHS = 200                # 训练轮数，大模型需要更多轮次
    IMAGE_SIZE = 384            # 更大分辨率捕捉病害细节
    BATCH_SIZE = 64             # 3090 24G可支撑（x-cls + 384）
    PATIENCE = 30               # 早停耐心值，给大模型充分收敛时间
    SAVE_PERIOD = 10            # 每10轮保存一次

    # 优化器参数 - AdamW更适合分类任务
    OPTIMIZER = "AdamW"
    LR0 = 0.0005               # AdamW适合更小的初始学习率
    LRF = 0.01                  # 最终学习率 (LR0 * LRF)
    MOMENTUM = 0.937            # 动量
    WEIGHT_DECAY = 0.01         # AdamW推荐更大的权重衰减
    WARMUP_EPOCHS = 5           # 预热轮数，防止初期梯度不稳定

    # 数据增强 - 增强强度提升泛化能力
    HSV_HUE = 0.02              # 色调增强
    HSV_SATURATION = 0.75       # 饱和度增强
    HSV_VALUE = 0.5             # 亮度增强
    ROTATION = 25               # 更大旋转角度
    FLIP = 0.5                  # 翻转概率
    SCALE = 0.3                 # 缩放增强
    TRANSLATE = 0.1             # 平移增强
    MIXUP = 0.15                # Mixup增强，提升分类泛化
    ERASING = 0.2               # 随机擦除，防止过拟合

    # 其他
    PROJECT = "runs/classify"   # 输出目录
    NAME = "paddy_disease_v2"   # 新实验名称
    DEVICE = "0"                # GPU设备编号
    WORKERS = 8                 # 数据加载线程数，3090平台通常CPU也更强
    CACHE = True                # 缓存数据到内存
    AMP = True                  # 使用混合精度训练
    EXIST_OK = False            # 是否覆盖已有实验


def check_gpu():
    """检查GPU配置"""
    print("\n" + "=" * 60)
    print("GPU 配置检查")
    print("=" * 60)
    
    if torch.cuda.is_available():
        gpu_count = torch.cuda.device_count()
        print(f"检测到 {gpu_count} 个 GPU")
        
        for i in range(gpu_count):
            gpu_name = torch.cuda.get_device_name(i)
            gpu_mem = torch.cuda.get_device_properties(i).total_memory / 1024**3
            print(f"  GPU {i}: {gpu_name}")
            print(f"    显存: {gpu_mem:.1f} GB")
        
        return True
    else:
        print("警告: 未检测到 GPU，将使用 CPU 训练")
        return False


def train():
    """执行训练"""
    print("\n" + "=" * 60)
    print("YOLOv8 水稻病虫害分类训练")
    print("=" * 60)
    
    # 检查GPU
    has_gpu = check_gpu()
    
    # 加载预训练模型
    print(f"\n加载模型: {Config.MODEL_NAME}")
    model = YOLO(Config.MODEL_NAME + ".pt")
    
    # 训练参数
    results = model.train(
        # 数据相关
        data=Config.TRAIN_IMAGES,
        epochs=Config.EPOCHS,
        imgsz=Config.IMAGE_SIZE,
        batch=Config.BATCH_SIZE,
        workers=Config.WORKERS,
        cache=Config.CACHE,

        # 模型输出
        project=Config.PROJECT,
        name=Config.NAME,
        exist_ok=Config.EXIST_OK,

        # 设备
        device=Config.DEVICE if has_gpu else "cpu",

        # 优化器
        optimizer=Config.OPTIMIZER,
        lr0=Config.LR0,
        lrf=Config.LRF,
        momentum=Config.MOMENTUM,
        weight_decay=Config.WEIGHT_DECAY,
        warmup_epochs=Config.WARMUP_EPOCHS,

        # 训练策略
        patience=Config.PATIENCE,
        save_period=Config.SAVE_PERIOD,

        # 数据增强
        hsv_h=Config.HSV_HUE,
        hsv_s=Config.HSV_SATURATION,
        hsv_v=Config.HSV_VALUE,
        degrees=Config.ROTATION,
        flipud=Config.FLIP,
        fliplr=Config.FLIP,
        scale=Config.SCALE,
        translate=Config.TRANSLATE,
        mixup=Config.MIXUP,
        erasing=Config.ERASING,

        # 混合精度
        amp=Config.AMP if has_gpu else False,

        # 日志
        verbose=True,
        seed=42,
    )
    
    print("\n" + "=" * 60)
    print("训练完成!")
    print("=" * 60)
    
    # 打印最佳模型路径
    best_model = Path(Config.PROJECT) / Config.NAME / "weights" / "best.pt"
    if best_model.exists():
        print(f"\n最佳模型路径: {best_model}")
    
    return results


def predict(model_path, image_path):
    """使用训练好的模型进行预测"""
    print("\n" + "=" * 60)
    print("模型预测")
    print("=" * 60)
    
    # 加载模型
    model = YOLO(model_path)
    
    # 预测
    results = model(image_path)
    
    # 打印结果
    for result in results:
        probs = result.probs
        top5_idx = probs.top5
        top5_conf = probs.top5conf
        
        print(f"\n预测结果:")
        for idx, (class_idx, conf) in enumerate(zip(top5_idx[:5], top5_conf[:5])):
            class_name = model.names[class_idx]
            print(f"  {idx+1}. {class_name}: {conf:.4f}")


if __name__ == "__main__":
    # 执行训练
    train()
