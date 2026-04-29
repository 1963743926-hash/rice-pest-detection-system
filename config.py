"""
Flask应用配置和模型加载
"""

import os
import glob
from pathlib import Path
from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

# 项目根目录
BASE_DIR = Path(__file__).parent.parent


def find_latest_best_model():
    """
    自动查找 runs 目录下最新最好的模型。
    遍历 runs/ 下所有 best.pt 文件，按修改时间排序，返回最新的那个。
    """
    runs_dir = str(BASE_DIR / 'runs')
    # 递归搜索所有 best.pt
    pattern = os.path.join(runs_dir, '**', 'best.pt')
    best_files = glob.glob(pattern, recursive=True)

    if not best_files:
        # 回退到默认路径
        return str(BASE_DIR / 'runs' / 'classify' / 'runs' / ' classify' / 'paddy_disease_v1' / 'weights' / 'best.pt')

    # 按文件修改时间排序，取最新的
    best_files.sort(key=lambda f: os.path.getmtime(f), reverse=True)
    latest = best_files[0]
    print(f"[自动选择模型] 找到 {len(best_files)} 个模型，使用最新的: {latest}")
    return latest

# Flask应用配置
class Config:
    """应用配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'paddy-disease-secret-key-2024')
    
    # MySQL数据库配置
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = os.environ.get('MYSQL_PORT', '3307')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '123456')
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE', 'paddy_disease')
    
    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # 模型配置 - 自动查找 runs 目录下最新最好的模型
    MODEL_PATH = os.environ.get('MODEL_PATH', find_latest_best_model())
    MODEL_IMAGE_SIZE = 224
    
    # 上传配置
    UPLOAD_FOLDER = str(BASE_DIR / 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'webp'}
    
    # 训练配置
    TRAIN_DATA_PATH = str(BASE_DIR / 'paddy-disease-classification' / 'train_images')


def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # 初始化全局app实例（用于后台线程）
    init_app(app)
    
    # 启用CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # 初始化数据库
    db.init_app(app)
    
    # 确保上传目录存在
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # 注册蓝图
    from api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    return app


# 初始化数据库
db = SQLAlchemy()

# 全局app实例（用于后台线程）
_app_instance = None

def init_app(application):
    """初始化全局app实例"""
    global _app_instance
    _app_instance = application

def get_app():
    """获取全局app实例"""
    return _app_instance
