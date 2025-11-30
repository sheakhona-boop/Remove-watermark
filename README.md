# 🎬 AI Watermark Remover

**Professional AI-powered video watermark removal tool** - Automatically detect and remove watermarks from videos using advanced computer vision algorithms.

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ Features

- 🤖 **AI-Powered Detection** - Automatic watermark detection using frame differencing
- 🎨 **Advanced Inpainting** - Multiple algorithms (Telea & Navier-Stokes) for quality removal
- 🌐 **Web Interface** - Beautiful, modern UI with drag-and-drop upload
- ⚡ **Real-time Progress** - Live progress tracking and status updates
- 🎵 **Audio Preservation** - Maintains original audio quality
- 🔄 **Background Processing** - Async processing with task queuing
- 📦 **Railway Ready** - One-click deployment to Railway
- 🎯 **No Data Collection** - Privacy-focused, no user tracking

## 🚀 Quick Start

### Local Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd watermark-remover
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python main.py
```

5. **Open in browser**
```
http://localhost:8000
```

### Using Docker (Optional)

```bash
docker build -t watermark-remover .
docker run -p 8000:8000 watermark-remover
```

## 🌐 Railway Deployment

### One-Click Deploy

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new)

### Manual Deployment

1. **Create Railway account** at [railway.app](https://railway.app)

2. **Install Railway CLI**
```bash
npm install -g @railway/cli
```

3. **Login to Railway**
```bash
railway login
```

4. **Initialize project**
```bash
railway init
```

5. **Deploy**
```bash
railway up
```

6. **Add a domain** (in Railway dashboard)
   - Go to your project → Settings → Domains
   - Generate a domain or add custom domain

### Environment Variables

No environment variables required! The app uses smart defaults. Optional variables:

- `PORT` - Server port (Railway sets automatically)
- `MAX_UPLOAD_SIZE` - Max file size in MB (default: 100)
- `MAX_VIDEO_DURATION` - Max duration in seconds (default: 300)
- `DEBUG` - Debug mode (default: False)

## 📖 Usage

### Web Interface

1. Open the web application
2. Drag and drop your video or click to browse
3. Click "Start Processing"
4. Wait for processing to complete
5. Download your watermark-free video

### API Usage

**Upload Video**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@video.mp4"
```

Response:
```json
{
  "task_id": "abc-123-def",
  "message": "Upload successful",
  "filename": "video.mp4"
}
```

**Start Processing**
```bash
curl -X POST http://localhost:8000/api/process/abc-123-def
```

**Check Status**
```bash
curl http://localhost:8000/api/status/abc-123-def
```

Response:
```json
{
  "task_id": "abc-123-def",
  "status": "processing",
  "progress": 45.5,
  "message": "Removing watermark..."
}
```

**Download Result**
```bash
curl -O http://localhost:8000/api/download/abc-123-def
```

## 🏗️ Project Structure

```
watermark-remover/
├── app/
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   └── api.py             # API routes
├── models/
│   ├── __init__.py
│   ├── watermark_detector.py  # Detection algorithms
│   └── watermark_remover.py   # Removal algorithms
├── utils/
│   ├── __init__.py
│   ├── video_processor.py     # Video processing
│   └── file_manager.py        # File management
├── static/
│   ├── index.html         # Web interface
│   ├── css/
│   │   └── style.css      # Styles
│   └── js/
│       └── app.js         # Frontend logic
├── uploads/               # Temporary uploads
├── outputs/               # Processed videos
├── main.py               # FastAPI application
├── requirements.txt      # Python dependencies
├── Procfile             # Railway process file
├── railway.json         # Railway configuration
└── README.md            # This file
```

## 🛠️ Technology Stack

- **Backend:** FastAPI (Python 3.9+)
- **Computer Vision:** OpenCV
- **Video Processing:** MoviePy
- **Frontend:** Vanilla JavaScript, HTML5, CSS3
- **Deployment:** Railway, Docker

## ⚙️ How It Works

1. **Detection Phase**
   - Extracts sample frames from the video
   - Analyzes pixel variance across frames
   - Static patterns (watermarks) have low variance
   - Generates binary mask of watermark location

2. **Removal Phase**
   - Applies inpainting algorithms to each frame
   - Uses Telea and Navier-Stokes methods
   - Blends results for optimal quality
   - Reconstructs video with original audio

3. **Quality Enhancement**
   - Bilateral filtering for smoothing
   - Edge-preserving sharpening
   - Audio synchronization

## 📊 Performance

- **Processing Speed:** ~30-60 fps (depends on hardware)
- **Quality:** Maintains original resolution and bitrate
- **File Size:** Similar to original (±10%)
- **Supported Formats:** MP4, AVI, MOV, MKV, FLV, WMV

## 🔒 Privacy & Legal

- ✅ No data collection or tracking
- ✅ Files automatically deleted after 24 hours
- ✅ Processing happens on your server
- ⚖️ **Legal Notice:** Use only on your own videos or with proper authorization

## 🐛 Troubleshooting

**Issue:** "No watermark detected"
- Solution: Ensure watermark is static (same position in all frames)
- Try videos with more consistent watermarks

**Issue:** Processing fails on Railway
- Solution: Large videos may exceed free tier limits
- Consider upgrading to Railway Pro for more resources

**Issue:** Quality degradation
- Solution: Adjust `INPAINT_RADIUS` in `.env` (lower = better quality, slower)

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## 📝 License

MIT License - feel free to use for personal and commercial projects.

## 🙏 Acknowledgments

- OpenCV for computer vision algorithms
- FastAPI for the excellent web framework
- Railway for easy deployment

## 📧 Support

For issues and questions, please open an issue on GitHub.

---

Made with ❤️ using AI and Computer Vision
