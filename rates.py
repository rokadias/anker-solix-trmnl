"""Seattle City Light residential rates (City of Seattle customers).

Rates are kept as dated schedules so each day's energy is priced with the rates
that were in effect on that day.

Source: https://www.seattle.gov/city-light/residential-services/billing-information/rates
"""

from dataclasses import dataclass
from datetime import date
from enum import Enum


class TouRate(Enum):
    SUPER_OFF_PEAK = "super_off_peak"
    MID_OFF_PEAK = "mid_off_peak"
    PEAK = "peak"


@dataclass(frozen=True)
class RateSchedule:
    effective_date: date
    flat_price_per_kwh: float
    tou_price_per_kwh: dict[TouRate, float]
    base_service_charge_per_day: float


RATE_SCHEDULES: list[RateSchedule] = [
    # 2026 rates, as published on the City Light residential rates page.
    RateSchedule(
        effective_date=date(2026, 1, 1),
        flat_price_per_kwh=0.1338,
        tou_price_per_kwh={
            TouRate.SUPER_OFF_PEAK: 0.0805,
            TouRate.MID_OFF_PEAK: 0.1409,
            TouRate.PEAK: 0.1610,
        },
        base_service_charge_per_day=0.3945,
    ),
    # 2027 rates: the 2027-2028 rate ordinance (adopted July 2026) raises rates
    # 9.5% on 2027-01-01. City Light had not published the itemized 2027 tariff
    # when this was written, so these are the 2026 rates * 1.095 rounded to
    # 4 places. TODO: replace with the published 2027 values.
    RateSchedule(
        effective_date=date(2027, 1, 1),
        flat_price_per_kwh=0.1465,
        tou_price_per_kwh={
            TouRate.SUPER_OFF_PEAK: 0.0881,
            TouRate.MID_OFF_PEAK: 0.1543,
            TouRate.PEAK: 0.1763,
        },
        base_service_charge_per_day=0.4320,
    ),
]


def get_rate_schedule(energy_date: date) -> RateSchedule:
    """Returns the schedule in effect on energy_date.

    Dates before the earliest schedule use the earliest schedule.
    """
    schedule = RATE_SCHEDULES[0]
    for candidate in sorted(RATE_SCHEDULES, key=lambda s: s.effective_date):
        if candidate.effective_date <= energy_date:
            schedule = candidate
    return schedule


# Inclusive hour ranges, Monday through Saturday.
SUPER_OFF_PEAK_HOURS = [[0, 5]]
MID_OFF_PEAK_HOURS = [[6, 16], [21, 23]]
PEAK_HOURS = [[17, 20]]

RATE_BY_HOUR_LOOKUP = (
    {
        i: TouRate.SUPER_OFF_PEAK
        for rate_arr in SUPER_OFF_PEAK_HOURS
        for i in range(rate_arr[0], rate_arr[1] + 1)
    }
    | {
        i: TouRate.MID_OFF_PEAK
        for rate_arr in MID_OFF_PEAK_HOURS
        for i in range(rate_arr[0], rate_arr[1] + 1)
    }
    | {
        i: TouRate.PEAK
        for rate_arr in PEAK_HOURS
        for i in range(rate_arr[0], rate_arr[1] + 1)
    }
)

SUNDAY = 6


def get_tou_rate(energy_date: date, hour: int) -> TouRate:
    """Returns the TOU period for an hour of the day.

    Sundays have no peak period: 6 a.m. to midnight is mid-peak. Observed
    holidays are treated the same way by City Light but are not modeled here.
    """
    rate = RATE_BY_HOUR_LOOKUP[hour]
    if rate == TouRate.PEAK and energy_date.weekday() == SUNDAY:
        return TouRate.MID_OFF_PEAK
    return rate
