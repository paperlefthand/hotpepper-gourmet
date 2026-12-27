import sys

import pytest

from pygourmet import Shop


@pytest.mark.parametrize(
    ("lat", "lng"),
    [
        (35.681236, 139.767125),
        # 丸め誤差で acos の定義域を超え, ValueError になっていた座標
        (35.54, 135.0),
        (35.81, 135.0),
    ],
)
def test_meters_to_point_同じ地点は0(lat, lng):
    assert Shop(lat=lat, lng=lng).meters_to_point(lat=lat, lng=lng) == 0


def test_meters_to_point_2地点間の距離():
    # 東京駅から新大阪駅まで約402km
    tokyo = Shop(lat=35.681236, lng=139.767125)

    distance = tokyo.meters_to_point(lat=34.733480, lng=135.500109)

    assert distance == pytest.approx(402_000, rel=0.01)


@pytest.mark.parametrize("shop", [Shop(), Shop(lat=35.0), Shop(lng=135.0)])
def test_meters_to_point_お店の座標が不明(shop):
    assert shop.meters_to_point(lat=35.0, lng=135.0) == sys.maxsize
