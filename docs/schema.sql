-- Comments SPA database schema for MySQL Workbench.
-- Open via File > Import > Reverse Engineer MySQL Create Script.
-- The application itself runs on PostgreSQL; types are mapped to MySQL equivalents.
-- Django service tables (groups, permissions, sessions, admin log, JWT blacklist) are omitted.

CREATE DATABASE IF NOT EXISTS comments_spa CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE comments_spa;

CREATE TABLE users (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    password      VARCHAR(128) NOT NULL COMMENT 'Password hash',
    last_login    DATETIME(6)  NULL,
    is_superuser  TINYINT(1)   NOT NULL DEFAULT 0,
    first_name    VARCHAR(150) NOT NULL DEFAULT '',
    last_name     VARCHAR(150) NOT NULL DEFAULT '',
    is_staff      TINYINT(1)   NOT NULL DEFAULT 0,
    is_active     TINYINT(1)   NOT NULL DEFAULT 1,
    date_joined   DATETIME(6)  NOT NULL,
    username      VARCHAR(50)  NOT NULL COMMENT 'Latin letters and digits',
    email         VARCHAR(254) NOT NULL,
    home_page     VARCHAR(500) NOT NULL DEFAULT '',
    PRIMARY KEY (id),
    UNIQUE KEY users_username_ci_uniq (username),
    UNIQUE KEY users_email_ci_uniq (email)
) ENGINE=InnoDB COMMENT='Registered users';

CREATE TABLE comments (
    id          BIGINT       NOT NULL AUTO_INCREMENT,
    user_id     BIGINT       NULL COMMENT 'NULL for guest comments',
    parent_id   BIGINT       NULL COMMENT 'Comment being replied to; NULL for top-level',
    root_id     BIGINT       NULL COMMENT 'Top-level comment of the thread; NULL for top-level',
    user_name   VARCHAR(50)  NOT NULL,
    email       VARCHAR(254) NOT NULL,
    home_page   VARCHAR(500) NOT NULL DEFAULT '',
    text        LONGTEXT     NOT NULL COMMENT 'Validated XHTML subset',
    ip_address  VARCHAR(45)  NULL COMMENT 'Client IP address',
    user_agent  VARCHAR(512) NOT NULL DEFAULT '' COMMENT 'Client User-Agent',
    created_at  DATETIME(6)  NOT NULL,
    PRIMARY KEY (id),
    KEY comments_user_idx (user_id),
    KEY comments_parent_idx (parent_id),
    KEY comments_root_idx (root_id),
    KEY comments_root_created_idx (created_at, id),
    KEY comments_root_name_idx (user_name, id),
    KEY comments_root_email_idx (email, id),
    CONSTRAINT comments_user_fk FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL,
    CONSTRAINT comments_parent_fk FOREIGN KEY (parent_id) REFERENCES comments (id) ON DELETE CASCADE,
    CONSTRAINT comments_root_fk FOREIGN KEY (root_id) REFERENCES comments (id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='Comments and replies';

CREATE TABLE attachments (
    id             BIGINT            NOT NULL AUTO_INCREMENT,
    comment_id     BIGINT            NOT NULL,
    kind           VARCHAR(10)       NOT NULL COMMENT 'image or text',
    original_name  VARCHAR(255)      NOT NULL,
    storage_key    VARCHAR(255)      NOT NULL COMMENT 'Object key in S3-compatible storage',
    content_type   VARCHAR(100)      NOT NULL,
    size           INT UNSIGNED      NOT NULL COMMENT 'Size in bytes',
    width          SMALLINT UNSIGNED NULL,
    height         SMALLINT UNSIGNED NULL,
    created_at     DATETIME(6)       NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY attachments_comment_uniq (comment_id),
    UNIQUE KEY attachments_storage_key_uniq (storage_key),
    CONSTRAINT attachments_comment_fk FOREIGN KEY (comment_id) REFERENCES comments (id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='File attached to a comment';
