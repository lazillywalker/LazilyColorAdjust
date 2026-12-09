# LazilyColorAdjust 0.1.0 — Christmas Gift 2026 🎄

印刷した色を目で見比べて、写真の印刷色を調整する小さなオフラインツールを公開します。

**利用する方は `LazilyColorAdjust-0.1.0-linux.zip` をダウンロードして展開し、`START_HERE.html`を開いてください。**

- A4の7色シートを印刷して、画面で近い色を選択。
- 補正値をJSONで保存。
- GIMP 3プラグインで写真を補正し、補正前後を切替比較。
- 補正後をPDFにして印刷。

Linux Flatpak版GIMP 3.2.4で実機検証済みです。初版の画像補正は8bit・非線形RGB、GIMP内蔵sRGBに対応します。元のレイヤーは保持します。GIMP本体は同梱しません。

HTMLの色合わせはLinux・Windows・macOSで使える構成ですが、GIMPプラグインのWindows・macOS対応は未検証です。

目視による簡易補正です。ICCプロファイルによる厳密な色管理とは異なるため、元画像を残して印刷結果を確かめてください。個人の補正JSONや写真は同梱しません。

MIT License。メリークリスマス！
