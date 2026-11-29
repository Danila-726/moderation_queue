# Учебные исходные данные для веб-портала.
DAILY_ACTIVE_USERS = 300_000
REQUESTS_PER_USER = 60
PEAK_HOUR_SHARE = 0.10
BURST_FACTOR = 1.5
CAPACITY_RESERVE = 0.30
SECONDS_PER_HOUR = 3_600


def main() -> None:
    daily_requests = DAILY_ACTIVE_USERS * REQUESTS_PER_USER
    peak_hour_requests = daily_requests * PEAK_HOUR_SHARE
    peak_hour_rps = peak_hour_requests / SECONDS_PER_HOUR
    peak_rps = peak_hour_rps * BURST_FACTOR
    target_rps = peak_rps * (1 + CAPACITY_RESERVE)

    print(f"Запросов в сутки: {daily_requests:,}")
    print(f"Запросов за пиковый час: {peak_hour_requests:,.0f}")
    print(f"Средняя нагрузка за пиковый час: {peak_hour_rps:.2f} запросов/с")
    print(f"Оценка кратковременного пика: {peak_rps:.2f} запросов/с")
    print(f"Расчётная нагрузка с запасом: {target_rps:.2f} запросов/с")


if __name__ == "__main__":
    main()