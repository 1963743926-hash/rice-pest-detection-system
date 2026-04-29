"""
训练服务
"""

import os
import time
import threading
from datetime import datetime
from ultralytics import YOLO
from flask import current_app
from config import db
from models import TrainingRecord


class TrainingService:
    """训练服务类"""
    
    _current_training = None
    _training_thread = None
    
    @staticmethod
    def start_training(model_name='yolov8n-cls', epochs=100, image_size=224, batch_size=32):
        """开始训练"""
        if TrainingService._training_thread and TrainingService._current_training:
            if TrainingService._current_training.status == 'running':
                return {'success': False, 'message': '已有训练任务正在进行中'}
        
        # 创建训练记录
        train_record = TrainingRecord(
            model_name=model_name,
            epochs=epochs,
            status='running',
            start_time=datetime.now()
        )
        db.session.add(train_record)
        db.session.commit()
        
        # 启动训练线程
        TrainingService._training_thread = threading.Thread(
            target=TrainingService._train_in_background,
            args=(train_record.id, model_name, epochs, image_size, batch_size)
        )
        TrainingService._training_thread.daemon = True
        TrainingService._training_thread.start()
        
        return {
            'success': True,
            'message': '训练已启动',
            'training_id': train_record.id
        }
    
    @staticmethod
    def _train_in_background(train_id, model_name, epochs, image_size, batch_size):
        """后台训练"""
        from config import get_app
        
        app = get_app()
        if app is None:
            print("错误: Flask应用未初始化")
            return
        
        with app.app_context():
            try:
                # 获取训练记录
                train_record = TrainingRecord.query.get(train_id)
                train_record.status = 'running'
                db.session.commit()
                
                # 训练参数
                data_path = current_app.config['TRAIN_DATA_PATH']
                project = 'runs/classify'
                name = f'paddy_disease_{int(time.time())}'
                
                # 训练模型
                model = YOLO(f'{model_name}.pt')
                
                results = model.train(
                    data=data_path,
                    epochs=epochs,
                    imgsz=image_size,
                    batch=batch_size,
                    project=project,
                    name=name,
                    exist_ok=True,
                    device='0',
                    verbose=True,
                )
                
                # 更新训练记录
                train_record.status = 'completed'
                train_record.end_time = datetime.now()
                train_record.training_time = (train_record.end_time - train_record.start_time).total_seconds()
                
                # 获取最终指标
                if results and hasattr(results, 'results_dict'):
                    train_record.final_accuracy = results.results_dict.get('metrics/accuracy_top1', 0)
                    train_record.final_loss = results.results_dict.get('train/loss', 0)
                
                train_record.model_path = f'{project}/{name}/weights/best.pt'
                db.session.commit()
                
                print(f"训练完成! 准确率: {train_record.final_accuracy}")
                
            except Exception as e:
                print(f"训练失败: {e}")
                train_record = TrainingRecord.query.get(train_id)
                train_record.status = 'failed'
                train_record.end_time = datetime.now()
                db.session.commit()
    
    @staticmethod
    def get_training_status(training_id=None):
        """获取训练状态"""
        if training_id:
            record = TrainingRecord.query.get(training_id)
            if record:
                return record.to_dict()
            return None
        
        # 返回当前训练状态
        if TrainingService._current_training:
            return TrainingService._current_training.to_dict()
        return None
    
    @staticmethod
    def get_training_history(limit=10):
        """获取训练历史"""
        records = TrainingRecord.query.order_by(
            TrainingRecord.start_time.desc()
        ).limit(limit).all()
        return [r.to_dict() for r in records]
    
    @staticmethod
    def stop_training():
        """停止训练"""
        if TrainingService._current_training:
            TrainingService._current_training.status = 'stopped'
            db.session.commit()
            return {'success': True, 'message': '训练已停止'}
        return {'success': False, 'message': '没有正在进行的训练'}


# 创建训练服务
training_service = TrainingService()
