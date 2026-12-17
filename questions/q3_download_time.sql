-- 주마다 다운로드가 느려졌는지, 끝까지 받았는지를 OS로 나눠 본다
SELECT
    i.os AS "OS",
    CAST(DATE_TRUNC('week', i.install_date) AS DATE) AS "설치한 주(월요일)",
    ROUND({{seconds_to_next_median}}, 0) AS "다운로드에 걸린 시간(초)",
    ROUND(100 * {{next_step_rate}}, 1) AS "끝까지 받은 비율(%)"
FROM step_reach
JOIN install AS i USING (install_id)
WHERE i.game_id = 'A' AND step_name = '다운로드 시작'
  AND i.install_date BETWEEN '2025-03-31' AND '2025-04-27'
GROUP BY 1, 2
ORDER BY 1, 2;
