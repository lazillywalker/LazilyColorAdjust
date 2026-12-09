# LazilyColorAdjust 🎄

**日本語** | [English](README.en.md)

**紙に印刷した色を目で比べて、写真の印刷色を調整する、オフラインの小さな道具です。**

A small offline tool for visual print-color adjustment, with a GIMP 3 plug-in. A Christmas gift for anyone who wants a simpler way to compare screen and print colors.

**Version 0.2.0 — Christmas Gift 2026**

## ダウンロードして始める

[Releases](https://github.com/lazillywalker/LazilyColorAdjust/releases)から`LazilyColorAdjust-0.2.0-linux.zip`をダウンロードし、フォルダーごと展開します。`START_HERE.html`をブラウザで開いてください。ZIP内から直接開かないでください。

1. **基準色を印刷**：今後使うプリンター、用紙、品質、設定でA4のPDFを印刷します。
2. **7色を選ぶ**：`index.html`を開き、印刷色に近い画面の見本を選びます。JSONで結果を保存します。
3. **GIMPで補正**：プラグインを配置してGIMPを再起動し、写真を開いて保存したJSONを適用します。
4. **PDFで印刷**：補正後を別名のPDFへエクスポートし、PDFビューアーから同じ印刷条件でカラー印刷します。

GIMPプラグインの配置例（ユーザー用フォルダーはGIMPの設定画面で確認）：

```sh
python3 gimp/install.py --target "$HOME/.config/GIMP/3.2/plug-ins"
```

GIMPの「色」メニューに「LazilyColorAdjust 印刷用補正…」と「LazilyColorAdjust 補正前後を切り替える」が追加されます。画像全体を新しいレイヤーに補正し、元のレイヤーを保持します。

詳しくは[はじめに](START_HERE.html)と[GIMPプラグインの説明](gimp/README.md)を参照してください。HTMLファイルはGitHubの画面で実行せず、ダウンロードしたローカルファイルを開いて使います。

## 表示言語

色合わせ画面の右上で日本語／英語を切り替えられます。日本語以外のブラウザでは英語が初期表示になります。GIMPプラグインのメニュー・ダイアログ・エラー・進捗・補正レイヤー名はGIMP本体の表示言語に従います。GIMPの言語変更後は再起動してください。英語版の基準PDF、AI用指示、使い方も同梱しています。既存の0.1.0のJSONはそのまま読み込めます。

既存のプラグインを更新する場合は、インストールコマンドの末尾に `--upgrade` を追加してください。旧版は `lca-plugin-backups` に保存されます。

## できること

- 専用測色器を使わない、7色の目視調整。
- 20〜100％、5％刻みの見本と1％刻みの微調整。
- 戻る、スキップ、選び直し、結果確認。
- 印刷条件と日時を含む補正JSONの保存・読込。
- AI用補正指示のコピーとテキスト保存（アプリからの送信はありません）。
- GIMP 3での画像補正と補正前後の比較。
- 元のレイヤー、透明度、画像サイズ、解像度設定の保持。

## 対応環境

| 機能 | 対応・確認範囲 |
| --- | --- |
| HTMLの色合わせ | Linux・Windows・macOSで使える構成。Linux Chromeでオフライン動作を確認 |
| GIMPプラグイン | GIMP 3用。Linux Flatpak版GIMP 3.2.4で実機検証 |
| 画像 | 初版は8bit・非線形RGB、GIMP内蔵sRGBプロファイル |
| ネット接続 | ダウンロード後の通常利用は不要。画像・個人情報の外部送信なし |
| 追加ライブラリ | 通常利用は不要。GIMPプラグインはGIMP同梱Python/GI/GEGLを使用 |

GIMP 2.10、16bit以上、別の色空間は初版では未対応です。プラグインはWindows・macOSでは未検証です。GIMP本体は同梱していません。

## 補正について

基準濃度は60％で、係数を`60 ÷ 選択した濃度`で計算します。GIMP側は7色と白を基準に、sRGBの数値空間で四面体補間を行います。RGBチャンネルに7色の係数をそのまま掛ける処理ではありません。

**目視による簡易補正であり、ICCプロファイルや厳密な測色による色管理とは異なります。** 混合色の処理は仮定を含む試作方式です。元の画像を保管し、印刷して改善を確認してください。

PDF経由でカラー印刷に成功した実例があるため、この配布版ではPDFでの印刷を案内します。プリンターやビューアー、ドライバーの挙動は環境によって異なります。OSやプリンタードライバーの設定を直接変更しません。

## 検証

- JavaScriptの計算・JSON・指示生成テスト6件。
- ブラウザのオフライン操作、JSON/TXT保存、JSON再読込、狭い画面の表示を確認。
- A4 PDFのRGB値、sRGB ICC、埋込日本語フォント、ページ構成を検証。
- プラグインの単体テスト6件、実際のGIMPによる統合検証を日本語・英語それぞれで実施。
- 参照用Python実装とGIMP出力は、1536×1024写真の全RGB値が一致。
- 利用者から、補正とPDF経由のカラー印刷の成功報告あり。全機種の動作を保証するものではありません。

```sh
node tests/core.test.js
python3 gimp/tests/test_core.py
```

開発用の詳しい情報は[色合わせの技術メモ](docs/calibration-development.md)と[GIMPの説明](gimp/README.md)にあります。PDF再生成には`requirements-dev.txt`の開発用ライブラリと日本語フォントが必要です。完成PDFは同梱済みです。

## 保存したJSONについて

補正値はプリンター・用紙・品質ごとに作成してください。配布物には個人の補正JSONを含めていません。`profiles/example.json`は形式確認用の架空サンプルであり、そのまま印刷補正に使うものではありません。

## 不具合報告

GitHub Issuesに、OS、GIMPのバージョンと導入方法、画像の精度・プロファイル、操作手順、エラー内容を記載してください。個人の写真やプリンター名などは、必要に応じて伏せてください。

## ライセンス

独自コードは[MIT License](LICENSE)です。Copyright © 2026 lazillywalker。

PDFに埋め込んだ梅PゴシックC5の利用条件は[THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt)に記載しています。GIMPなど外部ソフトウェアの条件は、それぞれのライセンスに従います。

メリークリスマス。気軽な色合わせの助けになれば幸いです。
