# Black GTF for Android

This folder contains the touch-first Kivy port. The APK is built by the GitHub Actions workflow `Build Android APK`.

The first release is an offline edition: chat replies use the on-device response memory, while games and utilities run locally. No network permission or external AI service is required.

The calculator validates expressions with an AST allow-list; exponent operations are bounded to avoid oversized results.
