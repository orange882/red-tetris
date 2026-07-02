CREATE DATABASE IF NOT EXISTS red_tetris DEFAULT CHARSET utf8mb4;
USE red_tetris;

CREATE TABLE IF NOT EXISTS t_user (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL COMMENT 'SHA-256加盐哈希',
    role_type TINYINT NOT NULL DEFAULT 2 COMMENT '1=管理员 2=普通用户',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '0=禁用 1=正常',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX idx_username (username),
    INDEX idx_role_status (role_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS t_score (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNSIGNED NOT NULL,
    score INT UNSIGNED NOT NULL COMMENT '本局得分',
    lines INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '消除行数',
    duration INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '游戏时长(秒)',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_time (user_id, create_time DESC),
    INDEX idx_user_score (user_id, score DESC),
    CONSTRAINT fk_score_user FOREIGN KEY (user_id) REFERENCES t_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO t_user (username, password, role_type) VALUES
('admin', 'a]PLACEHOLDER_ADMIN_HASH[/a]', 1);