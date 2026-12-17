-- 게임 C에만 있는 단계. 튜토리얼을 시작하고 얼마나 끝내나
SELECT
    i.os AS "OS",
    {{reached_installs}} AS "튜토리얼 시작",
    ROUND(100 * {{next_step_rate}}, 1) AS "끝까지 한 비율(%)",
    ROUND({{seconds_to_next_median}}, 0) AS "끝내는 데 걸린 시간(초)"
FROM step_reach
JOIN install AS i USING (install_id)
WHERE i.game_id = 'C' AND line = 'tutorial' AND step_order = 1
  AND i.install_date BETWEEN '2025-03-03' AND '2025-05-10'
GROUP BY i.os
ORDER BY i.os;
