# myworkflow

Pythonの注釈と型付きの業務契約を正本に、要件定義書・インターフェース・実装骨格を再現可能に生成するライブラリです。同じ契約で業務フローを実行し、宣言から実装や受入シナリオまでを固定IDで追跡できます。[構成と公開API](docs/architecture.md)

## インストール

リポジトリのルートで、Python 3.14 の仮想環境を作成します。

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install .
```

## 実行例

購買の申請・承認・発注確定を、外部サービスなしで実行します。最後に `confirmed` が表示されます。

```sh
python -m examples.apps.purchase
```

[サンプルと生成ドキュメント](examples/README.md) · [開発環境の構築](docs/development-setup.md)
