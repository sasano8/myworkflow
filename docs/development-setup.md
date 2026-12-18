# 開発環境の構築

リポジトリのルートで実行します。

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test,acceptance]'
sh scripts/install-hooks.sh
python -m scripts.generate_docs --check
python -m pytest -q
```

新しいcloneごとにpre-commit hookをインストールしてください。[部分コミット・既存hookとの接続](generated-documents.md)。Temporalは[任意の追加設定](temporal.md)です。

`uv`をインストールした環境では、`make format`でRuff 0.17.3による整形、`make format-check`で整形確認を実行できます。
