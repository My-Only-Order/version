# version

This repository publishes the update manifests for the Android business apps. Each app reads its
manifest file from this repository to decide whether to offer the user an update.

## Files

| File                       | App                |
| -------------------------- | ------------------ |
| `business-app-admin.json`  | Business App Admin |
| `business-app-helper.json` | Business App Helper |

## Fields

| Field          | Type    | Description                                                    | Example                                                                                          |
| -------------- | ------- | -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| `version`      | string  | The latest published version, in `MAJOR.MINOR.PATCH` form.     | `"1.0.0"`                                                                                        |
| `apkUrl`       | string  | The raw GitHub URL where the APK is downloaded from.           | `"https://raw.githubusercontent.com/My-Only-Order/version/refs/heads/main/business-app-admin.apk"` |
| `forceUpdate`  | boolean | `true` if users must update before continuing to use the app.  | `false`                                                                                          |
| `releaseNotes` | string  | The message shown to users in the update prompt.               | `"Would you like to download it now ?"`                                                          |

## Publishing a new version

1. Upload the new APK to this repository (for example `business-app-admin.apk`).
2. In the matching JSON file, update `version` to the new version number and `apkUrl` to the raw
   GitHub URL of the uploaded APK.
3. Set `forceUpdate` to `true` if users must update before they can keep using the app; otherwise
   leave it `false`.
4. Write the message to show in the update prompt in `releaseNotes`.
5. Commit the changes to `main`. The apps pick up the new manifest from the `main` branch.

## Adding a manifest

1. Create the JSON file at the root of this repository, named after the app in lowercase kebab-case
   (for example `business-app-<name>.json`), and add it to the [Files](#files) table.
2. Include all four fields from [Fields](#fields) — `version`, `apkUrl`, `forceUpdate` and
   `releaseNotes` — copying an existing manifest as a starting point.
3. The repository has no validation script, so check that the file is valid JSON before committing,
   for example with `python3 -m json.tool business-app-<name>.json`.

A minimal `business-app-<name>.json` for a first release looks like this (replace `<name>` with the
app name):

```json
{
    "version": "1.0.0",
    "apkUrl": "https://raw.githubusercontent.com/My-Only-Order/version/refs/heads/main/business-app-<name>.apk",
    "forceUpdate": false,
    "releaseNotes": "Would you like to download it now ?"
}
```

## Example

Current contents of `business-app-admin.json`:

```json
{
    "version": "1.0.0",
    "apkUrl": "https://raw.githubusercontent.com/My-Only-Order/version/refs/heads/main/business-app-admin.apk",
    "forceUpdate": false,
    "releaseNotes": "Souhaitez-vous la télécharger maintenant ?"
}
```
