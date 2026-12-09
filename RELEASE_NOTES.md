# LazilyColorAdjust 0.2.0 — Japanese + English 🎄

English support is now included alongside Japanese.

- Browser language selector, English AI instructions and reference PDF.
- GIMP menus, dialog guidance, validation errors, progress and layer names follow GIMP's language.
- English quick start and installation guide.
- Existing 0.1.0 JSON profiles remain compatible. Correction math is unchanged.
- Use `--upgrade` to update the plug-in while keeping a backup; restart GIMP afterwards.

Download `LazilyColorAdjust-0.2.0-linux.zip`, extract it, and open `START_HERE_EN.html` (English) or `START_HERE.html` (日本語).

日本語と英語に対応しました。色合わせ画面で言語を切り替えられ、GIMP側は本体の表示言語に従います。既存のJSONと今回成功した補正処理はそのまま使えます。更新にはインストールコマンドに `--upgrade` を付けて、GIMPを再起動してください。

Tested on Linux Flatpak GIMP 3.2.4. The plug-in supports 8-bit non-linear RGB using GIMP's built-in sRGB. Visual correction is approximate; verify with actual prints. MIT License.
