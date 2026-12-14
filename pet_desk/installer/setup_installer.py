from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox


APP_NAME = "Pet Desk"
EXE_NAME = "PetDesk.exe"
ICON_NAME = "pet_icon.ico"


def resource_path(name: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / "payload" / name
    return Path(__file__).resolve().parent.parent / name


def ps_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def create_shortcut(shortcut_path: Path, target: Path, working_dir: Path, icon: Path, description: str) -> None:
    shortcut_path.parent.mkdir(parents=True, exist_ok=True)
    script = f"""
$wsh = New-Object -ComObject WScript.Shell
$s = $wsh.CreateShortcut({ps_quote(str(shortcut_path))})
$s.TargetPath = {ps_quote(str(target))}
$s.WorkingDirectory = {ps_quote(str(working_dir))}
$s.IconLocation = {ps_quote(str(icon))}
$s.Description = {ps_quote(description)}
$s.Save()
""".strip()
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        check=True,
        capture_output=True,
        text=True,
    )


def install() -> Path:
    install_dir = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "PetDesk"
    install_dir.mkdir(parents=True, exist_ok=True)

    exe_src = resource_path(EXE_NAME)
    icon_src = resource_path(ICON_NAME)
    if not exe_src.exists():
        raise FileNotFoundError(f"Missing payload: {exe_src}")
    if not icon_src.exists():
        raise FileNotFoundError(f"Missing payload: {icon_src}")

    exe_dst = install_dir / EXE_NAME
    icon_dst = install_dir / ICON_NAME
    shutil.copy2(exe_src, exe_dst)
    shutil.copy2(icon_src, icon_dst)

    # Uninstall script (simple, user-local)
    uninstall_ps1 = install_dir / "uninstall.ps1"
    uninstall_ps1.write_text(
        """$ErrorActionPreference = 'Stop'
$installDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$desktop = [Environment]::GetFolderPath('Desktop')
$desk = Join-Path $desktop 'Pet Desk.lnk'
$startDir = Join-Path $env:APPDATA 'Microsoft\\Windows\\Start Menu\\Programs\\Pet Desk'
if (Test-Path $desk) { Remove-Item -Force $desk }
if (Test-Path $startDir) { Remove-Item -Recurse -Force $startDir }
Write-Host 'Shortcuts removed. You can delete the install folder after closing the app:'
Write-Host $installDir
""",
        encoding="utf-8",
    )

    desktop = Path(subprocess.run(
        ["powershell", "-NoProfile", "-Command", "[Environment]::GetFolderPath('Desktop')"],
        check=True, capture_output=True, text=True
    ).stdout.strip())
    start_menu_dir = Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Pet Desk"

    create_shortcut(desktop / "Pet Desk.lnk", exe_dst, install_dir, icon_dst, "Pet Desk - desktop pet companion")
    create_shortcut(start_menu_dir / "Pet Desk.lnk", exe_dst, install_dir, icon_dst, "Pet Desk - desktop pet companion")
    create_shortcut(start_menu_dir / "Uninstall Pet Desk.lnk", Path("powershell.exe"), install_dir, icon_dst,
                    "Uninstall Pet Desk (removes shortcuts)")

    # Make the uninstall shortcut run the script
    uninstall_shortcut = start_menu_dir / "Uninstall Pet Desk.lnk"
    script = f"""
$wsh = New-Object -ComObject WScript.Shell
$s = $wsh.CreateShortcut({ps_quote(str(uninstall_shortcut))})
$s.TargetPath = 'powershell.exe'
$s.Arguments = "-NoProfile -ExecutionPolicy Bypass -File {ps_quote(str(uninstall_ps1))}"
$s.WorkingDirectory = {ps_quote(str(install_dir))}
$s.IconLocation = {ps_quote(str(icon_dst))}
$s.Description = 'Uninstall Pet Desk (removes shortcuts)'
$s.Save()
""".strip()
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
                   check=True, capture_output=True, text=True)

    return install_dir


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    try:
        # Try to set icon for the messagebox window
        icon = resource_path(ICON_NAME)
        if icon.exists():
            try:
                root.iconbitmap(default=str(icon))
            except Exception:
                pass
    except Exception:
        pass

    try:
        install_dir = install()
    except Exception as exc:
        messagebox.showerror("Pet Desk Setup", f"Installation failed:\n\n{exc}")
        root.destroy()
        return

    launch = messagebox.askyesno(
        "Pet Desk Setup",
        "Pet Desk was installed successfully.\n\n"
        f"Location: {install_dir}\n\n"
        "A Desktop shortcut and Start Menu shortcut were created.\n\n"
        "Do you want to launch Pet Desk now?",
    )
    if launch:
        exe = install_dir / EXE_NAME
        try:
            subprocess.Popen([str(exe)], cwd=str(install_dir), close_fds=True)
        except Exception as exc:
            messagebox.showerror("Pet Desk Setup", f"Installed, but could not launch:\n\n{exc}")
    root.destroy()


if __name__ == "__main__":
    main()

