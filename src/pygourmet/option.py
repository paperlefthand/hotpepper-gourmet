"""リクエストパラメータ定義モジュール。

このモジュールは、ホットペッパーグルメ検索APIに送信するリクエストパラメータを定義します。
詳細な仕様については、[ホットペッパーWebサービス APIリファレンス](https://webservice.recruit.co.jp/doc/hotpepper/reference.html)を参照してください。
"""

from typing import Annotated

from annotated_types import MaxLen
from pydantic import BaseModel, Field, field_serializer

# NOTE 複数指定できるパラメータ. API は上限を超えた分を黙って無視するため, list で渡されたときは
# 上限を検証して早めにエラーにする. カンマ区切りの文字列はそのまま送り, 検証しない.
# Field(max_length=...) だと pdoc で FieldInfo(...) と長く表示されるため, MaxLen を使う.
_Codes = str | list[str] | None
_Codes2 = str | Annotated[list[str], MaxLen(2)] | None
_Codes3 = str | Annotated[list[str], MaxLen(3)] | None
_Codes5 = str | Annotated[list[str], MaxLen(5)] | None
_Codes20 = str | Annotated[list[str], MaxLen(20)] | None


class Option(BaseModel, frozen=True, use_attribute_docstrings=True):
    """検索条件。`Api.search` / `Api.search_async` に渡します。

    次のうち、少なくとも1つの指定が必要です。どれも指定しないと、検索時に `SearchError` になります。

    - お店: `id`, `name`, `name_kana`, `name_any`, `tel`
    - 特集: `special`, `special_or`
    - エリア: `large_service_area`, `service_area`, `large_area`, `middle_area`, `small_area`
    - キーワード: `keyword`
    - 位置: `lat` と `lng`

    **複数指定できるパラメータ**には、リストかカンマ区切りの文字列を渡せます。個数に上限がある場合、
    リストで上限を超えると pydantic の `ValidationError` になります。文字列は検証されず、超えた分はAPIが無視します。

    **`bool` 型のパラメータ**は、`True` で絞り込み、`False` または `None` で絞り込みません。
    `False` は「条件に当てはまらないお店」を探す指定ではありません。

    エリアやジャンルなどのコードは、[APIリファレンス](https://webservice.recruit.co.jp/doc/hotpepper/reference.html)の各マスタAPIで確認できます。
    マスタAPIの呼び出しには、このライブラリは対応していません。

    Examples:
        ```python
        from pygourmet import Option

        # 名古屋駅から1000m以内で、個室のある居酒屋
        Option(lat=35.170915, lng=136.8793482, range=3, genre="G001", private_room=True)

        # 東京のお店を、21件目から20件取得する
        Option(large_area="Z011", start=21, count=20)
        ```
    """

    id: _Codes20 = Field(default=None)
    """お店ID。20個まで指定可能。"""

    name: str | None = Field(default=None)
    """掲載店名（部分一致）。"""

    name_kana: str | None = Field(default=None)
    """掲載店名かな（部分一致）。"""

    name_any: str | None = Field(default=None)
    """掲載店名または掲載店名かなのOR検索（部分一致）。"""

    tel: str | None = Field(default=None)
    """電話番号。ハイフンなしの半角数字で指定する（例: `035550000`）。"""

    address: str | None = Field(default=None)
    """住所（部分一致）。"""

    special: _Codes = Field(default=None)
    """特集コード（AND検索）。複数指定可能。"""

    special_or: _Codes = Field(default=None)
    """特集コード（OR検索）。複数指定可能。"""

    special_category: _Codes = Field(default=None)
    """特集カテゴリコード（AND検索）。複数指定可能。"""

    special_category_or: _Codes = Field(default=None)
    """特集カテゴリコード（OR検索）。複数指定可能。"""

    large_service_area: str | None = Field(default=None)
    """大サービスエリアコード。"""

    service_area: _Codes3 = Field(default=None)
    """サービスエリアコード。3個まで指定可能。"""

    large_area: _Codes3 = Field(default=None)
    """大エリアコード。3個まで指定可能。"""

    middle_area: _Codes5 = Field(default=None)
    """中エリアコード。5個まで指定可能。"""

    small_area: _Codes5 = Field(default=None)
    """小エリアコード。5個まで指定可能。"""

    keyword: str | None = Field(default=None)
    """キーワード（部分一致）。店名かな、店名、住所、駅名、お店ジャンルキャッチ、キャッチを対象に検索する。
    半角スペースで区切るとAND検索になる。"""

    lat: float | None = Field(default=None)
    """検索の中心地点の緯度。`lng` と一緒に指定する。測地系は `datum` に従う。"""

    lng: float | None = Field(default=None)
    """検索の中心地点の経度。`lat` と一緒に指定する。測地系は `datum` に従う。"""

    range: int = Field(default=3, ge=1, le=5)
    """`lat` / `lng` からの検索範囲。

    - 1: 300m
    - 2: 500m
    - 3: 1000m（デフォルト）
    - 4: 2000m
    - 5: 3000m
    """

    datum: str | None = Field(default=None)
    """緯度・経度の測地系。`world`（世界測地系）または `tokyo`（旧日本測地系）。未指定時は `world`。"""

    ktai_coupon: int | None = Field(default=None)
    """携帯クーポンの有無。0が「あり」、1が「なし」。未指定時は絞り込まない。"""

    genre: _Codes = Field(default=None)
    """お店ジャンルコード（サブジャンルを含む）。複数指定可能。"""

    budget: _Codes2 = Field(default=None)
    """検索用ディナー予算コード。2個まで指定可能。"""

    party_capacity: int | None = Field(default=None)
    """宴会収容人数。指定した数より大きな収容人数のお店を検索する。"""

    wifi: bool | None = Field(default=None)
    """「WiFiあり」で絞り込む。"""

    wedding: bool | None = Field(default=None)
    """「ウェディング・二次会等の問い合わせ可」で絞り込む。"""

    course: bool | None = Field(default=None)
    """「コースあり」で絞り込む。"""

    free_drink: bool | None = Field(default=None)
    """「飲み放題」で絞り込む。"""

    free_food: bool | None = Field(default=None)
    """「食べ放題」で絞り込む。"""

    private_room: bool | None = Field(default=None)
    """「個室あり」で絞り込む。"""

    horigotatsu: bool | None = Field(default=None)
    """「掘りごたつあり」で絞り込む。"""

    tatami: bool | None = Field(default=None)
    """「座敷あり」で絞り込む。"""

    cocktail: bool | None = Field(default=None)
    """「カクテル充実」で絞り込む。"""

    shochu: bool | None = Field(default=None)
    """「焼酎充実」で絞り込む。"""

    sake: bool | None = Field(default=None)
    """「日本酒充実」で絞り込む。"""

    wine: bool | None = Field(default=None)
    """「ワイン充実」で絞り込む。"""

    card: bool | None = Field(default=None)
    """「カード可」で絞り込む。"""

    non_smoking: bool | None = Field(default=None)
    """「禁煙席」で絞り込む。"""

    charter: bool | None = Field(default=None)
    """「貸切可」で絞り込む。"""

    ktai: bool | None = Field(default=None)
    """「携帯電話OK」で絞り込む。"""

    parking: bool | None = Field(default=None)
    """「駐車場あり」で絞り込む。"""

    barrier_free: bool | None = Field(default=None)
    """「バリアフリー」で絞り込む。"""

    sommelier: bool | None = Field(default=None)
    """「ソムリエがいる」で絞り込む。"""

    night_view: bool | None = Field(default=None)
    """「夜景がキレイ」で絞り込む。"""

    open_air: bool | None = Field(default=None)
    """「オープンエア」で絞り込む。"""

    show: bool | None = Field(default=None)
    """「ライブ・ショーあり」で絞り込む。"""

    equipment: bool | None = Field(default=None)
    """「エンタメ設備」で絞り込む。"""

    karaoke: bool | None = Field(default=None)
    """「カラオケあり」で絞り込む。"""

    band: bool | None = Field(default=None)
    """「バンド演奏可」で絞り込む。"""

    tv: bool | None = Field(default=None)
    """「TV・プロジェクター」で絞り込む。"""

    lunch: bool | None = Field(default=None)
    """「ランチあり」で絞り込む。"""

    midnight: bool | None = Field(default=None)
    """「23時以降も営業」で絞り込む。"""

    midnight_meal: bool | None = Field(default=None)
    """「23時以降食事OK」で絞り込む。"""

    english: bool | None = Field(default=None)
    """「英語メニューあり」で絞り込む。"""

    pet: bool | None = Field(default=None)
    """「ペット可」で絞り込む。"""

    child: bool | None = Field(default=None)
    """「お子様連れOK」で絞り込む。"""

    credit_card: _Codes = Field(default=None)
    """クレジットカード種別コード。複数指定可能。"""

    type: str | None = Field(default=None)
    """レスポンスに含める項目。`+` でつなぐと複数指定できる（例: `credit_card+special`）。

    - `lite`: 主要項目のみ
    - `credit_card`: クレジットカード（`Shop.credit_card`）を付加
    - `special`: 特集（`Shop.special`）を付加

    未指定時は、クレジットカードと特集以外をすべて含む。
    """

    order: int | None = Field(default=None, ge=1, le=4)
    """ソート順。

    - 1: 店名かな順
    - 2: ジャンルコード順
    - 3: 小エリアコード順
    - 4: おススメ順

    未指定時はおススメ順、位置検索では距離順。位置検索では4以外を指定しても距離順になる。
    """

    start: int | None = Field(default=None, ge=1)
    """検索結果の何件目から取得するか（1以上）。未指定時は1。"""

    count: int | None = Field(default=None, ge=1, le=100)
    """取得する最大件数（1〜100）。未指定時は10。"""

    @field_serializer(
        "wifi",
        "wedding",
        "course",
        "free_drink",
        "free_food",
        "private_room",
        "horigotatsu",
        "tatami",
        "cocktail",
        "shochu",
        "sake",
        "wine",
        "card",
        "non_smoking",
        "charter",
        "ktai",
        "parking",
        "barrier_free",
        "sommelier",
        "night_view",
        "open_air",
        "show",
        "equipment",
        "karaoke",
        "band",
        "tv",
        "lunch",
        "midnight",
        "midnight_meal",
        "english",
        "pet",
        "child",
    )
    def serialize_bool(self, v: bool | None) -> int | None:
        """真偽値をAPI形式（0または1）に変換します。

        @private

        Args:
            v (bool | None): 変換前の真偽値。

        Returns:
            int | None: 変換後の値。
        """
        if v is None:
            return None
        return 1 if v else 0

    @field_serializer(
        "id",
        "special",
        "special_or",
        "special_category",
        "special_category_or",
        "service_area",
        "large_area",
        "middle_area",
        "small_area",
        "genre",
        "budget",
        "credit_card",
    )
    def serialize_list(self, v: str | list[str] | None) -> str | None:
        """リストをAPI形式（カンマ区切り文字列）に変換します。

        @private

        Args:
            v (str | list[str] | None): 変換前の値。

        Returns:
            str | None: 変換後のカンマ区切り文字列。
        """
        if isinstance(v, list):
            return ",".join(v)
        return v
