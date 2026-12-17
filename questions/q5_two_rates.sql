-- 같은 날의 전환율인데 왜 숫자가 다른가. 광고로 설치가 몰린 4/14 앞뒤를 본다
WITH installs AS (
    SELECT
        install_date AS day,
        {{install_count}} AS install_count,
        {{signup_rate_24h}} AS rate_24h,
        {{same_day_signup_rate}} AS same_day
    FROM install
    WHERE game_id = 'C' AND install_date BETWEEN '2025-04-12' AND '2025-04-18'
    GROUP BY install_date
),

signups AS (
    SELECT
        signup_date AS day,
        {{signup_accounts}} AS signup_accounts,
        {{late_signup_share}} AS late_share
    FROM signup
    WHERE game_id = 'C' AND signup_date BETWEEN '2025-04-12' AND '2025-04-18'
    GROUP BY signup_date
)

SELECT
    day AS "날짜",
    install_count AS "설치 수",
    signup_accounts AS "가입 계정 수",
    ROUND(100 * {{signup_per_install_by_date}}, 1) AS "날짜끼리 나눈 전환율(%)",
    ROUND(100 * rate_24h, 1) AS "24시간 안 가입률(%)",
    ROUND(100 * same_day, 1) AS "당일 가입률(%)",
    ROUND(100 * late_share, 1) AS "설치한 날이 아닌 가입(%)"
FROM installs
JOIN signups USING (day)
ORDER BY day;
