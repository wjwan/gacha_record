# Gacha Record - Quick Start Guide (macOS)

## Installation & Running

### Step 1: First Time Setup
```bash
cd gacha_record
chmod +x launcher.sh setup.sh
./setup.sh
```

### Step 2: Start the App
```bash
./launcher.sh
```

Your browser will open automatically at: **http://127.0.0.1:5173**

### Step 3: Using the App

#### Tab 1: Upload & Process Screenshots
1. Select your pool type: **限定卡池** (Limited), **常驻卡池** (Standard), or **弧盘池** (Arc/Weapons)
2. Click the upload area or drag-and-drop screenshots (PNG, JPG, BMP)
3. *(Optional)* Expand "追加历史记录" to upload a previous JSON to append records
4. Click **🚀 开始处理** to process the screenshots
5. View extracted records and click **💾 导出 JSON** to download

#### Tab 2: View Statistics
1. Click **📁 导入 manifest.json** to import your exported JSON
2. Switch between pool types using the tabs
3. View stats, charts, and rankings
4. Browse items by Character/Weapon tabs

## Features

✅ **AI-Powered OCR** - Automatically extracts pull data from screenshots
✅ **Two-Tab Interface** - Upload and Stats in one unified app
✅ **Smart Image Fallback** - Shows text placeholder if images aren't available
✅ **Three Pool Types** - Limited, Standard, Arc/Weapons
✅ **Portable JSON** - Easy backup and sharing of pull history
✅ **Real-time Charts** - Distribution and trending visualizations
✅ **Responsive Design** - Works on desktop and larger screens

## File Structure

```
gacha_record/
├── launcher.sh              ← Run this to start!
├── setup.sh                 ← Run once for setup
├── README.md                ← Full documentation
├── requirements.txt         ← Python dependencies
├── backend/
│   ├── app.py              ← FastAPI server
│   ├── models.py           ← Data models
│   ├── ocr/                ← OCR logic
│   └── utils/              ← Utilities
├── frontend/
│   ├── index.html          ← Web interface
│   ├── app.js              ← Frontend logic
│   └── styles.css          ← Styling
└── data/
    └── sample_pulls.json   ← Example data
```

## Common Issues

**Q: "Python not found" error?**
A: Install Python 3.12+ from https://www.python.org/downloads/

**Q: Port 5173 is already in use?**
A: Kill the process using that port or modify `launcher.sh`

**Q: OCR not extracting anything?**
A: Make sure your screenshots show:
- Clear, readable character/item names
- Timestamps in format: YYYY-MM-DD HH:MM:SS
- High resolution (1080p+ recommended)

**Q: Dependencies not installing?**
A: Try:
```bash
rm -rf venv
./setup.sh
./launcher.sh
```

## Stopping the Server

Press **Ctrl+C** in the terminal running `launcher.sh`

## Tips

💡 **Batch uploads**: You can select multiple screenshots at once
💡 **Append mode**: Upload previous JSON to avoid re-uploading old screenshots
💡 **Export often**: Export JSON regularly to backup your data
💡 **New items**: If game adds new characters, they'll show as text until you add images

## Next Steps

1. Read the full [README.md](README.md) for more details
2. Check the [API endpoints](README.md#api-endpoints) section
3. Try importing the sample data: `data/sample_pulls.json`

---

**Happy tracking!** 🎮✨
