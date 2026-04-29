-- 水稻病虫害识别系统数据库初始化脚本
-- 创建数据库: paddy_disease
-- 使用方法: mysql -u root -p < init.sql

CREATE DATABASE IF NOT EXISTS paddy_disease DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE paddy_disease;

-- 病虫害类别表
CREATE TABLE IF NOT EXISTS disease_classes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    class_id INT NOT NULL UNIQUE,
    name_en VARCHAR(50) NOT NULL,
    name_cn VARCHAR(50) NOT NULL,
    description TEXT,
    remedy TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 预测记录表
CREATE TABLE IF NOT EXISTS prediction_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    image_name VARCHAR(200) NOT NULL,
    image_path VARCHAR(500),
    disease_class_id INT,
    confidence FLOAT NOT NULL,
    prediction_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (disease_class_id) REFERENCES disease_classes(class_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 训练记录表
CREATE TABLE IF NOT EXISTS training_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model_name VARCHAR(50) NOT NULL,
    epochs INT NOT NULL,
    final_accuracy FLOAT,
    final_loss FLOAT,
    training_time FLOAT,
    start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    end_time DATETIME,
    status VARCHAR(20) DEFAULT 'running',
    model_path VARCHAR(500)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 插入病虫害类别数据
INSERT INTO disease_classes (class_id, name_en, name_cn, description, remedy) VALUES
(0, 'bacterial_leaf_blight', '水稻白叶枯病', '由黄单胞杆菌引起，叶片出现黄白色条纹病斑', '使用噻霉酮、氯溴异氰尿酸等药剂防治'),
(1, 'bacterial_leaf_streak', '细菌性叶斑病', '叶片出现褐色短条纹病斑，逐渐扩大', '及时排水、增施钾肥、药剂防治'),
(2, 'bacterial_panicle_blight', '穗瘟病', '穗颈及枝梗受害，变褐色或黑褐色', '破口期和齐穗期喷药防治'),
(3, 'blast', '稻瘟病', '叶、茎、穗均可受害，出现灰绿色病斑', '选用抗病品种、加强肥水管理、药剂防治'),
(4, 'brown_spot', '褐斑病', '叶片出现椭圆形褐色病斑', '增施有机肥、及时排水、药剂防治'),
(5, 'dead_heart', '钻心虫（枯心）', '水稻心叶枯死，形成枯心苗', '及时拔除病株、药剂防治、点灯诱蛾'),
(6, 'downy_mildew', '霜霉病', '叶片出现黄白色条纹，表面有霜霉状物', '及时排水、药剂防治'),
(7, 'hispa', '稻纵卷叶螟', '叶片纵卷成筒状，幼虫在内取食', '及时用药防治、注意保护天敌'),
(8, 'normal', '正常稻株', '水稻生长正常，无病虫害', '继续保持良好管理'),
(9, 'tungro', '东格鲁病毒病', '叶片出现黄绿相间的条纹，植株矮化', '防治传毒媒介、选用抗病品种');
