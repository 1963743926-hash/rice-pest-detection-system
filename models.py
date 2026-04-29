"""
数据库模型定义
"""

from datetime import datetime
from config import db


class DiseaseClass(db.Model):
    """病虫害类别表"""
    __tablename__ = 'disease_classes'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    class_id = db.Column(db.Integer, nullable=False, unique=True)  # YOLO分类ID
    name_en = db.Column(db.String(50), nullable=False)  # 英文名称
    name_cn = db.Column(db.String(50), nullable=False)  # 中文名称
    description = db.Column(db.Text)  # 描述
    remedy = db.Column(db.Text)  # 防治措施
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关联
    records = db.relationship(
        'PredictionRecord',
        back_populates='disease_class',
        lazy=True,
        foreign_keys='PredictionRecord.disease_class_id',
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'class_id': self.class_id,
            'name_en': self.name_en,
            'name_cn': self.name_cn,
            'description': self.description,
            'remedy': self.remedy
        }


class PredictionRecord(db.Model):
    """预测记录表"""
    __tablename__ = 'prediction_records'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    image_name = db.Column(db.String(200), nullable=False)  # 图像名称
    image_path = db.Column(db.String(500))  # 图像路径
    disease_class_id = db.Column(db.Integer, db.ForeignKey('disease_classes.class_id'))  # 预测类别ID
    confidence = db.Column(db.Float, nullable=False)  # 置信度
    prediction_time = db.Column(db.DateTime, default=datetime.now)  # 预测时间
    
    # 关联的病虫害类别
    disease_class = db.relationship(
        'DiseaseClass',
        back_populates='records',
        foreign_keys=[disease_class_id],
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'image_name': self.image_name,
            'disease_class': self.disease_class.name_cn if self.disease_class else '未知',
            'disease_class_en': self.disease_class.name_en if self.disease_class else 'unknown',
            'confidence': round(self.confidence, 4),
            'prediction_time': self.prediction_time.strftime('%Y-%m-%d %H:%M:%S')
        }


class TrainingRecord(db.Model):
    """训练记录表"""
    __tablename__ = 'training_records'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    model_name = db.Column(db.String(50), nullable=False)  # 模型名称
    epochs = db.Column(db.Integer, nullable=False)  # 训练轮数
    final_accuracy = db.Column(db.Float)  # 最终准确率
    final_loss = db.Column(db.Float)  # 最终损失
    training_time = db.Column(db.Float)  # 训练时间(秒)
    start_time = db.Column(db.DateTime, default=datetime.now)  # 开始时间
    end_time = db.Column(db.DateTime)  # 结束时间
    status = db.Column(db.String(20), default='running')  # 状态: running, completed, failed
    model_path = db.Column(db.String(500))  # 模型路径
    
    def to_dict(self):
        return {
            'id': self.id,
            'model_name': self.model_name,
            'epochs': self.epochs,
            'final_accuracy': round(self.final_accuracy, 4) if self.final_accuracy else None,
            'final_loss': round(self.final_loss, 4) if self.final_loss else None,
            'training_time': round(self.training_time, 2) if self.training_time else None,
            'start_time': self.start_time.strftime('%Y-%m-%d %H:%M:%S'),
            'end_time': self.end_time.strftime('%Y-%m-%d %H:%M:%S') if self.end_time else None,
            'status': self.status,
            'model_path': self.model_path
        }


# 病虫害类别数据
DISEASE_CLASSES = [
    {'class_id': 0, 'name_en': 'bacterial_leaf_blight', 'name_cn': '水稻白叶枯病',
     'description': '由黄单胞杆菌引起，叶片出现黄白色条纹病斑', 'remedy': '使用噻霉酮、氯溴异氰尿酸等药剂防治'},
    {'class_id': 1, 'name_en': 'bacterial_leaf_streak', 'name_cn': '细菌性叶斑病',
     'description': '叶片出现褐色短条纹病斑，逐渐扩大', 'remedy': '及时排水、增施钾肥、药剂防治'},
    {'class_id': 2, 'name_en': 'bacterial_panicle_blight', 'name_cn': '穗瘟病',
     'description': '穗颈及枝梗受害，变褐色或黑褐色', 'remedy': '破口期和齐穗期喷药防治'},
    {'class_id': 3, 'name_en': 'blast', 'name_cn': '稻瘟病',
     'description': '叶、茎、穗均可受害，出现灰绿色病斑', 'remedy': '选用抗病品种、加强肥水管理、药剂防治'},
    {'class_id': 4, 'name_en': 'brown_spot', 'name_cn': '褐斑病',
     'description': '叶片出现椭圆形褐色病斑', 'remedy': '增施有机肥、及时排水、药剂防治'},
    {'class_id': 5, 'name_en': 'dead_heart', 'name_cn': '钻心虫（枯心）',
     'description': '水稻心叶枯死，形成枯心苗', 'remedy': '及时拔除病株、药剂防治、点灯诱蛾'},
    {'class_id': 6, 'name_en': 'downy_mildew', 'name_cn': '霜霉病',
     'description': '叶片出现黄白色条纹，表面有霜霉状物', 'remedy': '及时排水、药剂防治'},
    {'class_id': 7, 'name_en': 'hispa', 'name_cn': '稻纵卷叶螟',
     'description': '叶片纵卷成筒状，幼虫在内取食', 'remedy': '及时用药防治、注意保护天敌'},
    {'class_id': 8, 'name_en': 'normal', 'name_cn': '正常稻株',
     'description': '水稻生长正常，无病虫害', 'remedy': '继续保持良好管理'},
    {'class_id': 9, 'name_en': 'tungro', 'name_cn': '东格鲁病毒病',
     'description': '叶片出现黄绿相间的条纹，植株矮化', 'remedy': '防治传毒媒介、选用抗病品种'},
]


def init_disease_classes():
    """初始化病虫害类别数据"""
    for disease in DISEASE_CLASSES:
        exists = DiseaseClass.query.filter_by(class_id=disease['class_id']).first()
        if not exists:
            new_disease = DiseaseClass(**disease)
            db.session.add(new_disease)
    db.session.commit()
