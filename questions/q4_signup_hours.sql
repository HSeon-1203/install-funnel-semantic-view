-- 설치한 뒤 몇 시간 안에 가입하나. 아직 시간이 안 지난 설치는 빼고 센다
SELECT
    CAST(DATE_TRUNC('week', install_date) AS DATE) AS "설치한 주(월요일)",
    {{install_count}} AS "설치 수",
    {{matured_installs_7d}} AS "7일이 지난 설치 수",
    ROUND(100 * {{signup_rate_1h}}, 1) AS "1시간 안(%)",
    ROUND(100 * {{signup_rate_24h}}, 1) AS "24시간 안(%)",
    ROUND(100 * {{signup_rate_72h}}, 1) AS "72시간 안(%)",
    ROUND(100 * {{signup_rate_7d}}, 1) AS "7일 안(%)"
FROM install
WHERE game_id = 'A' AND install_date BETWEEN '2025-04-21' AND '2025-05-11'
GROUP BY 1
ORDER BY 1;
