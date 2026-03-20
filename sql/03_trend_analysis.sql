-- ============================================
-- 短视频平台数据分析 - 趋势分析模块
-- 功能：计算每日新增播放量及周环比变化
-- ============================================

-- 每日播放量统计
WITH daily_stats AS (
    SELECT 
        DATE(publish_date) AS 日期,
        COUNT(*) AS 当日播放量,
        COUNT(DISTINCT user_id) AS 当日活跃用户数,
        COUNT(DISTINCT video_id) AS 当日播放视频数,
        ROUND(
            AVG(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100,
            2
        ) AS 当日完播率
    FROM valid_watch_logs
    GROUP BY DATE(publish_date)
),

-- 计算周播放量
weekly_stats AS (
    SELECT 
        日期,
        当日播放量,
        当日活跃用户数,
        当日播放视频数,
        当日完播率,
        YEARWEEK(日期) AS 周标识,
        SUM(当日播放量) OVER (
            PARTITION BY YEARWEEK(日期)
            ORDER BY 日期
            ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
        ) AS 当周累计播放量
    FROM daily_stats
)

SELECT 
    日期,
    当日播放量,
    当日活跃用户数,
    当日播放视频数,
    当日完播率,
    当周累计播放量,
    -- 上周同期播放量
    LAG(当周累计播放量, 7) OVER (ORDER BY 日期) AS 上周同期播放量,
    -- 周环比变化（百分比）
    ROUND(
        (当周累计播放量 - LAG(当周累计播放量, 7) OVER (ORDER BY 日期)) 
        * 100.0 / NULLIF(LAG(当周累计播放量, 7) OVER (ORDER BY 日期), 0),
        2
    ) AS 周环比变化_百分比,
    -- 日环比变化
    ROUND(
        (当日播放量 - LAG(当日播放量, 1) OVER (ORDER BY 日期)) 
        * 100.0 / NULLIF(LAG(当日播放量, 1) OVER (ORDER BY 日期), 0),
        2
    ) AS 日环比变化_百分比
FROM weekly_stats
ORDER BY 日期 DESC;

-- 周汇总统计
SELECT 
    YEARWEEK(publish_date) AS 周,
    MIN(DATE(publish_date)) AS 周开始日期,
    MAX(DATE(publish_date)) AS 周结束日期,
    COUNT(*) AS 周播放量,
    COUNT(DISTINCT user_id) AS 周活跃用户数,
    ROUND(
        AVG(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100,
        2
    ) AS 周平均完播率,
    -- 周环比
    ROUND(
        (COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY YEARWEEK(publish_date))) 
        * 100.0 / NULLIF(LAG(COUNT(*)) OVER (ORDER BY YEARWEEK(publish_date)), 0),
        2
    ) AS 周环比_百分比
FROM valid_watch_logs
GROUP BY YEARWEEK(publish_date)
ORDER BY 周 DESC;
