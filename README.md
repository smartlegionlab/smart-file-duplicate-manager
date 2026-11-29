# Smart File Duplicate Manager <sup>v1.3.0</sup>

**Smart File Duplicate Manager** is an app for finding and managing duplicate files. Written in Python using PyQt5.

> **There is also a Rust version of this tool.**
> **[smart-file-duplicate-manager-rs](https://github.com/smartlegionlab/smart-file-duplicate-manager-rs)** - a fast command-line duplicate file manager written in Rust.
>
> It is a different tool, not a replacement. Choose the one that fits your workflow:
>
> **This Python GUI version** - desktop interface with checkboxes, groups, move with JSON logs, restore, and dark theme. It shares the Rust detection engine but keeps file handling reversible: duplicates are only moved, never deleted.
>
> **The Rust CLI version** - for users who want speed and automation: byte-level confirmation, multi-stage pipeline, reversible XDG trash, dry-run by default, reusable JSON reports, shell output, sampling mode.

Both projects are actively maintained.

---

[![GitHub release (latest by date)](https://img.shields.io/github/v/release/smartlegionlab/smart-file-duplicate-manager)](https://github.com/smartlegionlab/smart-file-duplicate-manager/)
![GitHub top language](https://img.shields.io/github/languages/top/smartlegionlab/smart-file-duplicate-manager)
[![GitHub](https://img.shields.io/github/license/smartlegionlab/smart-file-duplicate-manager)](https://github.com/smartlegionlab/smart-file-duplicate-manager/blob/master/LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/smartlegionlab/smart-file-duplicate-manager?style=social)](https://github.com/smartlegionlab/smart-file-duplicate-manager/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/smartlegionlab/smart-file-duplicate-manager?style=social)](https://github.com/smartlegionlab/smart-file-duplicate-manager/network/members)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20linux%20%7C%20macos-lightgrey)

---

## ⚠️ Disclaimer

**By using this software, you agree to the full disclaimer terms.**
**Summary:** Software provided "AS IS" without warranty. You assume all risks.
**Full legal disclaimer:** See [DISCLAIMER.md](https://github.com/smartlegionlab/smart-file-duplicate-manager/blob/master/DISCLAIMER.md)

---

## Features

### Duplicate Search

- Multi-stage detection pipeline: scan, group by size, prefix hash (first 4 KB), full hash, byte-by-byte confirmation
- Fast directory walk using `os.scandir`
- Multi-threaded scanning (uses all available processor cores)
- Byte-level accuracy: duplicates are confirmed by a byte-by-byte comparison, not only by a hash
- Filters by file size (min/max)
- Filters by extension (include/exclude)
- Path exclusion (substring match)
- Hidden files (excluded by default)
- Reversible by design: files are only moved, never deleted

### Duplicate Management

- Automatically determines the primary file in each group based on a strategy:
  - Oldest / Newest
  - Smallest / Largest
  - Shortest / Longest Path
- All other files in a group are automatically marked as duplicates
- Manually select files in each group (checkboxes)
- Ability to change the primary file in a group
- Globally select all duplicates / deselect all

### File Actions

- **Move** - duplicates are moved to the destination folder into a timestamped subfolder. A JSON log with all information about the moved files is saved in the folder.
- **Test Mode** - simulates actions without actually moving
- No permanent deletion: every action is reversible via restore

### Restore

- View all previously moved files from JSON logs
- Selective file restore to their original folders
- Automatic log update and deletion of empty folders

### Interface

- Three resizable panels:
  - Left: scan settings
  - Center: list of duplicate groups with statistics
  - Bottom: group details and file list with checkboxes
- Panel headers and inner scrollbars when content does not fit
- Search by file name
- Progress bar and status bar
- Confirmation of all important actions
- Hotkeys for basic operations
- Dark theme

---

## Requirements

- Python 3.8 or higher
- Windows / Linux / macOS
- Git (only for the installer)
- curl (only for the installer)
- PyQt5

---

## Installation

There are **two independent ways** to use this application:
- **Run from source** - clone the repo, create a virtual environment, launch manually. Nothing is installed system-wide.
- **Install system-wide** - one command creates a menu entry. Desktop shortcut is opt-in.

Choose one. They are not meant to be combined.

### Option 1 - Run from Source (no system install)

Use this if you just want to try the app or run it manually from a folder.

```bash
# 1. Clone the repository
git clone https://github.com/smartlegionlab/smart-file-duplicate-manager.git
cd smart-file-duplicate-manager
# 2. Create a virtual environment
python3 -m venv venv
# 3. Activate it
source venv/bin/activate
# 4. Install dependencies
pip install -r requirements.txt
# 5. Launch the app
python app.py
```

To run it again later:

```bash
cd smart-file-duplicate-manager
source venv/bin/activate
python app.py
```

Nothing is installed system-wide. The app runs from this folder.

### Option 2 - Install System-Wide (recommended)

Use this if you want the app in your application menu.

#### One-command install

```bash
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/smart-file-duplicate-manager/master/install.sh | bash
```

**What the installer does:**

1. Downloads the source code from GitHub.
2. Installs the application to `~/.local/share/smart-file-duplicate-manager/`.
   No root, no sudo - everything lives inside your home directory.
3. Creates a dedicated Python virtual environment at `~/.local/share/smart-file-duplicate-manager/venv/` and installs dependencies into it.
4. Registers the app in your desktop environment by creating `~/.local/share/applications/smart-file-duplicate-manager.desktop`.
5. Refreshes the desktop database so the menu entry appears without a full re-login on most systems.

**Launch after install:**
- Application menu -> **Smart File Duplicate Manager**

**Desktop shortcut (opt-in):**

By default, no Desktop shortcut is created. This is intentional - on GNOME (default on Ubuntu), desktop icons are hidden by default, which would make a shortcut invisible and confusing.

To also create a Desktop shortcut during install, pass the `SFDM_CREATE_DESKTOP_SHORTCUT=1` environment variable to **bash** - the second command in the pipeline:

```bash
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/smart-file-duplicate-manager/master/install.sh | SFDM_CREATE_DESKTOP_SHORTCUT=1 bash
```

Or export it first, then run the normal installer:

```bash
export SFDM_CREATE_DESKTOP_SHORTCUT=1
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/smart-file-duplicate-manager/master/install.sh | bash
```

> **Note:** Writing `SFDM_CREATE_DESKTOP_SHORTCUT=1 curl ... | bash` does **not** work - in a shell pipeline, an environment variable prefix applies only to the command on the **left** side of the `|`. The variable never reaches `bash`, which is on the right side. Pass it to `bash` directly, or `export` it beforehand.

**Notes:**
- On GNOME (default on Ubuntu), desktop icons may be hidden by default. Enable Desktop Icons in GNOME Tweaks to see the shortcut.
- The Desktop shortcut may show an **"Unsecured Application Launcher"** warning. Right-click -> **Allow Launching** (one-time action).
- If the menu entry does not appear immediately, log out and back in.

#### Alternative - install from a cloned repo

If you already cloned the repository, you can run the installer locally:

```bash
cd smart-file-duplicate-manager
./install.sh
```

It works the same way. It ignores any local `venv/` and creates its own under `~/.local/share/smart-file-duplicate-manager/venv/`.

### Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/smartlegionlab/smart-file-duplicate-manager/master/uninstall.sh | bash
```

**What the uninstaller removes:**
- `~/.local/share/smart-file-duplicate-manager/` - the application and its venv
- `~/.local/share/applications/smart-file-duplicate-manager.desktop` - the menu entry
- `~/Desktop/smart-file-duplicate-manager.desktop` - the Desktop shortcut (if present)

**What the uninstaller never touches:**
- `~/duplicates/` - the duplicates folder with your moved files and restore logs. It is your data. Only you decide what to do with it.

If you want to remove your data as well, run after uninstall:

```bash
rm -rf ~/duplicates
```

### Installation Paths

| Item                      | Path                                                                  |
|---------------------------|-----------------------------------------------------------------------|
| Application files         | `~/.local/share/smart-file-duplicate-manager/`                        |
| Virtual environment       | `~/.local/share/smart-file-duplicate-manager/venv/`                   |
| Application menu entry    | `~/.local/share/applications/smart-file-duplicate-manager.desktop`    |
| Desktop shortcut (opt-in) | `~/Desktop/smart-file-duplicate-manager.desktop`                      |
| User data (duplicates)    | `~/duplicates/`                                                       |

---

## Usage

1. In the left panel, specify the scan folder and the duplicates folder.
2. If necessary, adjust filters and select a strategy.
3. Click "Start Scan".
4. After scanning is complete, select the desired files (or use "Select All").
5. To restore previously moved files, use the "Tools" → "Restore Files" menu.

---

### Desktop Integration (Linux)

> **Note:** If you installed the app via `install.sh`, the application menu entry is already created automatically. The in-app option below is useful when you run the app manually from a custom location, or when you want to add a Desktop shortcut on demand.

**Creating Application Shortcuts:** The application allows you to create desktop entries directly from the menu:

1. **Go to File → Create Desktop Entry**
2. **Choose locations:**
   - ✓ Application Menu (`~/.local/share/applications/`) - adds to system app menu
   - □ Desktop (`~/Desktop/`) - creates shortcut on desktop
3. **Click "Create Entry"**

**What happens:**
- Creates `.desktop` file(s) with proper configuration
- Sets executable permissions automatically
- Uses application icon if available

**After creation:**
- **Application Menu**: Log out and back in (or restart desktop) for entry to appear
- **Desktop shortcut**: May show "Unsecured Application Launcher" warning
  - Right-click on shortcut → "Allow Launching" or "Trust"
  - This is a one-time security confirmation

**Note:** This feature is only available on Linux systems with desktop environments that support `.desktop` files (GNOME, KDE, XFCE, etc.).

---

## Hotkeys

| Action                   | Keys         |
|--------------------------|--------------|
| Select Scan Folder       | Ctrl+Shift+O |
| Select Duplicates Folder | Ctrl+Shift+D |
| Start scan               | Ctrl+R       |
| Cancel scan              | Ctrl+Shift+C |
| Reset                    | Ctrl+X       |
| Exit                     | Ctrl+Q       |
| Select all duplicates    | Ctrl+A       |
| Deselect all             | Ctrl+Shift+A |
| Test mode                | Ctrl+T       |
| Show statistics          | Ctrl+I       |
| Clear search             | Ctrl+L       |
| Move selected files      | Ctrl+M       |
| Restore files            | Ctrl+Shift+R |
| Open duplicates folder   | Ctrl+Shift+F |
| Keyboard Shortcuts       | Ctrl+/       |
| About                    | Ctrl+H       |
| Documentation            | F1           |
| Report Issue             | Ctrl+Shift+I |
| License                  | Ctrl+Alt+L   |
| Disclaimer               | Ctrl+D       |

---

## Author

**Alexander Suvorov**
- GitHub: [@smartlegionlab](https://github.com/smartlegionlab)

If you find this tool useful, please consider giving it a star on GitHub!

---

## License

BSD 3-Clause License. See the [LICENSE](LICENSE) file for more details.

---

*Made with ❤️ for the open-source community*

---

## Screenshot

![Smart File Duplicate Manager](https://github.com/smartlegionlab/smart-file-duplicate-manager/blob/master/data/images/smart-file-duplicate-manager.png)

