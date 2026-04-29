# 水稻病虫害识别系统

基于YOLOv8的微信小程序水稻病虫害识别系统。

## 项目结构

```
.
├── backend/                    # Flask后端
│   ├── app.py                  # 应用入口
│   ├── config.py               # 配置
│   ├── models.py               # 数据库模型
│   ├── api.py                  # API路由
│   ├── services/               # 服务层
│   │   ├── model_service.py    # 模型预测服务
│   │   ├── training_service.py # 训练服务
│   │   └── visualization_service.py # 可视化服务
│   ├── requirements.txt        # 后端依赖
│   └── init.sql               # 数据库初始化
│
├── frontend/                   # 微信小程序前端
│   ├── app.js                 # 应用入口
│   ├── app.json               # 配置
│   └── pages/                  # 页面
│       ├── index/             # 首页
│       ├── identify/          # 识别页
│       ├── history/           # 历史记录
│       ├── training/          # 模型训练
│       └── statistics/        # 数据统计
│
├── runs/                      # 训练好的模型
│   └── classify/
│       └── runs/classify/paddy_disease_v1/weights/best.pt
│
└── README.md
```

## 环境要求

- Python 3.8+
- MySQL 5.7+
- PyTorch 2.0+
- 微信开发者工具

## 快速开始

### 1. 数据库设置

```bash
# 创建数据库
mysql -u root -p < backend/init.sql
```

### 2. 后端配置

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量(可选)
export MYSQL_HOST=localhost
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD=your_password
export MYSQL_DATABASE=paddy_disease
```

### 3. 启动后端

```bash
python app.py
```

服务地址: http://localhost:5000

### 4. 微信小程序配置

1. 打开微信开发者工具
2. 导入 `frontend` 目录
3. 修改 `app.js` 中的 `apiBaseUrl` 为实际服务器地址

## API接口

### 通用接口
- `GET /api/health` - 健康检查
- `GET /api/classes` - 获取病虫害类别
- `POST /api/init/database` - 初始化数据库

### 预测接口
- `POST /api/predict` - 图像预测
- `POST /api/model/reload` - 重新加载模型

### 训练接口
- `POST /api/training/start` - 开始训练
- `GET /api/training/status/{id}` - 获取训练状态
- `GET /api/training/history` - 获取训练历史

### 可视化接口
- `GET /api/visualization/statistics` - 统计信息
- `GET /api/visualization/chart/prediction` - 预测分布图
- `GET /api/visualization/chart/trend` - 趋势图

## 病虫害类别

| ID | 英文名称 | 中文名称 |
|----|----------|----------|
| 0 | bacterial_leaf_blight | 水稻白叶枯病 |
| 1 | bacterial_leaf_streak | 细菌性叶斑病 |
| 2 | bacterial_panicle_blight | 穗瘟病 |
| 3 | blast | 稻瘟病 |
| 4 | brown_spot | 褐斑病 |
| 5 | dead_heart | 钻心虫（枯心） |
| 6 | downy_mildew | 霜霉病 |
| 7 | hispa | 稻纵卷叶螟 |
| 8 | normal | 正常稻株 |
| 9 | tungro | 东格鲁病毒病 |

## 功能特性

- 拍照/相册选择水稻图像识别
- 显示识别结果和置信度
- 提供病虫害描述和防治措施
- 查看识别历史记录
- 重新训练模型
- 数据可视化统计

## 部署

### 本地部署
```bash
# 后端
python app.py

# 使用nginx反向代理
```

### 服务器部署
1. 安装依赖
2. 配置MySQL数据库
3. 启动Flask服务(使用gunicorn)
4. 部署微信小程序

## 注意事项

1. 确保GPU可用以加速模型推理
2. 首次使用需初始化数据库
3. 小程序需配置服务器域名
