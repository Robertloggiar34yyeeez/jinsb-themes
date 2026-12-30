# Theme asset preview

A standalone, local browser workspace for inspecting user-provided SnowBoard, PlampyUI Control Center and PlampyOG icon assets. No dependencies, network requests, system access, or changes to the existing loader.

## Use

Download `index.html` and open it locally in a modern browser. Choose a format, then choose an extracted theme directory or individual PNG, JPEG or WebP images. Folder selection requires a browser that supports directory inputs. For SnowBoard, folder import preserves paths and infers bundle identifiers from filenames inside `IconBundles`, ignoring common scale and device suffixes. Plampy formats are classified by the import selection and retain their original filenames. Preview, filter, inspect, clear, or export the asset index as JSON.

## Scope and limitations

- This is not a port of SnowBoard itself and does not apply icons to iOS or Control Center. It is an app-independent format and preview prototype.
- PlampyUI and PlampyOG archives were not available during development; their exact packaging and mappings are unverified. No theme images are included.
- ZIP extraction and compiled asset catalogs are not supported. Extract archives using your normal file tools before importing supported image files.
- No IPA, privileged runtime integration, or device testing is included.

## Validation

JavaScript syntax and five representative parser checks passed (SnowBoard bundle IDs with scale and large suffixes, CC and OG classification, non-image rejection). The browser interface has not been tested end-to-end on iOS.
