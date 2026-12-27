"""Seattle City Light residential rates (City of Seattle customers).

Rates are kept as dated schedules so each day's energy is priced with the rates
that were in effect on that day.

Flat rate is Schedule RSC (Residential: City Default); TOU rates are Schedule
RTC (Residential: City Time-of-Use).

Source: Ordinance 127473 (SCL 2027-2028 Retail Rates), SMC 21.49.030
https://clerk.seattle.gov/~archives/Ordinances/Ord_127473.pdf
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
    RateSchedule(
        effective_date=date(2027, 1, 1),
        flat_price_per_kwh=0.1417,
        tou_price_per_kwh={
            TouRate.SUPER_OFF_PEAK: 0.0845,
            TouRate.MID_OFF_PEAK: 0.1479,
            TouRate.PEAK: 0.1690,
        },
        base_service_charge_per_day=0.5518,
    ),
    # The ordinance lists the 2028 RSC base charge as 72.22 cents but RTC, RSS
    # and RTS as 77.22 cents; 77.22 is used here. It does not affect the
    # energy cost calculations.
    RateSchedule(
        effective_date=date(2028, 1, 1),
        flat_price_per_kwh=0.1457,
        tou_price_per_kwh={
            TouRate.SUPER_OFF_PEAK: 0.0869,
            TouRate.MID_OFF_PEAK: 0.1521,
            TouRate.PEAK: 0.1738,
        },
        base_service_charge_per_day=0.7722,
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

    Sundays have no peak period: 6 a.m. to midnight is mid-peak. Holidays are
    treated the same way by the rate schedule but are not modeled here.
    """
    rate = RATE_BY_HOUR_LOOKUP[hour]
    if rate == TouRate.PEAK and energy_date.weekday() == SUNDAY:
        return TouRate.MID_OFF_PEAK
    return rate
