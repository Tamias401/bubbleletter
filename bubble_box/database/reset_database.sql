-- 重置数据库脚本（谨慎使用：会删除所有数据）
-- 使用方法：mysql -u root -p < reset_database.sql

USE psychological_platform;

-- 删除所有表（按依赖顺序）
DROP TABLE IF EXISTS replies;
DROP TABLE IF EXISTS questions;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;

-- 重新创建表（执行init.sql中的表创建语句）
-- 或者直接执行：
-- source init.sql;

