__author__      = "Joel Dubowy"

#import copy
import datetime

from numpy.testing import assert_approx_equal
from pytest import raises

from timeprofile.static import (
    StaticTimeProfiler,
    WrapTimeProfiler,
    CustomTimeProfiler,
    InvalidHourlyFractionsError
)

def assert_approximately_equal(expected, actual):
    if isinstance(expected, dict) and isinstance(actual, dict):
        assert set(expected.keys()) == set(actual.keys())
        for k in expected:
            assert_approximately_equal(expected[k], actual[k])
    elif isinstance(expected, list) and isinstance(actual, list):
        assert len(expected) == len(actual)
        for i in range(len(expected)):
            assert_approximately_equal(expected[i], actual[i])
    elif isinstance(expected, float) and isinstance(actual, float):
        assert_approx_equal(actual, expected, significant=8)  # arbitrarily chose 8
    else:
        assert expected == actual


# TODO: add tests for StaticTimeProfiler._validate_hourly_fractions


class TestStaticTimeProfiler_DefaultHourlyFractions(object):

    def test_one_day(self):
        st = datetime.datetime(2015, 1, 1, 0)
        et = datetime.datetime(2015, 1, 2, 0)
        stp = StaticTimeProfiler(st, et)
        #assert set(stp.FIELDS) == set(stp.hourly_fractions.keys())
        expected_hourly_fractions = {
            p: stp.DEFAULT_DAILY_HOURLY_FRACTIONS[p] for p in stp.FIELDS
        }
        assert_approximately_equal(expected_hourly_fractions, stp.hourly_fractions)
        assert stp.start_hour == st
        assert stp.end_hour == datetime.datetime(2015, 1, 1, 23)

    def test_two_days(self):
        st = datetime.datetime(2015, 1, 1, 0)
        et = datetime.datetime(2015, 1, 3, 0)
        stp = StaticTimeProfiler(st, et)
        #assert set(stp.FIELDS) == set(stp.hourly_fractions.keys())
        expected_hourly_fractions = {
            p: 2 * [e / 2.0 for e in stp.DEFAULT_DAILY_HOURLY_FRACTIONS[p]]
                for p in stp.FIELDS
        }
        assert_approximately_equal(expected_hourly_fractions, stp.hourly_fractions)
        assert stp.start_hour == st
        assert stp.end_hour == datetime.datetime(2015, 1, 2, 23)

    def test_partial_days(self):
        s = datetime.datetime(2015, 1, 1, 12, 20)
        e = datetime.datetime(2015, 1, 2, 16, 40)
        stp = StaticTimeProfiler(s, e)
        # TDOD: add assert to check hourly fractions
        assert stp.start_hour == datetime.datetime(2015, 1, 1, 12)
        assert stp.end_hour == datetime.datetime(2015, 1, 2, 16)


class TestStaticTimeProfiler_CustomDailyHourlyFractions(object):

    DAILY_HOURLY_FRACTIONS = {
        'area_fraction': [
            0.004, 0.006, 0.01, 0.01, 0.01, 0.01,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
            0.10, 0.10, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.05, 0.05, 0.05, 0.03, 0.02,
        ],
        'flaming': [
            0.005, 0.005, 0.01, 0.01, 0.01, 0.01,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
            0.10, 0.10, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.05, 0.05, 0.05, 0.03, 0.02,
        ],
        'residual': [  # shifted 6 hrs
            0.05, 0.05, 0.05, 0.05, 0.03, 0.02,
            0.005, 0.005, 0.01, 0.01, 0.01, 0.01,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
            0.10, 0.10, 0.05, 0.05, 0.05, 0.05,
        ],
        'smoldering': [  # shifted another 6 hrss
            0.10, 0.10, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.05, 0.05, 0.05, 0.03, 0.02,
            0.005, 0.005, 0.01, 0.01, 0.01, 0.01,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
        ]
    }

    def test_one_day(self):
        st = datetime.datetime(2015, 1, 1, 0)
        et = datetime.datetime(2015, 1, 2, 0)
        stp = StaticTimeProfiler(st, et, hourly_fractions=self.DAILY_HOURLY_FRACTIONS)
        #assert set(stp.FIELDS) == set(stp.hourly_fractions.keys())
        expected_hourly_fractions = {
            p: self.DAILY_HOURLY_FRACTIONS[p] for p in stp.FIELDS
        }
        assert_approximately_equal(expected_hourly_fractions, stp.hourly_fractions)
        assert stp.start_hour == st
        assert stp.end_hour == datetime.datetime(2015, 1, 1, 23)

    def test_two_days(self):
        st = datetime.datetime(2015, 1, 1, 0)
        et = datetime.datetime(2015, 1, 3, 0)
        stp = StaticTimeProfiler(st, et, hourly_fractions=self.DAILY_HOURLY_FRACTIONS)

        # expected = 2* map(lambda x: x / 2,
        #     StaticTimeProfiler.DEFAULT_DAILY_HOURLY_FRACTIONS)
        # assert_approximately_equal(r, expected)
        assert stp.start_hour == st
        assert stp.end_hour == datetime.datetime(2015, 1, 2, 23)

        # stp = StaticTimeProfiler(self.DAILY_HOURLY_FRACTIONS)
        # r = stp._compute_hourly_fractions(s, e)
        # expected = 2* map(lambda x: x / 2, self.DAILY_HOURLY_FRACTIONS)
        # assert_approximately_equal(r, expected)
        # assert stp.start_hour == st
        # assert stp.end_hour == datetime.datetime(2015, 1, 2, 23)

        pass

    def test_partial_days(self):
        s = datetime.datetime(2015, 1, 1, 12, 20)
        e = datetime.datetime(2015, 1, 2, 16, 40)
        stp = StaticTimeProfiler(s, e,
            hourly_fractions=self.DAILY_HOURLY_FRACTIONS)
        # r = stp._compute_hourly_fractions(s, e)
        # print r
        # TODO: This is what is returned; verify manually that it is correct,
        # and if so, use it in an assert
        # [
        #     0.0,
        #     0.06411078343377354,
        #     0.08334401846390559,
        #     0.10257725349403765,
        #     0.108988331837415,
        #     0.07693294012052823,
        #     0.04487754840364148,
        #     0.025644313373509413,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.0036543146557250915,
        #     0.012822156686754706,
        #     0.025644313373509413,
        #     0.04487754840364148,
        #     0.06411078343377354,
        #     0.08334401846390559,
        #     0.10257725349403765,
        #     0.108988331837415
        # ]
        # TODO: add assert to check hourly fractions
        assert stp.start_hour == datetime.datetime(2015, 1, 1, 12)
        assert stp.end_hour == datetime.datetime(2015, 1, 2, 16)

class TestStaticTimeProfiler_CustomHourlyFractions(object):

    # 48 hours worth of hourly fractions
    HOURLY_FRACTIONS = {
        'area_fraction': [
            0.004, 0.006, 0.01, 0.01, 0.01, 0.01,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.10, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.05, 0.05, 0.05, 0.03, 0.02,
            0.02, 0.02, 0.01, 0.00, 0.00, 0.00,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ],
        'flaming': [
            0.005, 0.005, 0.01, 0.01, 0.01, 0.01,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.10, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.05, 0.05, 0.05, 0.03, 0.02,
            0.02, 0.02, 0.01, 0.00, 0.00, 0.00,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ],
        'residual': [  # shifted 6 hrs
            0.05, 0.05, 0.05, 0.05, 0.03, 0.02,
            0.005, 0.005, 0.01, 0.01, 0.01, 0.01,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.05, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ],
        'smoldering': [  # shifted another 6 hrss
            0.10, 0.10, 0.05, 0.05, 0.05, 0.05,
            0.05, 0.05, 0.05, 0.05, 0.03, 0.02,
            0.005, 0.005, 0.01, 0.01, 0.01, 0.01,
            0.05, 0.05, 0.05, 0.05, 0.05, 0.05,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ]
    }

    def test_one_day(self):
        st = datetime.datetime(2015, 1, 1, 0)
        et = datetime.datetime(2015, 1, 2, 0)
        with raises(InvalidHourlyFractionsError) as e:
            stp = StaticTimeProfiler(st, et, hourly_fractions=self.HOURLY_FRACTIONS)

    def test_two_days(self):
        st = datetime.datetime(2015, 1, 1, 0)
        et = datetime.datetime(2015, 1, 3, 0)
        stp = StaticTimeProfiler(st, et, hourly_fractions=self.HOURLY_FRACTIONS)
        expected_hourly_fractions = {
            p: self.HOURLY_FRACTIONS[p] for p in stp.FIELDS
        }
        assert_approximately_equal(expected_hourly_fractions, stp.hourly_fractions)
        assert stp.start_hour == st
        assert stp.end_hour == datetime.datetime(2015, 1, 2, 23)

    def test_three_days(self):
        st = datetime.datetime(2015, 1, 1, 0)
        et = datetime.datetime(2015, 1, 4, 0)
        with raises(InvalidHourlyFractionsError) as e:
            stp = StaticTimeProfiler(st, et, hourly_fractions=self.HOURLY_FRACTIONS)


class TestExplicitStaticProfiles:
    start = datetime.datetime(2015, 1, 1, 23, 30)
    end = datetime.datetime(2015, 1, 2, 1, 30)

    def test_wrap_matches_default_across_midnight(self):
        expected = StaticTimeProfiler(self.start, self.end)
        profile = WrapTimeProfiler(self.start, self.end)
        assert profile.hourly_fractions == expected.hourly_fractions
        assert profile.start_hour == expected.start_hour
        assert profile.end_hour == expected.end_hour

    def test_custom_daily_profile_uses_local_hour(self):
        fractions = {k: [0.5, 0.25] + [0.0] * 21 + [0.25]
                     for k in StaticTimeProfiler.FIELDS}
        profile = CustomTimeProfiler(self.start, self.end, fractions)
        for field in profile.FIELDS:
            assert_approximately_equal([1/6, 2/3, 1/6], profile.hourly_fractions[field])

    def test_custom_duration_profile_starts_at_first_fraction(self):
        fractions = {k: [0.25, 0.25, 0.5] for k in StaticTimeProfiler.FIELDS}
        profile = CustomTimeProfiler(self.start, self.end, fractions)
        for field in profile.FIELDS:
            assert_approximately_equal([0.2, 0.4, 0.4], profile.hourly_fractions[field])

    def test_custom_does_not_fall_back_to_wrap(self):
        for missing in (None, {}):
            with raises(InvalidHourlyFractionsError):
                CustomTimeProfiler(self.start, self.end, missing)
