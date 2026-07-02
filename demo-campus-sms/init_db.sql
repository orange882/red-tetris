-- 校园学生管理系统 demo - 数据库初始化脚本
-- 来自 SDD §七 M-010
-- 密码哈希算法：SHA256(password + 'sms_demo_salt_2026')
-- admin 密码 123456 的哈希：aa394a56bed63fba5b52ffabbf656fc09a3307da705811c37403c4c51a45ee47

CREATE DATABASE IF NOT EXISTS campus_sms_demo DEFAULT CHARSET utf8mb4;
USE campus_sms_demo;

DROP TABLE IF EXISTS student_score;
DROP TABLE IF EXISTS student_info;
DROP TABLE IF EXISTS sys_notice;
DROP TABLE IF EXISTS class_info;
DROP TABLE IF EXISTS sys_user;

CREATE TABLE sys_user (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    real_name VARCHAR(20) NOT NULL,
    role_type TINYINT NOT NULL DEFAULT 3 COMMENT '1=管理员 2=教师 3=学生',
    phone VARCHAR(11) DEFAULT '',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '0=禁用 1=正常',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE class_info (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    class_name VARCHAR(50) NOT NULL,
    class_no VARCHAR(20) NOT NULL UNIQUE,
    teacher_id INT UNSIGNED
) ENGINE=InnoDB;

CREATE TABLE student_info (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    student_no VARCHAR(20) NOT NULL UNIQUE,
    student_name VARCHAR(20) NOT NULL,
    class_id INT UNSIGNED,
    user_id INT UNSIGNED,
    FOREIGN KEY (class_id) REFERENCES class_info(id),
    FOREIGN KEY (user_id) REFERENCES sys_user(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE student_score (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    student_id INT UNSIGNED NOT NULL,
    subject_name VARCHAR(20) NOT NULL,
    score DECIMAL(5,1) NOT NULL,
    exam_term VARCHAR(20) NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_info(id) ON DELETE CASCADE,
    UNIQUE INDEX idx_student_subject (student_id, subject_name, exam_term)
) ENGINE=InnoDB;

CREATE TABLE sys_notice (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(100) NOT NULL,
    content TEXT NOT NULL,
    create_user INT UNSIGNED,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 初始数据
INSERT INTO sys_user (username, password, real_name, role_type) VALUES
('admin', 'aa394a56bed63fba5b52ffabbf656fc09a3307da705811c37403c4c51a45ee47', '超级管理员', 1);

INSERT INTO class_info (class_name, class_no) VALUES
('高三(1)班', '20260301'),
('高三(2)班', '20260302');

-- 示例学生（密码 = 学号 202601001，SHA256 哈希已计算好）
INSERT INTO sys_user (username, password, real_name, role_type) VALUES
('202601001', 'e9450ab0b054a02b9ecb0c509be6c75563ecc458078d89b99b20e6b8ba640952', '张三', 3);

INSERT INTO student_info (student_no, student_name, class_id, user_id) VALUES
('202601001', '张三', 1, 2);
