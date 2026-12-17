-- 설치 한 건에서 계정을 여러 개 만든 경우
SELECT
    game_name AS "게임",
    genre AS "장르",
    {{install_count}} AS "설치 수",
    {{multi_account_installs}} AS "계정 2개 이상 설치 수",
    ROUND(100 * {{multi_account_share}}, 1) AS "가입한 설치 중 비율(%)"
FROM install
WHERE install_date BETWEEN '2025-03-03' AND '2025-05-04'
GROUP BY game_name, genre
ORDER BY game_name;
