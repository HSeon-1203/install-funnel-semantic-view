-- 떨어진 기간과 평소를 단계마다 견준다. 크게 벌어진 한 곳이 빠진 자리다
WITH a_installs AS (
    SELECT *, CASE WHEN install_date < '2025-04-07' THEN '평소' ELSE '하락' END AS period
    FROM install
    WHERE game_id = 'A' AND install_date BETWEEN '2025-03-03' AND '2025-04-20'
),

-- 맨 위 줄: 가입률이 실제로 얼마나 떨어졌나
whole AS (
    SELECT period, 0 AS step_order, '설치 → 24시간 안 가입 (전체)' AS move, {{signup_rate_24h}} AS rate
    FROM a_installs
    GROUP BY period
),

-- 첫 단계: 설치하고 앱을 켰나
base AS (
    SELECT period, {{base_installs}} AS base_installs
    FROM reach_base
    JOIN a_installs USING (install_id)
    GROUP BY period
),

opened AS (
    SELECT period, {{reached_installs}} AS reached_installs
    FROM step_reach
    JOIN a_installs USING (install_id)
    WHERE line = 'main' AND step_order = 1
    GROUP BY period
),

-- 나머지 단계: 바로 다음 단계로 넘어갔나
moves AS (
    SELECT period, step_order + 1 AS step_order, step_name || ' → ' || next_step_name AS move, {{next_step_rate}} AS rate
    FROM step_reach
    JOIN a_installs USING (install_id)
    WHERE line = 'main' AND next_step_name IS NOT NULL
    GROUP BY period, step_order, step_name, next_step_name
),

all_moves AS (
    SELECT * FROM whole
    UNION ALL
    SELECT period, 1, '설치 → 앱 실행', {{step_reach_rate}} FROM opened JOIN base USING (period)
    UNION ALL
    SELECT * FROM moves
)

SELECT
    b.move AS "어디에서 어디로",
    ROUND(100 * b.rate, 1) AS "평소(%)",
    ROUND(100 * d.rate, 1) AS "하락 기간(%)",
    ROUND(100 * (d.rate - b.rate), 1) AS "차이(%p)"
FROM all_moves AS b
JOIN all_moves AS d ON d.step_order = b.step_order AND d.period = '하락'
WHERE b.period = '평소'
ORDER BY b.step_order;
