-- 게임마다 자기 순서대로, 설치한 사람이 단계마다 얼마나 남나
WITH base AS (
    SELECT i.game_id, i.game_name, {{base_installs}} AS base_installs
    FROM reach_base
    JOIN install AS i USING (install_id)
    WHERE i.install_date BETWEEN '2025-03-24' AND '2025-04-06'
    GROUP BY i.game_id, i.game_name
),

reached AS (
    SELECT
        i.game_id,
        step_order,
        step_name,
        {{reached_installs}} AS reached_installs,
        {{next_step_rate}} AS next_rate,
        {{seconds_from_install_median}} AS seconds
    FROM step_reach
    JOIN install AS i USING (install_id)
    WHERE line = 'main' AND i.install_date BETWEEN '2025-03-24' AND '2025-04-06'
    GROUP BY i.game_id, step_order, step_name
)

SELECT
    b.game_name AS "게임",
    step_order AS "순서",
    step_name AS "단계",
    reached_installs AS "도달한 설치 수",
    ROUND(100 * {{step_reach_rate}}, 1) AS "설치 대비 도달률(%)",
    ROUND(100 * next_rate, 1) AS "다음 단계로 넘어간 비율(%)",
    ROUND(seconds, 0) AS "설치부터 걸린 시간(초)"
FROM reached
JOIN base AS b USING (game_id)
ORDER BY game_id, step_order;
