# Mobile installation

Install Flutter 3.47.0 or newer and the iOS or Android platform toolchain. From
this directory:

```sh
flutter pub get
flutter test
flutter build ios --no-codesign
flutter build apk
```

The dashboard currently uses bundled synthetic examples only. On Flutter 3.50.1,
`flutter pub get`, `flutter analyze`, `flutter test`, and `flutter build ios
--no-codesign` pass. Android build validation remains pending because this
environment is missing the Android SDK command-line tools. Device/simulator,
BLE-pairing, and vehicle validation remain separate acceptance gates.
