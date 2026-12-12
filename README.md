# Hermes Agent CLI 共有メトリクス送信無効化キット

[Hermes Agent](https://github.com/NousResearch/hermes-agent) 用の非公式パッチです。共有メトリクスの送信設定を常にオフにし、既存のHTTP送信処理を削除します。外部通信全般を遮断する機能はありません。

## 導入

Linux・macOS・WSL2用。Git、Bash、Python 3.11以上、通信環境、依存ライブラリ用のコンパイラ等を用意する。新しい端末で仮想環境を抜け、展開先で実行する。

```bash
git clone https://github.com/qkkk8402/hermes-agent-local.git
cd hermes-agent-local
bash manage install
export PATH="$HOME/.local/share/hermes-patched/bin:$PATH"
hash -r
hermes setup
hermes
```

初回は公式 5562a1fda114d316c6583f0de0c1fb17a3dcf2f8 を取得。共有メトリクスを送らないパッチを適用し、設定12通りと送信関数を検査。上流の scripts/run-in-hermes-env で依存を準備し、--version 成功後に切り替える。既存の公式版やDesktopとは別のCLIなので、このキットを移動・削除せずに使う。設定や秘密情報は ~/.hermes-patched に分離。統計収集も避ける場合はセットアップ時に共有を断り、config.yaml の telemetry.shared_metrics.enabled と send を共に false にする。更新確認やモデル通信は対象外。

## 旧版から hermes コマンドを追加する

既存のクローンのルートで実行する。再インストールや初期設定は不要。

```bash
git pull --ff-only && bash manage link
export PATH="$HOME/.local/share/hermes-patched/bin:$PATH"
hash -r
command -v hermes
hermes patch-status
```

新規導入では install が専用の `~/.local/share/hermes-patched/bin/hermes` を作成する。既存の `~/.local/bin/hermes` は変更しない。旧版で同名ファイルが原因で link に失敗した場合も上記で移行できる。専用パスに別のファイルがある場合は上書きしない。

新しい端末でも使うには、上記の export 行を Bash なら `~/.bashrc`、Zsh なら `~/.zshrc` の他の PATH 設定より後に追加する。`command -v hermes` が専用パスを指すことを確認する。別のコマンドが優先される場合は `type -a hermes` で alias や関数も確認する。PATH に関係なく `bash manage status` でも検証できる。

## 更新

プロセスを停止し ~/.hermes-patched をバックアップする。このランチャーの hermes update はキットの更新処理を呼ぶ。グローバルオプションを前置せず実行する。公式版の更新機能や公式インストーラーで上書きしない。以下はそれぞれ別の操作。

- hermes patch-status で使用中のコミットとパッチを確認
- hermes update で公式 main の最新へ更新
- hermes update refs/tags/vX.Y.Z で指定版に更新。vX.Y.Z は実際の公式リリースタグに置換。完全なコミットSHAも指定可能
- hermes rollback で直前のコードに戻す。共有の設定・DB・ツール類は復元されない

毎回 ~/.local/share/hermes-patched/releases/ に新規取得する。失敗時は現在のコードを維持する。旧版や失敗時の作業ディレクトリは残る。current と previous の参照先を除き、不要な世代は手動で整理する。同時更新は避ける。パッチ競合時は上流の変更を確認し、パッチと検査を改訂する。新しい送信経路は自動検出できない。複数台では確認した同じSHAを指定する。キット自体の更新は git pull --ff-only で行う。設定と認証情報は含めない。

ローカルの模擬リポジトリと代替ランチャーで更新、切り戻し、パッチ失敗時の切替防止を確認済み。実環境での依存導入、Hermes起動、通信の実測は未確認。

パッチに含まれる上流コードの著作権表示とライセンスは [UPSTREAM-LICENSE](UPSTREAM-LICENSE) に記載しています。
