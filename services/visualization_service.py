"""
可视化数据服务
"""

import os
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from datetime import datetime, timedelta
from collections import Counter
from flask import current_app, send_file
from config import db
from models import PredictionRecord, TrainingRecord, DiseaseClass
import io


# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False


class VisualizationService:
    """可视化服务类"""
    
    @staticmethod
    def get_prediction_statistics():
        """获取预测统计信息"""
        # 总预测数量
        total = PredictionRecord.query.count()
        
        # 今日预测数量
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_count = PredictionRecord.query.filter(
            PredictionRecord.prediction_time >= today
        ).count()
        
        # 准确率统计（基于置信度）
        high_conf = PredictionRecord.query.filter(
            PredictionRecord.confidence >= 0.9
        ).count()
        
        # 各类别预测数量
        class_counts = db.session.query(
            DiseaseClass.name_cn,
            DiseaseClass.name_en,
            PredictionRecord.disease_class_id,
            db.func.count(PredictionRecord.id)
        ).join(
            PredictionRecord,
            PredictionRecord.disease_class_id == DiseaseClass.class_id
        ).group_by(
            DiseaseClass.class_id
        ).all()
        
        return {
            'total_predictions': total,
            'today_predictions': today_count,
            'high_confidence_count': high_conf,
            'class_distribution': [
                {
                    'name_cn': row[0],
                    'name_en': row[1],
                    'class_id': row[2],
                    'count': row[3]
                }
                for row in class_counts
            ]
        }
    
    @staticmethod
    def get_recent_predictions(limit=20):
        """获取最近的预测记录"""
        records = PredictionRecord.query.order_by(
            PredictionRecord.prediction_time.desc()
        ).limit(limit).all()
        
        result = []
        for r in records:
            item = r.to_dict()
            # 获取疾病中文名
            disease = DiseaseClass.query.filter_by(class_id=r.disease_class_id).first()
            if disease:
                item['disease_class_cn'] = disease.name_cn
                item['description'] = disease.description
            result.append(item)
        
        return result
    
    @staticmethod
    def get_prediction_trend(days=7):
        """获取预测趋势（按天统计）"""
        start_date = datetime.now() - timedelta(days=days)
        
        predictions = PredictionRecord.query.filter(
            PredictionRecord.prediction_time >= start_date
        ).all()
        
        # 按天统计
        daily_counts = Counter()
        for p in predictions:
            date_key = p.prediction_time.strftime('%Y-%m-%d')
            daily_counts[date_key] += 1
        
        # 填充缺失的日期
        trend = []
        for i in range(days + 1):
            date = (start_date + timedelta(days=i)).strftime('%Y-%m-%d')
            trend.append({
                'date': date,
                'count': daily_counts.get(date, 0)
            })
        
        return trend
    
    @staticmethod
    def get_class_accuracy():
        """获取各类别预测准确率（基于置信度模拟）"""
        classes = DiseaseClass.query.all()
        
        result = []
        for cls in classes:
            predictions = PredictionRecord.query.filter(
                PredictionRecord.disease_class_id == cls.class_id
            ).all()
            
            if predictions:
                avg_conf = sum(p.confidence for p in predictions) / len(predictions)
                high_conf_ratio = sum(1 for p in predictions if p.confidence >= 0.9) / len(predictions)
            else:
                avg_conf = 0
                high_conf_ratio = 0
            
            result.append({
                'class_id': cls.class_id,
                'name_cn': cls.name_cn,
                'name_en': cls.name_en,
                'total_predictions': len(predictions),
                'avg_confidence': round(avg_conf, 4),
                'high_confidence_ratio': round(high_conf_ratio, 4)
            })
        
        return result
    
    @staticmethod
    def get_training_statistics():
        """获取训练统计信息"""
        # 总训练次数
        total_trainings = TrainingRecord.query.count()
        
        # 成功训练次数
        successful_trainings = TrainingRecord.query.filter(
            TrainingRecord.status == 'completed'
        ).count()
        
        # 平均准确率
        completed = TrainingRecord.query.filter(
            TrainingRecord.status == 'completed',
            TrainingRecord.final_accuracy.isnot(None)
        ).all()
        
        avg_accuracy = 0
        if completed:
            avg_accuracy = sum(t.final_accuracy for t in completed) / len(completed)
        
        # 最近训练记录
        recent_trainings = TrainingRecord.query.order_by(
            TrainingRecord.start_time.desc()
        ).limit(5).all()
        
        return {
            'total_trainings': total_trainings,
            'successful_trainings': successful_trainings,
            'avg_accuracy': round(avg_accuracy, 4),
            'recent_trainings': [t.to_dict() for t in recent_trainings]
        }
    
    @staticmethod
    def generate_prediction_chart():
        """生成预测分布饼图"""
        stats = VisualizationService.get_prediction_statistics()
        
        if not stats['class_distribution']:
            return None
        
        # 准备数据
        labels = [d['name_cn'] for d in stats['class_distribution']]
        sizes = [d['count'] for d in stats['class_distribution']]
        
        # 颜色
        colors = plt.cm.Set3(range(len(labels)))
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title('水稻病虫害预测分布', fontsize=14, fontweight='bold')
        
        # 保存到内存
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
        img_buffer.seek(0)
        plt.close()
        
        return img_buffer
    
    @staticmethod
    def generate_trend_chart():
        """生成预测趋势图"""
        trend = VisualizationService.get_prediction_trend(7)
        
        dates = [t['date'][-5:] for t in trend]  # 只显示月-日
        counts = [t['count'] for t in trend]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(dates, counts, marker='o', linewidth=2, markersize=8, color='#2E86AB')
        ax.fill_between(dates, counts, alpha=0.3, color='#2E86AB')
        ax.set_xlabel('日期', fontsize=12)
        ax.set_ylabel('预测数量', fontsize=12)
        ax.set_title('近7天预测趋势', fontsize=14, fontweight='bold')
        ax.grid(True, linestyle='--', alpha=0.7)
        
        # 保存到内存
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
        img_buffer.seek(0)
        plt.close()
        
        return img_buffer
    
    @staticmethod
    def generate_training_chart():
        """生成训练历史图"""
        trainings = TrainingRecord.query.filter(
            TrainingRecord.status == 'completed'
        ).order_by(TrainingRecord.start_time.desc()).limit(10).all()
        
        if not trainings:
            return None
        
        trainings = list(reversed(trainings))
        
        epochs = [f"#{t.id}" for t in trainings]
        accuracies = [t.final_accuracy * 100 for t in trainings]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(epochs, accuracies, color='#28A745', alpha=0.8)
        ax.set_xlabel('训练批次', fontsize=12)
        ax.set_ylabel('准确率 (%)', fontsize=12)
        ax.set_title('训练准确率历史', fontsize=14, fontweight='bold')
        ax.set_ylim(0, 100)
        ax.grid(True, axis='y', linestyle='--', alpha=0.7)
        
        # 添加数值标签
        for bar, acc in zip(bars, accuracies):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                   f'{acc:.1f}%', ha='center', va='bottom', fontsize=9)
        
        # 保存到内存
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
        img_buffer.seek(0)
        plt.close()
        
        return img_buffer


# 创建可视化服务
visualization_service = VisualizationService()
