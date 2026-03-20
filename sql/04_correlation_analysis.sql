-- ============================================
-- 短视频平台数据分析 - 相关性分析模块
-- 功能：分析完播率与视频时长之间的相关性
-- ============================================

-- 视频时长分箱统计
WITH duration_bins AS (
    SELECT 
        video_id,
        video_duration,
        CASE 
            WHEN video_duration <= 15 THEN '0-15秒'
            WHEN video_duration <= 30 THEN '15-30秒'
            WHEN video_duration <= 60 THEN '30-60秒'
            WHEN video_duration <= 120 THEN '60秒-2分钟'
            WHEN video_duration <= 300 THEN '2-5分钟'
            ELSE '5分钟以上'
        END AS 时长区间,
        CASE 
            WHEN video_duration <= 15 THEN 1
            WHEN video_duration <= 30 THEN 2
            WHEN video_duration <= 60 THEN 3
            WHEN video_duration <= 120 THEN 4
            WHEN video_duration <= 300 THEN 5
            ELSE 6
        END AS 区间排序
    FROM (SELECT DISTINCT video_id, video_duration FROM valid_watch_logs) t
)

SELECT 
    db.时长区间,
    COUNT(*) AS 视频数量,
    ROUND(AVG(v.video_duration), 2) AS 平均视频时长,
    ROUND(
        AVG(CASE WHEN v.is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100,
        2
    ) AS 平均完播率,
    ROUND(AVG(v.watch_duration), 2) AS 平均观看时长,
    ROUND(
        AVG(v.watch_duration) / AVG(v.video_duration) * 100,
        2
    ) AS 平均观看比例
FROM valid_watch_logs v
JOIN duration_bins db ON v.video_id = db.video_id
GROUP BY db.时长区间, db.区间排序
ORDER BY db.区间排序;

-- 相关系数计算（需要MySQL 8.0+ 或 PostgreSQL）
-- 皮尔逊相关系数
SELECT 
    '视频时长 vs 完播状态' AS 分析项,
    ROUND(
        (COUNT(*) * SUM(video_duration * (is_completed = '是')) - 
         SUM(video_duration) * SUM(is_completed = '是')) /
        SQRT(
            (COUNT(*) * SUM(video_duration * video_duration) - 
             SUM(video_duration) * SUM(video_duration)) *
            (COUNT(*) * SUM((is_completed = '是') * (is_completed = '是')) - 
             SUM(is_completed = '是') * SUM(is_completed = '是'))
        ),
        4
    ) AS 皮尔逊相关系数
FROM valid_watch_logs;

-- 按类别分析时长与完播率关系
SELECT 
    category AS 视频类别,
    CASE 
        WHEN video_duration <= 15 THEN '短视频(≤15s)'
        WHEN video_duration <= 60 THEN '中视频(15-60s)'
        ELSE '长视频(>60s)'
    END AS 视频长度类型,
    COUNT(*) AS 观看次数,
    ROUND(
        AVG(CASE WHEN is_completed = '是' THEN 1.0 ELSE 0.0 END) * 100,
        2
    ) AS 完播率
FROM valid_watch_logs
GROUP BY category, 
    CASE 
        WHEN video_duration <= 15 THEN '短视频(≤15s)'
        WHEN video_duration <= 60 THEN '中视频(15-60s)'
        ELSE '长视频(>60s)'
    END
ORDER BY category, 视频长度类型;
