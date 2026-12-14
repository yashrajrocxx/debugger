# ADB Wireless Manager - Professional CLI Tool

A comprehensive command-line interface for managing Android Debug Bridge (ADB) wireless connections and device operations.

## Features

✨ **Smart Connection Management**
- **Auto IP Detection**: IP address automatically saved after pairing
- Pair devices wirelessly with pairing codes
- One-tap connect with auto-filled values
- Disconnect devices individually or all at once

📱 **Device Operations**
- List all connected devices
- Select active device for operations
- View selected device status

📦 **Advanced Package Management**
- **Number-Based Selection**: Use package numbers (e.g., 5, 6, 7) instead of typing names
- **Batch Operations**: Uninstall multiple packages with comma-separated numbers (e.g., 5,6,7,15)
- List all packages (all/system/user)
- Install APK files
- Uninstall user applications
- Hide system applications (requires root)

🎨 **Professional Interface**
- Colored output for better readability
- Smart default values (just press Enter!)
- Clear success/error/warning messages
- Interactive menu system
- Session logging
- Helpful tips throughout

🔒 **Safety Features**
- Dry-run mode to test commands without execution
- Confirmation for batch operations
- Input validation
- Clear error messages
- Operation summaries

## Requirements

- Python 3.6+
- `colorama` package (for colored output)
- ADB tools (included in `tools/` directory)

## Installation

1. Ensure Python is installed:
```powershell
python --version
```

2. Install required package (if not already installed):
```powershell
pip install colorama
```

## Usage

Run the application:
```powershell
python cmd.py
```

### Menu Options

**[1] Pair Device**
- Enter IP address (e.g., 192.168.1.100)
- Enter pairing port (shown on device, e.g., 37845)
- Enter pairing code (6-digit code shown on device)
- **IP is automatically saved for next connection!**

**[2] Connect Device**
- **IP auto-filled from pairing** - just press Enter!
- Port defaults to 5555 - just press Enter!
- Or enter custom values if needed

**[3] Disconnect Device**
- Disconnect selected device or all devices

**[4] List Connected Devices**
- View all currently connected devices

**[5] Select Device**
- Choose active device for operations

**[6] List Packages**
- View installed packages by type:
  - All packages
  - System packages only
  - User packages only
- **Remember package numbers for easy uninstall!**

**[7] Install APK**
- Enter path to APK file to install

**[8] Uninstall Package** ⭐ ENHANCED
- **Use package numbers from list**: `42` or `5,6,7` for multiple
- Or enter package name directly: `com.example.app`
- Choose normal uninstall or system hide
- **Batch operation with summary!**

**[9] Toggle Dry-Run Mode**
- Enable/disable command simulation mode
## Quick Start Examples

### Example 1: First Time Setup (Super Easy!)
```bash
1. Run: python cmd.py
2. Choose [1] Pair Device
   - Enter IP: 192.168.1.100
   - Enter port: 37845
   - Enter code: 123456
3. Choose [2] Connect Device
   - Press Enter (IP auto-filled!)
   - Press Enter (port defaults to 5555)
4. Done! You're connected!
```

### Example 2: Uninstall Multiple Apps
```bash
1. Choose [6] List Packages
   - Select type (All/System/User)
   - Note package numbers: 5, 8, 12
2. Choose [8] Uninstall Package
   - Enter: 5,8,12
   - Confirm the list
   - Choose uninstall mode
   - Done! All 3 apps removed!
```

### Example 3: Remove Bloatware
```bash
1. [2] Connect (IP auto-filled - just press Enter twice!)
2. [6] List Packages → Choose "System packages"
3. Note unwanted apps: 15, 16, 17, 20, 25
4. [8] Uninstall → Enter: 15,16,17,20,25
5. Choose "System app (hide for user 0)"
6. Clean phone achieved! 🎉
```

## Pro Tips

### 💡 Tip 1: Auto-Fill Saves Time
After pairing once, the IP is remembered:
- Just press Enter when connecting
- No need to type IP again!

### 💡 Tip 2: Use Numbers, Not Names
Instead of typing `com.very.long.package.name.app`:
- List packages first
- Note the number (e.g., 42)
- Uninstall using: `42`

### 💡 Tip 3: Batch Uninstall
Remove multiple apps at once:
- Single: `42`
- Multiple: `5,6,7,8,9`
- Many: `10,11,12,13,14,15,16,17,18,19,20`

### 💡 Tip 4: Test First
Enable dry-run mode (Option 9) to test without making changes

### 💡 Tip 5: Keep It Connected
- Device screen should be on
- Both devices on same Wi-Fi
- Wireless Debugging stays enabled

**[0] Exit**
- Exit the application

## How to Enable Wireless Debugging on Android

### For Android 11 and higher:

1. Go to **Settings**
2. Navigate to **Developer Options**
   - If not visible: **About phone** → Tap **Build number** 7 times
3. Enable **Wireless Debugging**
4. For **Pairing**:
   - Tap **Pair device with pairing code**
   - Note the IP address, port, and 6-digit pairing code
   - Use option [1] in the app
5. For **Connecting**:
   - View the **IP address & Port** under Wireless Debugging
   - Use option [2] in the app

## Session Logging

All operations are automatically logged to timestamped files:
- Format: `adb_session_YYYYMMDD_HHMMSS.log`
- Contains detailed operation logs for troubleshooting

## Color Legend

- 🟢 **Green**: Success messages, available options
- 🔴 **Red**: Error messages, critical warnings
- 🟡 **Yellow**: Warnings, input prompts
- 🔵 **Cyan**: Information messages, headers
- 🟣 **Magenta**: Section headers

## Troubleshooting

### "ADB binary not found"
- Ensure `tools/adb.exe` exists in the project directory
- Check the ADB path in the script configuration

### "Connection refused"
- Verify Wireless Debugging is enabled on device
- Check if device and computer are on the same network
- Try pairing again if connection fails

### "Device not found"
- Use option [4] to list connected devices
- Use option [5] to select a device before operations

### Package installation fails
- Ensure APK file path is correct
- Check if device has sufficient storage
- Verify APK is compatible with device

## Tips

- Always pair devices before connecting
- Use dry-run mode to test commands safely
- Keep session logs for troubleshooting
- Disconnect devices when not in use to save battery

## License

This tool is provided as-is for development and debugging purposes.

## Support

For issues or questions:
1. Check session logs for detailed error information
2. Verify ADB connection manually using `tools\adb.exe devices`
3. Ensure all prerequisites are met
