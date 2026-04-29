"""
模型加载和预测服务
"""

import os
import time
import torch
import numpy as np
from PIL import Image
from ultralytics import YOLO
from flask import current_app
from models import PredictionRecord, DiseaseClass


class ModelService:
    """模型服务类"""
    
    _instance = None
    _model = None
    _model_loaded = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @property
    def model(self):
        """获取模型实例"""
        if not self._model_loaded:
            self.load_model()
        return self._model
    
    def load_model(self, model_path=None):
        """加载模型，默认自动查找最新最好的模型"""
        if model_path is None:
            try:
                model_path = current_app.config['MODEL_PATH']
            except RuntimeError:
                # 不在 Flask 上下文中时，直接自动查找
                from config import find_latest_best_model
                model_path = find_latest_best_model()

        print(f"正在加载模型: {model_path}")
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"模型文件不存在: {model_path}")
        
        try:
            self._model = YOLO(model_path)
            self._model_loaded = True
            print("模型加载成功!")
            return True
        except Exception as e:
            print(f"模型加载失败: {e}")
            raise
    
    def predict(self, image_path, save_record=True):
        """
        预测图像
        
        Args:
            image_path: 图像路径
            save_record: 是否保存预测记录
            
        Returns:
            dict: 预测结果
        """
        if not self._model_loaded:
            self.load_model()
        
        # 执行预测
        results = self._model(image_path, verbose=False)
        
        result = results[0]
        probs = result.probs
        
        # 获取预测类别和置信度
        top1_idx = probs.top1
        top1_conf = probs.top1conf.item()
        
        # 获取所有类别的概率 - 兼容不同格式
        prob_data = probs.data
        if hasattr(prob_data, 'tolist'):
            all_probs = prob_data[0].tolist() if prob_data.dim() > 1 else prob_data.tolist()
        else:
            all_probs = list(prob_data) if isinstance(prob_data, (list, tuple)) else [prob_data]
        
        # 从模型获取类别名称
        class_names = self._model.names
        
        # 构建结果
        prediction_result = {
            'class_id': int(top1_idx),
            'class_name_en': class_names[top1_idx],
            'confidence': round(float(top1_conf), 4),
            'all_predictions': [
                {
                    'class_id': i,
                    'class_name_en': class_names[i],
                    'confidence': round(float(prob), 4)
                }
                for i, prob in enumerate(all_probs)
            ]
        }
        
        # 保存预测记录到数据库
        if save_record:
            from config import db
            record = PredictionRecord(
                image_name=os.path.basename(image_path),
                image_path=image_path,
                disease_class_id=top1_idx,
                confidence=top1_conf
            )
            db.session.add(record)
            db.session.commit()
            prediction_result['record_id'] = record.id
        
        # 添加中文名称和防治措施
        disease_info = DiseaseClass.query.filter_by(class_id=top1_idx).first()
        if disease_info:
            prediction_result['class_name_cn'] = disease_info.name_cn
            prediction_result['description'] = disease_info.description
            prediction_result['remedy'] = disease_info.remedy
        else:
            prediction_result['class_name_cn'] = '未知'
            prediction_result['description'] = ''
            prediction_result['remedy'] = ''
        
        return prediction_result
    
    def predict_from_bytes(self, image_bytes, filename, save_record=True):
        """
        从字节数据预测
        
        Args:
            image_bytes: 图像字节数据
            filename: 文件名
            save_record: 是否保存预测记录
            
        Returns:
            dict: 预测结果
        """
        from werkzeug.utils import secure_filename
        from flask import current_app
        import uuid
        
        # 保存上传的图像
        upload_folder = current_app.config['UPLOAD_FOLDER']
        ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else 'jpg'
        unique_filename = f"{uuid.uuid4().hex}.{ext}"
        image_path = os.path.join(upload_folder, unique_filename)
        
        # 保存图像
        with open(image_path, 'wb') as f:
            f.write(image_bytes)
        
        # 预测
        result = self.predict(image_path, save_record)
        
        # 返回相对路径
        result['image_path'] = f"/uploads/{unique_filename}"
        
        return result


# 创建模型服务单例
model_service = ModelService()


def reload_model(model_path=None):
    """重新加载模型，默认自动查找最新最好的模型"""
    model_service._model = None
    model_service._model_loaded = False
    if model_path is None:
        from config import find_latest_best_model
        model_path = find_latest_best_model()
    return model_service.load_model(model_path)
