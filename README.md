# 🎮 Gacha Record - macOS Edition

A unified web-based gacha pull tracker for Nihility Twelve Echoes. Combines screenshot preprocessing with real-time statistics visualization in a single, easy-to-use interface.

**Features:**
- 📸 AI-powered screenshot recognition (RapidOCR)
- 📊 Real-time statistics and visualization
- 🎯 Three pool types: Limited, Standard, Arc/Weapons
- 💾 Portable JSON export for backup and sharing
- 🖼️ Smart image fallback system for new game items
- 🚀 macOS native launcher (no terminal commands needed)

## Requirements

- macOS 10.13+
- Python 3.12 or later ([Download](https://www.python.org/downloads/))
- 500 MB free disk space

## Quick Start

### macOS / Linux

#### 1. First Time Setup

```bash
cd gacha_record
chmod +x launcher.sh setup.sh
./setup.sh
```

#### 2. Start the Server

```bash
./launcher.sh
```

### Windows

#### 1. First Time Setup

Double-click `setup.bat` or run in Command Prompt:

```cmd
setup.bat
```

#### 2. Start the Server

Double-click `launcher.bat` or run in Command Prompt:

```cmd
launcher.bat
```

The browser will open at `http://127.0.0.1:5173`

### 3. Use the App

**Tab 1: Upload & Process**
1. Select pool type (Limited/Standard/Arc)
2. Upload gacha screenshots
3. (Optional) Append previous JSON for historical data
4. Click "开始处理" to extract pull data
5. Click "导出 JSON" to download results

**Tab 2: Statistics**
1. Click "导入 manifest.json" to import the exported JSON
2. View comprehensive stats and charts
3. Browse item rankings with images or text fallback

## Project Structure

```
gacha_record/
├── backend/
│   ├── app.py                 # FastAPI main application
│   ├── models.py              # Data models (PullRecord, PoolData)
│   ├── ocr/
│   │   └── extractor.py       # OCR extraction logic
│   └── utils/
│       └── data_manager.py    # Data serialization and merging
├── frontend/
│   ├── index.html             # Single page with 2 tabs
│   ├── styles.css             # Responsive styling
│   ├── app.js                 # Tab logic, API calls, visualization
│   └── assets/
│       └── images/            # Optional character/weapon images
├── launcher.sh                # macOS startup script (executable)
├── setup.sh                   # One-time setup script
├── requirements.txt           # Python dependencies
├── .gitignore
└── README.md
```

## How It Works

### Backend Architecture

```
Screenshot Upload
       ↓
OCR Text Extraction (RapidOCR)
       ↓
Parse pull records (timestamp, name, rarity)
       ↓
Merge with existing data (avoid duplicates)
       ↓
Export as JSON
```

### Frontend Features

**Tab 1: Upload**
- Batch screenshot upload
- Real-time OCR processing
- Append to historical JSON
- One-click export

**Tab 2: Stats**
- Import JSON from Tab 1
- Statistics by pool type
- Rarity distribution charts
- Item rankings with fallback images
- Detailed pull history table

### Smart Image System

All items display in consistent 120px × 120px boxes:
- ✅ Image available → shows scaled image
- ❌ Image missing → shows colored placeholder with item name
- No layout breaking or inconsistent sizes

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/upload` | POST | Process screenshots and extract pull data |
| `/api/append-json` | POST | Merge with existing JSON records |
| `/api/export` | GET | Export all session data as JSON |
| `/api/session-status` | GET | Check current session status |
| `/api/clear-session` | POST | Clear session data |
| `/api/health` | GET | Health check |

## Adding New Characters/Weapons

### Method 1: Automatic (Recommended)
- OCR automatically extracts any new item names
- Items show as text placeholders until you add images
- No database updates needed

### Method 2: Adding Images (Optional)
1. Place character images in: `frontend/assets/images/characters/`
2. Place weapon images in: `frontend/assets/images/weapons/`
3. App automatically displays images when found

Image naming convention: `{item_name}.png` or `.jpg`

## Troubleshooting

### Python not found
```bash
# Check if Python 3.12 is installed
python3 --version

# Install from https://www.python.org/downloads/
```

### Port 5173 already in use
- Close other applications using port 5173
- Or modify the port in `launcher.sh`

### OCR not working
- Ensure all image files are valid (PNG, JPG, BMP)
- Check that screenshots contain clear text
- Try different screenshot focus areas

### Dependency issues
```bash
# Reinstall dependencies
rm -rf venv
./setup.sh
./launcher.sh
```

## Development

### Local Development Mode

Modify `backend/app.py` to enable debug mode:
```python
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=5173, reload=True)
```

### Testing OCR

```python
from backend.ocr.extractor import GachaOCR

ocr = GachaOCR()
texts = ocr.extract_text("path/to/screenshot.png")
print(texts)
```

## Data Format

Export JSON structure:
```json
{
  "limited": {
    "pool_type": "limited",
    "total_pulls": 150,
    "records": [
      {
        "timestamp": "2024-01-15 10:30:00",
        "name": "Character Name",
        "rarity": "gold",
        "item_type": "character",
        "pool_type": "limited"
      },
      ...
    ]
  },
  "standard": { ... },
  "arc": { ... }
}
```

## Tech Stack

- **Backend**: FastAPI, Python 3.12, RapidOCR
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Image Processing**: OpenCV, PIL
- **Server**: Uvicorn

## Performance

- **Typical screenshot processing**: < 5 seconds
- **Batch processing (10 images)**: 30-60 seconds
- **Stats rendering**: Instant (< 500ms)

## Known Limitations

- Batch size recommended: < 50 images per session
- OCR accuracy depends on screenshot clarity
- Character name recognition best at high resolution (1080p+)

## Contributing

Found a bug or have a feature request? Create an issue or submit a PR!

## License

MIT License - Feel free to use and modify

## Changelog

### v1.0.0 (2024-01-15)
- Initial macOS release
- Unified single-page interface
- Two-tab system (Upload & Stats)
- Smart image fallback system
- FastAPI backend with async support
- Full OCR-based extraction

---

**Questions?** Check the [Issues](https://github.com/your-repo/issues) page or create a new one.

**Made with ❤️ for Nihility Twelve Echoes players**
