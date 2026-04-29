"""
Flask应用入口
"""

import os
from flask import send_from_directory
from config import create_app, db
from models import init_disease_classes

# 创建Flask应用
app = create_app()


# 提供上传文件的访问
@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    """提供上传文件的访问"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# 初始化数据库和数据
def init_db():
    """初始化数据库"""
    with app.app_context():
        # 创建所有表
        db.create_all()
        
        # 初始化病虫害类别数据
        init_disease_classes()
        
        print("数据库初始化完成!")


if __name__ == '__main__':
    # 初始化数据库
    init_db()
    
    # 启动应用
    print("\n" + "=" * 60)
    print("水稻病虫害识别系统 - 后端服务")
    print("=" * 60)
    print("服务地址: http://192.168.141.245:5000")
    print("API文档: http://192.168.141.245:5000/api/health")

    # print("服务地址: http://localhost:5000")
    # print("API文档: http://localhost:5000/api/health")
    print("=" * 60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
