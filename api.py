"""
API路由
"""

from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
import base64

from config import db
from models import DiseaseClass, PredictionRecord, TrainingRecord, DISEASE_CLASSES
from services.model_service import model_service, reload_model
from services.training_service import training_service
from services.visualization_service import visualization_service


api_bp = Blueprint('api', __name__)


# ==================== 通用接口 ====================

@api_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'message': '水稻病虫害识别系统运行中',
        'model_loaded': model_service._model_loaded
    })


@api_bp.route('/classes', methods=['GET'])
def get_classes():
    """获取所有病虫害类别"""
    classes = DiseaseClass.query.all()
    return jsonify({
        'success': True,
        'data': [c.to_dict() for c in classes]
    })


# ==================== 模型预测接口 ====================

@api_bp.route('/predict', methods=['POST'])
def predict():
    """
    预测病虫害接口
    支持文件上传或base64图片
    """
    try:
        # 检查是否有文件上传
        if 'image' in request.files:
            file = request.files['image']
            if file.filename == '':
                return jsonify({'success': False, 'message': '未选择文件'}), 400
            
            # 读取文件内容
            image_bytes = file.read()
            filename = secure_filename(file.filename)
            
            # 预测
            result = model_service.predict_from_bytes(image_bytes, filename)
            
            return jsonify({
                'success': True,
                'data': result
            })
        
        # 检查是否有base64图片
        elif request.json and 'image_base64' in request.json:
            image_data = request.json['image_base64']
            
            # 移除data:image/xxx;base64,前缀
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            # 解码base64
            image_bytes = base64.b64decode(image_data)
            filename = request.json.get('filename', 'upload.jpg')
            
            # 预测
            result = model_service.predict_from_bytes(image_bytes, filename)
            
            return jsonify({
                'success': True,
                'data': result
            })
        
        else:
            return jsonify({
                'success': False,
                'message': '请上传图片文件或提供base64图片数据'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'预测失败: {str(e)}'
        }), 500


@api_bp.route('/predict/batch', methods=['POST'])
def predict_batch():
    """批量预测接口"""
    try:
        if 'images' not in request.files:
            return jsonify({'success': False, 'message': '请上传图片文件'}), 400
        
        files = request.files.getlist('images')
        results = []
        
        for file in files:
            if file.filename:
                image_bytes = file.read()
                result = model_service.predict_from_bytes(
                    image_bytes,
                    secure_filename(file.filename)
                )
                results.append(result)
        
        return jsonify({
            'success': True,
            'data': results,
            'count': len(results)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'批量预测失败: {str(e)}'
        }), 500


@api_bp.route('/model/reload', methods=['POST'])
def model_reload():
    """重新加载模型"""
    try:
        model_path = request.json.get('model_path') if request.json else None
        reload_model(model_path)
        return jsonify({
            'success': True,
            'message': '模型重新加载成功'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'模型加载失败: {str(e)}'
        }), 500


@api_bp.route('/model/info', methods=['GET'])
def model_info():
    """获取模型信息"""
    return jsonify({
        'success': True,
        'data': {
            'model_loaded': model_service._model_loaded,
            'model_path': model_service._model.path if model_service._model else None,
            'classes': model_service._model.names if model_service._model else []
        }
    })


# ==================== 训练接口 ====================

@api_bp.route('/training/start', methods=['POST'])
def start_training():
    """开始训练"""
    try:
        data = request.json or {}
        
        model_name = data.get('model', 'yolov8n-cls')
        epochs = data.get('epochs', 50)
        image_size = data.get('image_size', 224)
        batch_size = data.get('batch_size', 32)
        
        result = training_service.start_training(
            model_name=model_name,
            epochs=epochs,
            image_size=image_size,
            batch_size=batch_size
        )
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'启动训练失败: {str(e)}'
        }), 500


@api_bp.route('/training/status/<int:training_id>', methods=['GET'])
def get_training_status(training_id):
    """获取训练状态"""
    status = training_service.get_training_status(training_id)
    if status:
        return jsonify({'success': True, 'data': status})
    return jsonify({'success': False, 'message': '训练记录不存在'}), 404


@api_bp.route('/training/history', methods=['GET'])
def get_training_history():
    """获取训练历史"""
    limit = request.args.get('limit', 10, type=int)
    history = training_service.get_training_history(limit)
    return jsonify({
        'success': True,
        'data': history
    })


@api_bp.route('/training/stop', methods=['POST'])
def stop_training():
    """停止训练"""
    result = training_service.stop_training()
    return jsonify(result)


# ==================== 可视化接口 ====================

@api_bp.route('/visualization/statistics', methods=['GET'])
def get_statistics():
    """获取统计信息"""
    stats = visualization_service.get_prediction_statistics()
    train_stats = visualization_service.get_training_statistics()
    
    return jsonify({
        'success': True,
        'data': {
            'prediction': stats,
            'training': train_stats
        }
    })


@api_bp.route('/visualization/predictions/recent', methods=['GET'])
def get_recent_predictions():
    """获取最近预测记录"""
    limit = request.args.get('limit', 20, type=int)
    predictions = visualization_service.get_recent_predictions(limit)
    return jsonify({
        'success': True,
        'data': predictions
    })


@api_bp.route('/visualization/trend', methods=['GET'])
def get_trend():
    """获取预测趋势"""
    days = request.args.get('days', 7, type=int)
    trend = visualization_service.get_prediction_trend(days)
    return jsonify({
        'success': True,
        'data': trend
    })


@api_bp.route('/visualization/class-accuracy', methods=['GET'])
def get_class_accuracy():
    """获取各类别准确率"""
    accuracy = visualization_service.get_class_accuracy()
    return jsonify({
        'success': True,
        'data': accuracy
    })


@api_bp.route('/visualization/chart/prediction', methods=['GET'])
def get_prediction_chart():
    """获取预测分布图"""
    img_buffer = visualization_service.generate_prediction_chart()
    if img_buffer:
        return send_file(img_buffer, mimetype='image/png')
    return jsonify({'success': False, 'message': '暂无数据'}), 404


@api_bp.route('/visualization/chart/trend', methods=['GET'])
def get_trend_chart():
    """获取趋势图"""
    img_buffer = visualization_service.generate_trend_chart()
    if img_buffer:
        return send_file(img_buffer, mimetype='image/png')
    return jsonify({'success': False, 'message': '暂无数据'}), 404


@api_bp.route('/visualization/chart/training', methods=['GET'])
def get_training_chart():
    """获取训练历史图"""
    img_buffer = visualization_service.generate_training_chart()
    if img_buffer:
        return send_file(img_buffer, mimetype='image/png')
    return jsonify({'success': False, 'message': '暂无数据'}), 404


# ==================== 记录查询接口 ====================

@api_bp.route('/records/predictions', methods=['GET'])
def get_prediction_records():
    """获取预测记录"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = PredictionRecord.query.order_by(
        PredictionRecord.prediction_time.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'success': True,
        'data': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })


@api_bp.route('/records/predictions/<int:record_id>', methods=['GET'])
def get_prediction_record(record_id):
    """获取单条预测记录"""
    record = PredictionRecord.query.get(record_id)
    if record:
        return jsonify({'success': True, 'data': record.to_dict()})
    return jsonify({'success': False, 'message': '记录不存在'}), 404


# ==================== 数据库初始化接口 ====================

@api_bp.route('/init/database', methods=['POST'])
def init_database():
    """初始化数据库"""
    try:
        # 创建表
        db.create_all()
        
        # 初始化病虫害类别
        init_disease_classes()
        
        return jsonify({
            'success': True,
            'message': '数据库初始化成功'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'数据库初始化失败: {str(e)}'
        }), 500


def init_disease_classes():
    """初始化病虫害类别数据"""
    for disease in DISEASE_CLASSES:
        exists = DiseaseClass.query.filter_by(class_id=disease['class_id']).first()
        if not exists:
            new_disease = DiseaseClass(**disease)
            db.session.add(new_disease)
    db.session.commit()
