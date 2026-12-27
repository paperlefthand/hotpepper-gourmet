"""エラー定義モジュール。

このモジュールは、ライブラリ内で発生する例外クラスを定義します。
"""


class SearchError(Exception):
    """検索に失敗したときに送出される例外。

    原因は `message` で確認できます。次の場合に送出されます。

    - APIがエラーを返した（サーバ障害、APIキーの認証エラー、検索条件の不足や不正）
    - 通信に失敗した（接続エラー、タイムアウトなど）
    - 想定外のレスポンスが返った（200以外のステータスコード、JSONでない本文など）
    """

    def __init__(self, message: str) -> None:
        """SearchErrorを初期化します。

        Args:
            message (str): エラーメッセージ。
        """
        self.message = message
        """エラーメッセージ。通信エラーの場合、APIキーは `***` に伏せられます。"""
        super().__init__(self.message)
