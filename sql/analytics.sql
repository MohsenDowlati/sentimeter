-- report: analysis_coverage

SELECT
    d.name AS dataset,
    COUNT(p.id) AS total_posts,
    COUNT(sr.id) AS analyzed_posts,
    COUNT(p.id) - COUNT(sr.id) AS unprocessed_posts,
    ROUND(
        100.0 * COUNT(sr.id)
        / NULLIF(COUNT(p.id), 0),
        2
    ) AS coverage_pct
FROM datasets AS d
LEFT JOIN posts AS p
    ON p.dataset_id = d.id
LEFT JOIN sentiment_results AS sr
    ON sr.post_id = p.id
    AND sr.engine = %s
    AND sr.library_version = %s
    AND sr.config_hash = %s
WHERE d.name IN (
    'twitter-entity',
    'twitter-airline',
    'uci-reviews'
)
GROUP BY d.id, d.name
ORDER BY d.name;


-- report: sentiment_distribution

SELECT
    d.name AS dataset,
    sr.predicted_label AS sentiment,
    COUNT(*) AS total_posts,
    ROUND(
        100.0 * COUNT(*)
        / SUM(COUNT(*)) OVER (PARTITION BY d.id),
        2
    ) AS percentage
FROM sentiment_results AS sr
INNER JOIN posts AS p
    ON p.id = sr.post_id
INNER JOIN datasets AS d
    ON d.id = p.dataset_id
WHERE sr.engine = %s
    AND sr.library_version = %s
    AND sr.config_hash = %s
    AND d.name IN (
        'twitter-entity',
        'twitter-airline',
        'uci-reviews'
    )
GROUP BY d.id, d.name, sr.predicted_label
ORDER BY d.name, percentage DESC;


-- report: dataset_comparison

SELECT
    d.name AS dataset,
    COUNT(*) AS analyzed_posts,
    SUM(
        CASE WHEN sr.predicted_label = 'positive'
        THEN 1 ELSE 0 END
    ) AS positive_posts,
    SUM(
        CASE WHEN sr.predicted_label = 'negative'
        THEN 1 ELSE 0 END
    ) AS negative_posts,
    SUM(
        CASE WHEN sr.predicted_label = 'neutral'
        THEN 1 ELSE 0 END
    ) AS neutral_posts,
    ROUND(AVG(sr.compound_score), 4) AS avg_compound
FROM sentiment_results AS sr
INNER JOIN posts AS p
    ON p.id = sr.post_id
INNER JOIN datasets AS d
    ON d.id = p.dataset_id
WHERE sr.engine = %s
    AND sr.library_version = %s
    AND sr.config_hash = %s
    AND d.name IN (
        'twitter-entity',
        'twitter-airline',
        'uci-reviews'
    )
GROUP BY d.id, d.name
ORDER BY avg_compound DESC;


-- report: entity_comparison

SELECT
    d.name AS dataset,
    p.entity,
    COUNT(*) AS total_posts,
    ROUND(
        100.0 * SUM(
            CASE WHEN sr.predicted_label = 'positive'
            THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS positive_pct,
    ROUND(
        100.0 * SUM(
            CASE WHEN sr.predicted_label = 'negative'
            THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS negative_pct,
    ROUND(
        100.0 * SUM(
            CASE WHEN sr.predicted_label = 'neutral'
            THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS neutral_pct,
    ROUND(AVG(sr.compound_score), 4) AS avg_compound
FROM sentiment_results AS sr
INNER JOIN posts AS p
    ON p.id = sr.post_id
INNER JOIN datasets AS d
    ON d.id = p.dataset_id
WHERE sr.engine = %s
    AND sr.library_version = %s
    AND sr.config_hash = %s
    AND p.entity IS NOT NULL
    AND d.name IN (
        'twitter-entity',
        'twitter-airline',
        'uci-reviews'
    )
GROUP BY d.id, d.name, p.entity
HAVING COUNT(*) >= 10
ORDER BY d.name, negative_pct DESC, p.entity;


-- report: top_entities

WITH entity_sentiment AS (
    SELECT
        d.name AS dataset,
        p.entity,
        COUNT(*) AS total_posts,
        AVG(sr.compound_score) AS avg_compound
    FROM sentiment_results AS sr
    INNER JOIN posts AS p
        ON p.id = sr.post_id
    INNER JOIN datasets AS d
        ON d.id = p.dataset_id
    WHERE sr.engine = %s
        AND sr.library_version = %s
        AND sr.config_hash = %s
        AND p.entity IS NOT NULL
        AND d.name IN (
            'twitter-entity',
            'twitter-airline',
            'uci-reviews'
        )
    GROUP BY d.id, d.name, p.entity
    HAVING COUNT(*) >= 10
),
ranked_entities AS (
    SELECT
        dataset,
        entity,
        total_posts,
        ROUND(avg_compound, 4) AS avg_compound,
        ROW_NUMBER() OVER (
            PARTITION BY dataset
            ORDER BY avg_compound DESC, entity
        ) AS entity_rank
    FROM entity_sentiment
)
SELECT
    dataset,
    entity,
    total_posts,
    avg_compound,
    entity_rank
FROM ranked_entities
WHERE entity_rank <= 3
ORDER BY dataset, entity_rank;


-- report: label_agreement

SELECT
    d.name AS dataset,
    p.ground_truth,
    sr.predicted_label,
    COUNT(*) AS total_posts
FROM sentiment_results AS sr
INNER JOIN posts AS p
    ON p.id = sr.post_id
INNER JOIN datasets AS d
    ON d.id = p.dataset_id
WHERE sr.engine = %s
    AND sr.library_version = %s
    AND sr.config_hash = %s
    AND p.ground_truth IS NOT NULL
    AND d.name IN (
        'twitter-entity',
        'twitter-airline',
        'uci-reviews'
    )
GROUP BY
    d.id,
    d.name,
    p.ground_truth,
    sr.predicted_label
ORDER BY
    d.name,
    p.ground_truth,
    sr.predicted_label;