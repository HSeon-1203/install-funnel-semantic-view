-- 설치를 많이 데려온 캠페인이 가입도 많이 데려왔나
SELECT
    game_name AS "게임",
    campaign_name AS "캠페인",
    media AS "매체",
    {{install_count}} AS "설치 수",
    ROUND(100 * {{signup_rate_24h}}, 1) AS "24시간 안 가입률(%)",
    ROUND(100 * {{signup_rate_7d}}, 1) AS "7일 안 가입률(%)"
FROM install
WHERE install_date BETWEEN '2025-03-03' AND '2025-05-04'
GROUP BY game_name, campaign_name, media
ORDER BY game_name, "설치 수" DESC;
