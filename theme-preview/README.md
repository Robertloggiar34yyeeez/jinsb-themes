# Theme asset preview

Local browser workspace for inspecting user-provided SnowBoard, PlampyUIPro and PlampyOG icon images. No system access, installation, or changes to the existing loader.

## Import ZIP collections

Python 3 and Pillow are required for converting Photoshop-format previews (some PlampyOG icons have a `.png` filename but a PSD payload). With Pillow installed in a local Python environment:

```sh
python prepare_preview.py --output preview "PlampyUIPro.zip" "PlampyOG.zip" "SnowBoardTheme.zip"
```

Use the actual filenames on disk and omit any archives you don't have. Output must be a new local directory. Open `index.html` in a browser and select the generated `preview` folder. Choose a collection filter to explore its variants, or export the neutral JSON asset index. Folder import requires a browser with directory selection support. Individual images can also be selected manually.

## Tested with actual uploaded archives

| Collection | Unique icon previews |
| --- | ---: |
| PlampyUIPro | 16 |
| PlampyOG — Plampy | 54 |
| PlampyOG — Pulsar | 55 |
| Total | 125 |

A duplicate set of 16 Pro images was removed. Ten OG PSD composites with PNG filenames were converted to PNG previews. The SnowBoard ZIP importer passed a synthetic `IconBundles` fixture, invalid-signature rejection, unsafe archive path rejection and non-image exclusion. Browser classifier and JS syntax checks passed.

## Scope

Only standard icon images (and flattened PSD previews) are handled. Executables, installation scripts, animation data and compiled asset catalogs are deliberately excluded. No theme files, binaries or user-uploaded artwork are committed. The JSON is a preview index, not an installer. SnowBoard itself is not ported, system-wide icons and Control Center are not changed, and no IPA/device test has been performed.
