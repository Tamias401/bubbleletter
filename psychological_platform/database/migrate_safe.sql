-- 数据库迁移脚本（安全版 - 手动检查后执行）
-- 使用方法：先检查字段是否存在，然后手动执行相应的ALTER语句

USE psychological_platform;

-- ============================================
-- 第一步：检查字段是否存在
-- ============================================
-- 执行以下查询检查字段是否存在：
-- 
-- SELECT COLUMN_NAME 
-- FROM INFORMATION_SCHEMA.COLUMNS 
-- WHERE TABLE_SCHEMA = 'psychological_platform' 
--   AND TABLE_NAME = 'questions' 
--   AND COLUMN_NAME IN ('ai_reply', 'forwarded_to_teacher');
--
-- 如果查询结果为空或只有部分字段，继续执行下面的ALTER语句
-- ============================================

-- 添加AI回复字段（如果查询结果显示没有ai_reply，执行这个）
-- ALTER TABLE questions ADD COLUMN ai_reply TEXT COMMENT 'AI生成的回复';

-- 添加转发标记字段（如果查询结果显示没有forwarded_to_teacher，执行这个）
-- ALTER TABLE questions ADD COLUMN forwarded_to_teacher BOOLEAN DEFAULT FALSE COMMENT '是否已转发给教师';

-- 创建预约表（这个可以安全执行，因为使用了IF NOT EXISTS）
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

