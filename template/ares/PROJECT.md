# @PROJECT@ ｜ 適用プロファイル
- 規約プロファイル: @PROFILE@
- ARES 0.1.4 の初回配置。GitHub連携と保護設定は未確認。
- 初回配置の起点: 未記入。雛形のままの最初のコミットのSHAを、次の変更で記入する。
- backend/ がRustワークスペース。版は backend/rust-toolchain.toml を正本とする。Rust 2024、resolver 3、Linux x86_64、既定features。
- Python 3.11以上は標準ライブラリを使用。3.10では仮想環境で python3 -m pip install tomli==2.2.1 を実行する。
- 自動検査は RULES.md の B01–B04。プロファイルは審査対象を決める。追加する能力と対象の変更はプロジェクト単位で一度記録する。
- 公開API、対応環境、出荷判定者を最初の仕様変更で確定する。既存プロジェクトへの規約移行は差分を確認し、このファイルを保持する。
