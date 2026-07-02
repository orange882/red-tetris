-- 30 秒建库脚本
CREATE DATABASE IF NOT EXISTS hello_demo DEFAULT CHARSET utf8mb4;
USE hello_demo;
-- counter 表会自动创建（见 app.py 第 24 行的 CREATE TABLE IF NOT EXISTS）
