-- iOS에만 뜨는 추적 동의 창. 분모도 iOS 설치로 맞춘다
WITH base AS (
    SELECT i.game_id, i.game_name, {{base_installs}} AS base_installs
    FROM reach_base
    JOIN install AS i USING (install_id)
    WHERE i.os = 'ios' AND i.install_date BETWEEN '2025-03-24' AND '2025-05-10'
    GROUP BY i.game_id, i.game_name
),

shown AS (
    SELECT i.game_id, {{reached_installs}} AS reached_installs, {{next_step_rate}} AS allow_rate
    FROM step_reach
    JOIN install AS i USING (install_id)
    WHERE line = 'tracking' AND step_order = 1 AND os_scope = 'ios'
      AND i.install_date BETWEEN '2025-03-24' AND '2025-05-10'
    GROUP BY i.game_id
)

SELECT
    b.game_name AS "게임",
    base_installs AS "iOS 설치 수",
    reached_installs AS "창이 뜬 설치 수",
    ROUND(100 * {{step_reach_rate}}, 1) AS "창이 뜬 비율(%)",
    ROUND(100 * allow_rate, 1) AS "뜬 것 가운데 허용(%)"
FROM base AS b
JOIN shown USING (game_id)
ORDER BY game_id;
