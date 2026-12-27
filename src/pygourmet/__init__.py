"""[ホットペッパーグルメ API](https://webservice.recruit.co.jp/doc/hotpepper/reference.html) のシンプルで型安全な Python クライアントライブラリ。

.. include:: ../../README.md
   :start-after: クライアントライブラリです.
   :end-before: ## コントリビューション
"""

from .client import Api
from .errors import SearchError
from .option import Option
from .shop import Shop

__all__ = ["Api", "Option", "SearchError", "Shop"]
