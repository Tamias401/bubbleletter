-- 数据库迁移脚本（简化版）
-- 如果字段已存在会报错，但可以忽略（使用IGNORE或手动检查）

USE psychological_platform;

-- 添加AI回复字段
-- 如果字段已存在，会报错但可以忽略
ALTER TABLE questions 
ADD COLUMN ai_reply TEXT COMMENT 'AI生成的回复';

-- 添加转发标记字段
-- 如果字段已存在，会报错但可以忽略
ALTER TABLE questions 
ADD COLUMN forwarded_to_teacher BOOLEAN DEFAULT FALSE COMMENT '是否已转发给教师';

-- 创建预约表（如果不存在）
CREATE TABLE IF NOT EXISTS appointments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    question_id INT,
    real_name VARCHAR(50) NOT NULL,
    appointment_time VARCHAR(50) NOT NULL,
    status ENUM('pending', 'confirmed', 'cancelled', 'completed') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE SET NULL,
    INDEX idx_student_id (student_id),
    INDEX idx_status (status),
    INDEX idx_appointment_time (appointment_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

