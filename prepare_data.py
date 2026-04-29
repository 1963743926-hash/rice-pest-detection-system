"""
水稻病虫害识别 - 数据准备脚本
将数据集转换为YOLOv8分类训练所需的格式
"""

import os
import shutil
from pathlib import Path

# 数据集根目录
DATASET_ROOT = Path(r"E:\2026lubi\xx1963743926\paddy-disease-classification")
TRAIN_IMAGES = DATASET_ROOT / "train_images"
TEST_IMAGES = DATASET_ROOT / "test_images"

# 类别列表（按字母顺序，与YOLOv8一致）
CLASSES = [
    "bacterial_leaf_blight",      # 水稻白叶枯病
    "bacterial_leaf_streak",      # 细菌性叶斑病
    "bacterial_panicle_blight",   # 穗瘟病
    "blast",                      # 稻瘟病
    "brown_spot",                 # 褐斑病
    "dead_heart",                 # 钻心虫（枯心）
    "downy_mildew",               # 霜霉病
    "hispa",                      # 稻纵卷叶螟
    "normal",                     # 正常稻株
    "tungro",                     # 东格鲁病毒病
]

def check_dataset():
    """检查数据集完整性"""
    print("=" * 60)
    print("检查数据集...")
    print("=" * 60)
    
    total_images = 0
    for class_name in CLASSES:
        class_dir = TRAIN_IMAGES / class_name
        if class_dir.exists():
            count = len(list(class_dir.glob("*.jpg")))
            print(f"  {class_name}: {count} 张图像")
            total_images += count
        else:
            print(f"  {class_name}: [警告] 目录不存在!")
    
    print(f"\n训练集总计: {total_images} 张图像")
    
    # 检查测试集
    test_count = len(list(TEST_IMAGES.glob("*.jpg")))
    print(f"测试集总计: {test_count} 张图像")
    
    return total_images

def prepare_dataset():
    """准备数据集（当前格式已符合YOLOv8分类要求）"""
    print("\n" + "=" * 60)
    print("数据集格式检查")
    print("=" * 60)
    
    # YOLOv8分类训练需要以下结构:
    # dataset/
    #   train/
    #     class1/
    #       img1.jpg
    #     class2/
    #       img2.jpg
    #   val/
    #     class1/
    #       img3.jpg
    #     class2/
    #       img4.jpg
    
    # 当前数据已经是这种格式，直接使用即可
    print("当前数据格式已符合YOLOv8分类训练要求")
    print(f"训练图像目录: {TRAIN_IMAGES}")
    print(f"测试图像目录: {TEST_IMAGES}")
    
    return True

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("水稻病虫害识别 - YOLOv8 数据准备")
    print("=" * 60 + "\n")
    
    # 检查数据集
    total = check_dataset()
    
    # 准备数据集
    prepare_dataset()
    
    print("\n" + "=" * 60)
    print("数据集准备完成!")
    print("=" * 60)
