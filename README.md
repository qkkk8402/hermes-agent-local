# Hermes Agent CLI 共有メトリクス送信無効化キット

[Hermes Agent](https://github.com/NousResearch/hermes-agent) 用の非公式パッチです。共有メトリクスの送信設定を常にオフにし、既存のHTTP送信処理を削除します。外部通信全般を遮断する機能はありません。

## 導入

Linux・macOS・WSL2用。Git、Bash、Python 3.11以上、通信環境、依存ライブラリ用のコンパイラ等を用意する。新しい端末で仮想環境を抜け、展開先で実行する。

```bash
git clone https://github.com/qkkk8402/hermes-agent-local.git
cd hermes-agent-local
bash manage install
hash -r
"$HOME/.local/bin/hermes" patch-status
hermes setup
hermes
```

初回は公式の [5562a1f](https://github.com/NousResearch/hermes-agent/tree/5562a1fda114d316c6583f0de0c1fb17a3dcf2f8) を取得する。共有メトリクス送信の無効化を検証し、初回起動前に `~/.hermes-patched/config.yaml` に以下を設定する。既存設定を変更する場合は同じディレクトリにバックアップを作成する。

```yaml
cli:
  expose_on_path: false
telemetry:
  shared_metrics:
    enabled: false
    send: false
```

上流のランタイム専用セットアップを使い、このキットが `~/.local/bin/hermes` を作成する。別のファイルやシンボリックリンクがその場所にあれば上書きせず停止する。キットのディレクトリは移動・削除しないこと。`command -v hermes` がこのランチャーを指すか確認し、必要な場合のみ `~/.local/bin` を PATH に追加する。セットアップで統計共有を求められたら無効のままにする。

この設定は公式の通常のコマンド公開を抑制する。`hermes-acp` や `hermes-agent` も自動公開されない場合がある。既存の公開コマンドは削除しない。モデル通信と更新確認は対象外。

## 更新

プロセスを停止し ~/.hermes-patched をバックアップする。このランチャーの hermes update はキットの更新処理を呼ぶ。グローバルオプションを前置せず実行する。公式版の更新機能や公式インストーラーで上書きしない。以下はそれぞれ別の操作。

- hermes patch-status で使用中のコミットとパッチを確認
- hermes update で公式 main の最新へ更新
- hermes update refs/tags/vX.Y.Z で指定版に更新。vX.Y.Z は実際の公式リリースタグに置換。完全なコミットSHAも指定可能
- hermes rollback で直前のコードに戻す。共有の設定・DB・ツール類は復元されない

更新時は切り替え前に上記3項目が false であることとランチャー、パッチを検証する。毎回 ~/.local/share/hermes-patched/releases/ に新規取得する。失敗時は現在のコードを維持する。旧版や失敗時の作業ディレクトリは残る。current と previous の参照先を除き、不要な世代は手動で整理する。同時更新は避ける。パッチ競合時は上流の変更を確認し、パッチと検査を改訂する。新しい送信経路は自動検出できない。複数台では確認した同じSHAを指定する。キット自体の更新は git pull --ff-only で行う。設定と認証情報は含めない。

ローカルの模擬リポジトリと代替ランチャーで更新、切り戻し、パッチ失敗時の切替防止を確認済み。実環境での依存導入、Hermes起動、通信の実測は未確認。

パッチに含まれる上流コードの著作権表示とライセンスは [UPSTREAM-LICENSE](UPSTREAM-LICENSE) に記載しています。
