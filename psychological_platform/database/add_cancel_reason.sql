-- 添加cancel_reason字段到appointments表
USE psychological_platform;

ALTER TABLE appointments 
ADD COLUMN IF NOT EXISTS cancel_reason TEXT NULL 
COMMENT '取消原因' 
AFTER status;

