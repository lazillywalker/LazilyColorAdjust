# LazilyColorAdjust for GIMP 3 — 0.2.0

[日本語](README.md) | **English**

## Install or update

In GIMP Preferences, open **Folders → Plug-ins** and find your user plug-ins folder. The exact path depends on the GIMP package and configuration. For example:

```sh
python3 gimp/install.py --target "$HOME/.config/GIMP/3.2/plug-ins"
```

Run that command from the root of this extracted distribution. To upgrade:

```sh
python3 gimp/install.py --target "$HOME/.config/GIMP/3.2/plug-ins" --upgrade
```

An upgrade moves the previous folder into `lca-plugin-backups` alongside the plug-ins folder before installing the new version. Save your images and restart GIMP. Installing without `--upgrade` never replaces an existing folder.

For manual installation, copy the complete `gimp/plug-ins/lazily-color-adjust` directory, including **lca_i18n.py** and **locale/**, into your user plug-ins directory. Keep the main `lazily-color-adjust.py` file executable. To uninstall, remove only the installed `lazily-color-adjust` directory and restart GIMP. To restore an upgrade backup, move the new folder aside and restore the saved folder under its original `lazily-color-adjust` name.

## Use

1. Open an 8-bit non-linear RGB photo using GIMP's built-in sRGB profile.
2. Choose **Colors → LazilyColorAdjust Print Correction…**.
3. Select a JSON saved by the calibration app with all seven colors measured.
4. Confirm. A new **LCA Corrected** layer is added; original layers are preserved and hidden.
5. Choose **Colors → LazilyColorAdjust Toggle Before/After** to compare.
6. Show the corrected version and export a separate PDF for printing. Save an XCF to retain the layers and comparison information.

The entire visible composite is corrected, regardless of selections. The result and the originals are shown separately so semi-transparent pixels are not composited twice. Existing 0.1.0 JSON and comparison tags remain compatible.

## Language

The plug-in follows GIMP's display language. Japanese has a bundled gettext catalog; English is the default. Dialog guidance, profile validation errors, progress, and new layer names are localized too. To change language, use GIMP's interface-language preference and restart. The browser calibration app has a separate language selector.

## Limitations

The correction math is unchanged: density ratios and tetrahedral interpolation in encoded sRGB. It is experimental visual calibration, not ICC-based color management. All seven colors must be measured. Non-sRGB, grayscale/indexed, HDR, and precision above 8-bit are rejected. GIMP 2.10 is not supported. Linux Flatpak GIMP 3.2.4 has been tested in English and Japanese; other platforms remain untested.

Original pixel data, transparency, image size, resolution settings, and color profile are preserved. The corrected layer is a raster snapshot; editable text and other layer content stay editable in the originals. The plug-in does not print, change drivers, send files, or require external Python packages.

A second correction on the same image is rejected. Undo the correction (and any later comparison actions) to rerun it, or delete the corrected layer and restore the original visibility manually. If you add or delete layers, automatic comparison stops to avoid hiding the wrong content.

MIT License; see [LICENSE](../LICENSE). GIMP is not included.
