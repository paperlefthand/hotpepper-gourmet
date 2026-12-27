"""検索結果のモデル。

`Shop` と、その項目に含まれるモデル（`Genre` や `Budget` など）を定義します。
"""

import math
import sys

from pydantic import BaseModel, Field, HttpUrl, model_validator


class LargeServiceArea(BaseModel, frozen=True):
    """大サービスエリア情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """大サービスエリアコード。"""

    name: str | None = Field(default=None)
    """大サービスエリア名。"""


class ServiceArea(BaseModel, frozen=True):
    """サービスエリア情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """サービスエリアコード。"""

    name: str | None = Field(default=None)
    """サービスエリア名。"""


class LargeArea(BaseModel, frozen=True):
    """大エリア情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """大エリアコード。"""

    name: str | None = Field(default=None)
    """大エリア名。"""


class MiddleArea(BaseModel, frozen=True):
    """中エリア情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """中エリアコード。"""

    name: str | None = Field(default=None)
    """中エリア名。"""


class SmallArea(BaseModel, frozen=True):
    """小エリア情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """小エリアコード。"""

    name: str | None = Field(default=None)
    """小エリア名。"""


class Genre(BaseModel, frozen=True):
    """ジャンル情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """お店ジャンルコード。"""

    name: str | None = Field(default=None)
    """お店ジャンル名。"""

    catch: str | None = Field(default=None)
    """お店ジャンルキャッチ。"""


class SubGenre(BaseModel, frozen=True):
    """サブジャンル情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """お店サブジャンルコード。"""

    name: str | None = Field(default=None)
    """お店サブジャンル名。"""

    catch: str | None = Field(default=None)
    """サブジャンルキャッチ（API リファレンスには記載なし）。"""


class Budget(BaseModel, frozen=True):
    """ディナー予算情報を保持するクラス。"""

    average: str | None = Field(default=None)
    """平均ディナー予算（例: 「900円」「フリー2500円 宴会3500円」）。"""

    code: str | None = Field(default=None)
    """検索用ディナー予算コード。"""

    name: str | None = Field(default=None)
    """検索用ディナー予算。"""


class Urls(BaseModel, frozen=True):
    """お店URL情報を保持するクラス。"""

    pc: HttpUrl | None = Field(default=None)
    """PC向けURL。"""

    qr: HttpUrl | None = Field(default=None)
    """QRコードURL（API リファレンスには記載なし）。"""

    mobile: HttpUrl | None = Field(default=None)
    """携帯向けURL（API リファレンスには記載なし）。"""


class PhotoPc(BaseModel, frozen=True):
    """PC向け写真URL情報を保持するクラス。"""

    l: HttpUrl | None = Field(default=None)
    """店舗トップ写真（大）の画像URL。"""

    m: HttpUrl | None = Field(default=None)
    """店舗トップ写真（中）の画像URL。"""

    s: HttpUrl | None = Field(default=None)
    """店舗トップ写真（小）の画像URL。"""


class PhotoMobile(BaseModel, frozen=True):
    """携帯向け写真URL情報を保持するクラス。"""

    l: HttpUrl | None = Field(default=None)
    """店舗トップ写真（大）の画像URL。"""

    s: HttpUrl | None = Field(default=None)
    """店舗トップ写真（小）の画像URL。"""


class Photo(BaseModel, frozen=True):
    """写真URL情報を保持するクラス。"""

    pc: PhotoPc | None = Field(default=None)
    """PC向け写真URL。"""

    mobile: PhotoMobile | None = Field(default=None)
    """携帯向け写真URL。"""


class CouponUrls(BaseModel, frozen=True):
    """クーポンURL情報を保持するクラス。"""

    pc: HttpUrl | None = Field(default=None)
    """PC向けクーポンURL。"""

    sp: HttpUrl | None = Field(default=None)
    """スマートフォン向けクーポンURL。"""


class SpecialCategory(BaseModel, frozen=True):
    """特集カテゴリ情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """特集カテゴリコード。"""

    name: str | None = Field(default=None)
    """特集カテゴリ名。"""


class Special(BaseModel, frozen=True):
    """特集情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """特集コード。"""

    name: str | None = Field(default=None)
    """特集名。"""

    special_category: SpecialCategory | None = Field(default=None)
    """特集カテゴリ。"""

    title: str | None = Field(default=None)
    """お店ごとの特集に関連したキャッチコピー。"""


class CreditCard(BaseModel, frozen=True):
    """クレジットカード情報を保持するクラス。"""

    code: str | None = Field(default=None)
    """クレジットカードコード。"""

    name: str | None = Field(default=None)
    """クレジットカード名。"""


class Shop(BaseModel, frozen=True):
    """お店の情報。`Api.search` / `Api.search_async` の戻り値に含まれます。

    APIのレスポンスに項目がない場合や、値が空文字列の場合は `None` になります。
    `Option.type` に `lite` を指定すると、主要項目以外は `None` になります。

    設備やサービスの項目（`course` や `parking` など）は、APIが返す文字列のままです。
    「あり」「なし」のあとに補足が続くこともあります（例: 「あり ：60台程度」）。
    """

    id: str | None = Field(default=None)
    """お店ID。"""

    name: str | None = Field(default=None)
    """掲載店名。"""

    logo_image: HttpUrl | None = Field(default=None)
    """ロゴ画像URL。"""

    name_kana: str | None = Field(default=None)
    """掲載店名かな。"""

    address: str | None = Field(default=None)
    """住所。"""

    station_name: str | None = Field(default=None)
    """最寄駅名。"""

    ktai_coupon: int | None = Field(default=None)
    """携帯用クーポンの掲載。0が「あり」、1が「なし」。"""

    large_service_area: LargeServiceArea | None = Field(default=None)
    """大サービスエリア。"""

    service_area: ServiceArea | None = Field(default=None)
    """サービスエリア。"""

    large_area: LargeArea | None = Field(default=None)
    """大エリア。"""

    middle_area: MiddleArea | None = Field(default=None)
    """中エリア。"""

    small_area: SmallArea | None = Field(default=None)
    """小エリア。"""

    lat: float | None = Field(default=None)
    """緯度。測地系は検索時に `Option.datum` で指定したもの。"""

    lng: float | None = Field(default=None)
    """経度。測地系は検索時に `Option.datum` で指定したもの。"""

    genre: Genre | None = Field(default=None)
    """お店ジャンル。"""

    sub_genre: SubGenre | None = Field(default=None)
    """お店サブジャンル。"""

    budget: Budget | None = Field(default=None)
    """ディナー予算。"""

    budget_memo: str | None = Field(default=None)
    """料金備考。"""

    catch: str | None = Field(default=None)
    """お店キャッチ。"""

    capacity: int | None = Field(default=None)
    """総席数。"""

    access: str | None = Field(default=None)
    """交通アクセス。"""

    mobile_access: str | None = Field(default=None)
    """携帯用交通アクセス。"""

    urls: Urls | None = Field(default=None)
    """店舗URL。"""

    photo: Photo | None = Field(default=None)
    """写真URL。"""

    open: str | None = Field(default=None)
    """営業時間。"""

    close: str | None = Field(default=None)
    """定休日。"""

    party_capacity: int | None = Field(default=None)
    """最大宴会収容人数。"""

    wifi: str | None = Field(default=None)
    """WiFiの有無。「あり」「なし」「未確認」のいずれか。"""

    wedding: str | None = Field(default=None)
    """ウェディング・二次会。"""

    course: str | None = Field(default=None)
    """コース。"""

    free_drink: str | None = Field(default=None)
    """飲み放題。"""

    free_food: str | None = Field(default=None)
    """食べ放題。"""

    private_room: str | None = Field(default=None)
    """個室。"""

    horigotatsu: str | None = Field(default=None)
    """掘りごたつ。"""

    tatami: str | None = Field(default=None)
    """座敷。"""

    card: str | None = Field(default=None)
    """カードの利用可否（例: 「利用可」）。"""

    non_smoking: str | None = Field(default=None)
    """禁煙席（例: 「全面禁煙」「一部禁煙」「禁煙席なし」）。"""

    charter: str | None = Field(default=None)
    """貸切の可否（例: 「貸切不可」）。"""

    ktai: str | None = Field(default=None)
    """携帯電話のつながりやすさ（例: 「つながりにくい」）。"""

    parking: str | None = Field(default=None)
    """駐車場。"""

    barrier_free: str | None = Field(default=None)
    """バリアフリー。"""

    other_memo: str | None = Field(default=None)
    """その他設備。"""

    sommelier: str | None = Field(default=None)
    """ソムリエの有無（例: 「いる」）。"""

    open_air: str | None = Field(default=None)
    """オープンエア。"""

    show: str | None = Field(default=None)
    """ライブ・ショー。"""

    equipment: str | None = Field(default=None)
    """エンタメ設備。"""

    karaoke: str | None = Field(default=None)
    """カラオケ。"""

    band: str | None = Field(default=None)
    """バンド演奏の可否（例: 「可」「不可」）。"""

    tv: str | None = Field(default=None)
    """TV・プロジェクター。"""

    english: str | None = Field(default=None)
    """英語メニュー。"""

    pet: str | None = Field(default=None)
    """ペットの可否（例: 「可」「不可」）。"""

    child: int | str | None = Field(default=None)
    """お子様連れの可否（例: 「お子様連れ歓迎」「お子様連れ不可」）。"""

    lunch: str | None = Field(default=None)
    """ランチ。"""

    midnight: str | None = Field(default=None)
    """23時以降の営業（例: 「営業している」）。"""

    midnight_meal: str | None = Field(default=None)
    """23時以降の食事（API リファレンスのレスポンスには記載なし）。"""

    shop_detail_memo: str | None = Field(default=None)
    """備考。"""

    coupon_urls: CouponUrls | None = Field(default=None)
    """クーポンURL。"""

    special: list[Special] | None = Field(default=None)
    """特集。検索時の `Option.type` に `special` を含めた場合のみ返る。"""

    credit_card: list[CreditCard] | None = Field(default=None)
    """利用できるクレジットカード。検索時の `Option.type` に `credit_card` を含めた場合のみ返る。"""

    @model_validator(mode="before")
    @classmethod
    def check_empty_values(cls, data: object) -> object:
        """空文字列をNoneに変換します。

        @private

        Args:
            data (object): 変換前のデータ。

        Returns:
            object: 変換後のデータ。空文字列のみNoneに変換し、0などのゼロ値は保持します。
        """
        if not isinstance(data, dict):
            return data
        return {key: (None if value == "" else value) for key, value in data.items()}

    def meters_to_point(self, lat: float, lng: float) -> int:
        """指定した地点からお店までの直線距離（メートル）を計算します。

        お店の `lat` / `lng` と同じ測地系の座標を渡してください。

        Args:
            lat (float): 基準地点の緯度。
            lng (float): 基準地点の経度。

        Returns:
            int: 基準地点からお店までの距離（メートル、小数点以下切り捨て）。お店の緯度または経度が不明な場合は `sys.maxsize`。
        """
        if (self.lat is None) or (self.lng is None):
            return sys.maxsize
        else:
            lat1, lng1 = math.radians(lat), math.radians(lng)
            lat2, lng2 = math.radians(self.lat), math.radians(self.lng)
            cos_angle = math.sin(lat1) * math.sin(lat2) + (
                math.cos(lat1) * math.cos(lat2) * math.cos(lng1 - lng2)
            )
            # NOTE 同じ地点などでは, 丸め誤差で値が [-1, 1] をわずかに超え, acos が ValueError になる
            km = 6371 * math.acos(max(-1.0, min(1.0, cos_angle)))
            return int(1000 * km)
