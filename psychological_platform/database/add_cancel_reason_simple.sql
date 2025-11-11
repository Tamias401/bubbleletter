-- 添加cancel_reason字段到appointments表（简化版本）
USE psychological_platform;

-- 直接添加字段，如果已存在会报错但可以忽略
ALTER TABLE appointments 
ADD COLUMN cancel_reason TEXT NULL COMMENT '取消原因' AFTER status;

