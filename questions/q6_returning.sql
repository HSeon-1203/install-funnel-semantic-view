-- 이벤트 기간에 가입률이 떨어진 것이, 예전 유저가 다시 설치해서인지 본다
SELECT
    CASE WHEN install_date < '2025-04-21' THEN '평소 (3/24 ~ 4/20)' ELSE '이벤트 (4/21 ~ 5/10)' END AS "기간",
    {{install_count}} AS "설치 수",
    ROUND(100 * {{returning_share}}, 1) AS "예전 유저 비율(%)",
    ROUND(100 * {{signup_rate_24h}}, 1) AS "24시간 안 가입률(%)",
    ROUND(100 * {{signup_rate_24h_new}}, 1) AS "예전 유저 뺀 가입률(%)"
FROM install
WHERE game_id = 'B' AND install_date BETWEEN '2025-03-24' AND '2025-05-10'
GROUP BY 1
ORDER BY MIN(install_date);
