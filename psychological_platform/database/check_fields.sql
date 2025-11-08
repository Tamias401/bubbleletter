-- 检查字段是否存在的查询脚本

USE psychological_platform;

-- 检查ai_reply字段
SELECT 
    CASE 
        WHEN COUNT(*) > 0 THEN '字段 ai_reply 已存在'
        ELSE '字段 ai_reply 不存在，需要添加'
    END AS ai_reply_status
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'psychological_platform' 
  AND TABLE_NAME = 'questions' 
  AND COLUMN_NAME = 'ai_reply';

-- 检查forwarded_to_teacher字段
SELECT 
    CASE 
        WHEN COUNT(*) > 0 THEN '字段 forwarded_to_teacher 已存在'
        ELSE '字段 forwarded_to_teacher 不存在，需要添加'
    END AS forwarded_status
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'psychological_platform' 
  AND TABLE_NAME = 'questions' 
  AND COLUMN_NAME = 'forwarded_to_teacher';

-- 检查appointments表
SELECT 
    CASE 
        WHEN COUNT(*) > 0 THEN '表 appointments 已存在'
        ELSE '表 appointments 不存在，需要创建'
    END AS appointments_status
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'psychological_platform' 
  AND TABLE_NAME = 'appointments';

