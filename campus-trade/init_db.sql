CREATE DATABASE IF NOT EXISTS campus_trade DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_general_ci;
USE campus_trade;

CREATE TABLE trade_user (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    nickname VARCHAR(30) DEFAULT '',
    avatar VARCHAR(200) DEFAULT '',
    phone VARCHAR(20) DEFAULT '',
    role_type TINYINT NOT NULL DEFAULT 2 COMMENT '1=管理员 2=普通用户',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '0=禁用 1=正常',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_username (username),
    INDEX idx_role_status (role_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE trade_category (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(20) NOT NULL UNIQUE,
    sort_order INT DEFAULT 0,
    UNIQUE INDEX uk_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE trade_sub_category (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    category_id INT UNSIGNED NOT NULL,
    name VARCHAR(20) NOT NULL,
    sort_order INT DEFAULT 0,
    INDEX idx_category_id (category_id),
    FOREIGN KEY (category_id) REFERENCES trade_category(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE trade_goods (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    seller_id INT UNSIGNED NOT NULL,
    title VARCHAR(100) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    original_price DECIMAL(10,2) DEFAULT 0,
    sub_category_id INT UNSIGNED NOT NULL,
    images VARCHAR(1000) DEFAULT '',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '0=下架 1=在售 2=已售出',
    view_count INT DEFAULT 0,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_seller (seller_id),
    INDEX idx_category (sub_category_id),
    INDEX idx_status_time (status, create_time),
    FULLTEXT INDEX idx_title (title),
    FOREIGN KEY (seller_id) REFERENCES trade_user(id) ON DELETE CASCADE,
    FOREIGN KEY (sub_category_id) REFERENCES trade_sub_category(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE trade_order (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    order_no VARCHAR(32) NOT NULL UNIQUE,
    goods_id INT UNSIGNED NOT NULL,
    buyer_id INT UNSIGNED NOT NULL,
    seller_id INT UNSIGNED NOT NULL,
    goods_title VARCHAR(100) NOT NULL,
    goods_price DECIMAL(10,2) NOT NULL,
    status TINYINT NOT NULL DEFAULT 0 COMMENT '0=待支付 1=待发货 2=待收货 3=已完成 4=已取消',
    delivery_info VARCHAR(200) DEFAULT '',
    pay_time DATETIME DEFAULT NULL,
    ship_time DATETIME DEFAULT NULL,
    complete_time DATETIME DEFAULT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_order_no (order_no),
    INDEX idx_buyer (buyer_id, status),
    INDEX idx_seller (seller_id, status),
    FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE RESTRICT,
    FOREIGN KEY (buyer_id) REFERENCES trade_user(id) ON DELETE RESTRICT,
    FOREIGN KEY (seller_id) REFERENCES trade_user(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE trade_comment (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    goods_id INT UNSIGNED NOT NULL,
    user_id INT UNSIGNED NOT NULL,
    content VARCHAR(500) NOT NULL,
    reply_to INT UNSIGNED DEFAULT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_goods (goods_id),
    FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES trade_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE trade_favorite (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNSIGNED NOT NULL,
    goods_id INT UNSIGNED NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_user_goods (user_id, goods_id),
    FOREIGN KEY (user_id) REFERENCES trade_user(id) ON DELETE CASCADE,
    FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE trade_follow (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    follower_id INT UNSIGNED NOT NULL,
    following_id INT UNSIGNED NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_follower_following (follower_id, following_id),
    FOREIGN KEY (follower_id) REFERENCES trade_user(id) ON DELETE CASCADE,
    FOREIGN KEY (following_id) REFERENCES trade_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE trade_report (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    goods_id INT UNSIGNED NOT NULL,
    reporter_id INT UNSIGNED NOT NULL,
    reason VARCHAR(500) NOT NULL,
    status TINYINT NOT NULL DEFAULT 0 COMMENT '0=待处理 1=已下架 2=已驳回',
    handler_id INT UNSIGNED DEFAULT NULL,
    handle_time DATETIME DEFAULT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE,
    FOREIGN KEY (reporter_id) REFERENCES trade_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO trade_user (username, password, nickname, role_type) VALUES
('admin', 'f4819aad7273904bd77382b38a18bb1d44fef1bc3da542b777b5f7cd49fbf1f7', '管理员', 1);

INSERT INTO trade_category (name, sort_order) VALUES
('数码', 1), ('教材', 2), ('生活', 3), ('运动', 4), ('其他', 5);

INSERT INTO trade_sub_category (category_id, name, sort_order) VALUES
(1, '手机', 1), (1, '电脑', 2), (1, '配件', 3),
(2, '专业教材', 1), (2, '通识教材', 2), (2, '考研资料', 3),
(3, '日用品', 1), (3, '装饰', 2), (3, '小家电', 3),
(4, '球类', 1), (4, '健身', 2), (4, '户外', 3),
(5, '其他', 1);