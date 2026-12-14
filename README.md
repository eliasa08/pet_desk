# Pet Desk

A small, cozy **desktop pet companion** for Windows, inspired by the feel of a Furever-Dock-style desktop pet (desktop pet, skills, reminders, gentle daily rhythm).  
Built with **Python + tkinter** (no external runtime dependencies).

## Download / Install (recommended)
Use the installer:
- `dist/PetDesk-Setup.exe`

What the installer does:
- Installs Pet Desk for the current user to `%LOCALAPPDATA%\PetDesk`
- Creates a **Desktop shortcut** (with icon)
- Creates a **Start Menu shortcut**

## Portable option
You can also run the app directly without installing:
- `dist/PetDesk.exe`

## Run from source
```powershell
python pet_app.py
```

## How to use
- **Drag** the pet around your desktop.
- **Double-click** the pet to open/close the control panel.
- **Right-click** the pet for: choose pet, skills, quick actions, mini size, exit.
- In the panel: use **Skills**, ask for a quick tip ("Need a hand?"), and set **Reminders**.

## Features
- **Desktop overlay pet** (always-on-top, transparent background on Windows)
- **6 pets**: Mochi (cat), Biscuit (dog), Pip (bunny), Bao (panda), Maple (fox), Cocoa (bear)
- **8 skills per pet** (common + species-specific animations/actions)
- **Reminders** with popup notifications
- **Project icon** (`pet_icon.ico`)

## Build
### Build the app exe
```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconsole --onefile --name PetDesk --icon pet_icon.ico --add-data "pet_icon.ico;." pet_app.py
```

### Build the setup exe (creates Desktop/Start Menu shortcuts)
```powershell
python -m PyInstaller --noconsole --onefile --name PetDesk-Setup --icon pet_icon.ico --add-data "dist\PetDesk.exe;payload" --add-data "pet_icon.ico;payload" installer\setup_installer.py
```
Contact with author eliasadam12@outlook.com
