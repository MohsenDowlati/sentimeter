-- Sentimeter database schema
-- Compatible with MySQL 8.4 LTS

SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS datasets (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,

    name VARCHAR(150) NOT NULL,
    source_url VARCHAR(2048) NOT NULL,
    description TEXT NULL,

    imported_at DATETIME(6) NOT NULL
        DEFAULT CURRENT_TIMESTAMP(6),

    PRIMARY KEY (id),

    CONSTRAINT uq_datasets_name
        UNIQUE (name)

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS posts (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,

    dataset_id BIGINT UNSIGNED NOT NULL,

    source_record_key VARCHAR(191)
        COLLATE utf8mb4_0900_bin NOT NULL,

    entity VARCHAR(255) NULL,

    raw_text TEXT NOT NULL,

    original_label VARCHAR(50) NULL,

    ground_truth VARCHAR(16)
        COLLATE utf8mb4_0900_bin NULL,

    created_at DATETIME(6) NOT NULL
        DEFAULT CURRENT_TIMESTAMP(6),

    PRIMARY KEY (id),

    CONSTRAINT fk_posts_dataset
        FOREIGN KEY (dataset_id)
        REFERENCES datasets (id)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT,

    CONSTRAINT uq_posts_source_record
        UNIQUE (dataset_id, source_record_key),

    CONSTRAINT chk_posts_ground_truth
        CHECK (
            ground_truth IS NULL
            OR ground_truth IN (
                'positive',
                'negative',
                'neutral'
            )
        ),

    CONSTRAINT chk_posts_raw_text
        CHECK (CHAR_LENGTH(TRIM(raw_text)) > 0),

    INDEX idx_posts_dataset_ground_truth (
        dataset_id,
        ground_truth
    ),

    INDEX idx_posts_entity (entity)

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS sentiment_results (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,

    post_id BIGINT UNSIGNED NOT NULL,

    engine VARCHAR(50)
        COLLATE utf8mb4_0900_bin NOT NULL,

    library_version VARCHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    config_hash CHAR(64)
        CHARACTER SET ascii
        COLLATE ascii_bin NOT NULL,

    cleaned_text TEXT NOT NULL,

    predicted_label VARCHAR(16)
        COLLATE utf8mb4_0900_bin NOT NULL,

    positive_score DECIMAL(7,6) NOT NULL,
    negative_score DECIMAL(7,6) NOT NULL,
    neutral_score DECIMAL(7,6) NOT NULL,
    compound_score DECIMAL(7,6) NOT NULL,

    analyzed_at DATETIME(6) NOT NULL
        DEFAULT CURRENT_TIMESTAMP(6),

    PRIMARY KEY (id),

    CONSTRAINT fk_results_post
        FOREIGN KEY (post_id)
        REFERENCES posts (id)
        ON DELETE RESTRICT
        ON UPDATE RESTRICT,

    CONSTRAINT uq_results_analysis
        UNIQUE (
            post_id,
            engine,
            library_version,
            config_hash
        ),

    CONSTRAINT chk_results_label
        CHECK (
            predicted_label IN (
                'positive',
                'negative',
                'neutral'
            )
        ),

    CONSTRAINT chk_results_positive
        CHECK (positive_score BETWEEN 0 AND 1),

    CONSTRAINT chk_results_negative
        CHECK (negative_score BETWEEN 0 AND 1),

    CONSTRAINT chk_results_neutral
        CHECK (neutral_score BETWEEN 0 AND 1),

    CONSTRAINT chk_results_compound
        CHECK (compound_score BETWEEN -1 AND 1),

    CONSTRAINT chk_results_cleaned_text
        CHECK (CHAR_LENGTH(TRIM(cleaned_text)) > 0),

    INDEX idx_results_predicted_label (
        predicted_label
    ),

    INDEX idx_results_engine_version (
        engine,
        library_version
    ),

    INDEX idx_results_analyzed_at (
        analyzed_at
    )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;