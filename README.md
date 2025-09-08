# Screenshot Backup Tool

An automated backup and cleanup tool for Mac screenshots with GUI.

## Quick Start

1. **Copy the main application code:**
   - Copy `screenshot_backup_tool.py` to the `src/` directory
   - The code is available in the Claude conversation artifacts

2. **Run the application:**
   ```bash
   python3 launch.py
   ```
   Or double-click the desktop shortcut: "Screenshot Backup Tool.command"

## Features

- 🖼️ Auto-detect Mac screenshots (Screenshot, Screen Shot, CleanShot, etc.)
- 📁 Organize by date into YYYY-MM-DD folders
- 🔄 Automatic backup every 5 minutes (optional)
- 🗑️ Clean up originals after backup (optional)
- 📋 Preview files before backup
- 📊 Backup statistics and logging

## Configuration

Edit `config/config.json` to customize:
- Source and destination folders
- Screenshot filename patterns  
- Auto-backup interval
- Other settings

## File Structure

```
~/Documents/AutomatedBackupSystem/
├── src/
│   └── screenshot_backup_tool.py  # Main application (add this)
├── config/
│   └── config.json               # Settings
├── logs/                         # Application logs
├── launch.py                     # Application launcher
└── README.md                     # This file
```

## Troubleshooting

- **Permission denied**: Grant Full Disk Access in System Preferences > Security & Privacy
- **No screenshots found**: Check filename patterns in config.json
- **Python errors**: Ensure Python 3.6+ is installed with tkinter

## Uninstall

Run `./uninstall.sh` or manually delete the project folder.
Your backed up screenshots will remain in ~/Documents/screenshots/
