# Times Table PDF Generator

A cross-platform Python application built with **Flet** and **fpdf2** for generating printable multiplication tables. Designed with a mobile-first portrait interface, it lets you define custom **Start** and **End** ranges for both axes, preview the grid on a separate screen, and export a 2-page A4 PDF containing both a blank practice worksheet and a full answer key.

## Features

* **Custom X and Y Ranges:** Choose any integer start and end values (including zero or negative numbers) with real-time integer-only input filtering.
* **2-Page PDF Export:** Automatically generates a printable A4 document with **Page 1** formatted as a blank worksheet and **Page 2** formatted as the completed answer key.
* **Dynamic Full-Page Scaling:** Stretches rows and columns to fill 100% of the available page area in either **Portrait** or **Landscape** orientation, scaling font sizes automatically to fit each cell.
* **Dedicated Preview Screen:** Inspect the generated multiplication table on a separate scrollable screen before exporting.

---

## Project Structure

```text
times-tables/
├── pyproject.toml
├── README.md
└── src/
    ├── main.py                 # Entry point for flet build
    ├── assets/
    │   └── icon.png            # App launcher & window icon
    └── times_tables.py         # Core Flet UI and fpdf2 generation logic
```

---

## Environment Setup

### Prerequisites
* **Python 3.14+**
* **[uv](https://astral.sh)** (Python package and project manager)
* **Android Studio** *(required only if compiling the Android APK)*

### 1. Install Project Dependencies
Clone the repository and sync the virtual environment:

```bash
uv sync
```

### 2. Android SDK Setup *(Optional — for APK Builds)*
If you plan to compile an Android `.apk`:
1. Install **Android Studio** and open **Tools > SDK Manager**.
2. Under **SDK Platforms**, install **Android 15.0 (API 35)**.
3. Under **SDK Tools** (check **Show Package Details**), install:
   * **Android SDK Build-Tools 35.0.0**
   * **Android SDK Platform-Tools**
   * **Android SDK Command-line Tools (version 22.0 or earlier)** *(Note: `flet build` relies on `sdkmanager`, which was deprecated in Command-line Tools v23+).*
4. Set the required environment variables (example paths for Windows):
   ```powershell
   $env:ANDROID_HOME = "env:LOCALAPPDATA\Android\Sdk"
   $env:ANDROID_SDK_ROOT = "env:LOCALAPPDATA\Android\Sdk"
   $env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
   ```

---

## Running from Source

Launch the desktop app directly via `uv`:

```bash
uv run main
```

To test the app in a web browser:

```bash
uv run flet run --web src/main.py
```

---

## Building Standalone Packages

### Android APK
Compiles a release `.apk` to `build/apk/`:

```bash
uv run flet build apk
```

Send to Android with ADB

```bash
& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" install -r build\apk\app-release.apk
```

### Windows Executable
Compiles a standalone Windows `.exe` to `build/windows/`:

```bash
uv run flet build windows
```
