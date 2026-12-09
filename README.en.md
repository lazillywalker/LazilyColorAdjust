# LazilyColorAdjust 🎄

[日本語](README.md) | **English**

**A small offline tool for visual print-color adjustment, with a GIMP 3 plug-in.**

Version 0.2.0 — Japanese + English edition, Christmas Gift 2026.

## Download and start

Download `LazilyColorAdjust-0.2.0-linux.zip` from [Releases](https://github.com/lazillywalker/LazilyColorAdjust/releases), extract the entire folder, and open **START_HERE_EN.html** in your browser. Do not open files directly inside the ZIP.

1. **Print the reference sheet.** Use the same printer, paper, quality, and settings you will use for your photos.
2. **Compare all seven colors.** Open `index.html`, choose **English** at the top, and click the swatches closest to your printed colors. Save the results as JSON.
3. **Install the GIMP plug-in.** Find the user plug-ins folder in GIMP Preferences. From the extracted folder, run this example with the correct destination for your installation:

   ```sh
   python3 gimp/install.py --target "$HOME/.config/GIMP/3.2/plug-ins"
   ```

   To update an existing installation, add `--upgrade`. The previous plug-in folder is kept under `lca-plugin-backups`, next to the plug-ins folder. Save your work and restart GIMP.
4. **Correct your photo.** In GIMP, open **Colors → LazilyColorAdjust Print Correction…**, select your JSON, and confirm. The whole visible image is processed on a new layer. Original layers are kept.
5. **Compare.** Use **Colors → LazilyColorAdjust Toggle Before/After**. Save an XCF if you want to keep the layers and comparison state.
6. **Print through PDF.** Show the corrected result, use **File → Export As** to save a separate `.pdf`, open it in a PDF viewer, and print with the same calibration settings.

GIMP menu labels, dialog guidance, errors, progress text, and the corrected layer name follow GIMP's display language: Japanese for Japanese, English otherwise. Change GIMP's interface language in Preferences and restart if needed. The browser has its own Japanese/English selector; it remembers the choice when browser storage is available. An English reference PDF and English AI instructions are included.

## What it does

- A4 reference sheet with seven sRGB colors at a reference density of 60%.
- On-screen swatches from 20% to 100% in 5% steps, plus 1% fine adjustment.
- Back, skip, review, choose again, and start over.
- Save/load JSON with printer name, paper, quality, date, densities, and factors.
- Copy AI correction instructions or save them as UTF-8 text. Nothing is sent to an AI service by this app.
- Apply the same experimental pixel correction inside GIMP, preserving original layers, transparency, dimensions, resolution settings, and the image profile.

## Supported environment

The calibration HTML is designed for Linux, Windows, and macOS and has been tested offline on Linux Chrome. The plug-in has been tested in **Linux Flatpak GIMP 3.2.4**, with Japanese and English settings.

The current plug-in supports **8-bit non-linear RGB images with GIMP's built-in sRGB profile**. GIMP 2.10, grayscale/indexed images, higher precision, HDR, and other profiles are not supported. Unsupported input is rejected without silently converting it. Windows/macOS plug-in operation has not been tested.

Normal use requires no server, account, external API, Pillow, or NumPy. The plug-in uses Python/GI/GEGL bundled with GIMP. GIMP itself is not included. The app sends no images or personal data and does not change OS or printer-driver settings.

## Correction model and limits

`factor = 60 / selected density`. Seven color anchors and white define a tetrahedral interpolation in encoded sRGB. These seven factors are not direct multipliers for the RGB channels. The math is unchanged from version 0.1.0, and existing JSON profiles remain compatible.

This is **approximate visual correction**, not an ICC profile or precise measurement. Mixed-color interpolation is a working assumption. Keep your original photo and compare prints to verify improvement. A successful PDF color-printing workflow has been reported; printer and driver behavior varies.

Use a fully measured seven-color JSON in GIMP. Skipped colors, inconsistent factors, malformed JSON, and repeated correction on the same image are rejected. Remove/undo the previous correction and restore original visibility before trying a different profile. The compare command refuses a changed layer structure; manual eye-icon comparison remains possible.

## Development and license

```sh
node tests/core.test.js
python3 gimp/tests/test_core.py
```

See [the plug-in guide](gimp/README.en.md). PDF regeneration is a development task requiring the packages in `requirements-dev.txt` and a suitable font. Finished PDFs are included. Run `python3 tools/build_release.py` to create the distributable under `dist/`.

[MIT License](LICENSE), Copyright © 2026 lazillywalker. Embedded-font notices are in [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).

Merry Christmas!
