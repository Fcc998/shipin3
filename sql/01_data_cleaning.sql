-- ============================================
-- 短视频平台数据分析 - 数据清洗模块
-- 功能：定义并过滤无效观看数据
-- ============================================

-- 创建视图：过滤无效观看后的有效数据
CREATE OR REPLACE VIEW valid_watch_logs AS
SELECT 
    w.user_id,
    w.video_id,
    w.watch_duration,
    w.is_completed,
    w.publish_date,
    w.category,
    v.video_duration,
    v.title
FROM watch_logs w
JOIN videos v ON w.video_id = v.id
WHERE 
    -- 条件1：观看时长至少3秒
    w.watch_duration >= 3
    -- 条件2：完播 或 观看超过视频总时长的10%
    AND (
        w.is_completed = '是' 
        OR w.watch_duration >= v.video_duration * 0.1
    );

-- 查看无效观看数据统计
SELECT 
    '原始数据总量' as 统计项,
    COUNT(*) as 数量
FROM watch_logs
UNION ALL
SELECT 
    '有效观看数量',
    COUNT(*)
FROM valid_watch_logs
UNION ALL
SELECT 
    '无效观看数量',
    COUNT(*) - (SELECT COUNT(*) FROM valid_watch_logs)
FROM watch_logs
UNION ALL
SELECT 
    '有效观看占比(%)',
    ROUND(
        (SELECT COUNT(*) FROM valid_watch_logs) * 100.0 / COUNT(*), 
        2
    )
FROM watch_logs;

-- 无效观看类型分析
SELECT 
    CASE 
        WHEN watch_duration < 3 THEN '观看时长<3秒'
        WHEN is_completed = '否' AND watch_duration < v.video_duration * 0.1 THEN '观看比例<10%'
        ELSE '其他'
    END as 无效类型,
    COUNT(*) as 数量,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as 占比
FROM watch_logs w
JOIN videos v ON w.video_id = v.id
WHERE watch_duration < 3 
   OR (is_completed = '否' AND watch_duration < v.video_duration * 0.1)
GROUP BY 
    CASE 
        WHEN watch_duration < 3 THEN '观看时长<3秒'
        WHEN is_completed = '否' AND watch_duration < v.video_duration * 0.1 THEN '观看比例<10%'
        ELSE '其他'
    END;
