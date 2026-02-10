# AI Chat Desktop Application

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Status: Alpha](https://img.shields.io/badge/status-alpha-red.svg)](https://github.com)

> ⚠️ **ALPHA VERSION** - This application is currently in alpha. While functional, it may contain bugs and requires more testing. Use at your own discretion and please report any issues!

A cross-platform desktop AI chat application powered by Hugging Face Transformers for completely private, local AI inference. Chat with state-of-the-art LLMs, upload documents, and manage conversations—all without sending data to external servers.

## ✨ Features

### Current Features (v1.6-alpha)

#### 🤖 AI Integration
- **Local Inference**: Run AI models completely offline using Hugging Face Transformers
- **No API Keys Required**: Everything runs locally on your machine
- **GPU & CPU Support**: Automatic device detection with manual toggle
- **Streaming Responses**: Real-time token-by-token response generation
- **1000+ Models Available**: Browse and download from Hugging Face's model hub

#### 📥 Model Management
- **Dynamic Model Browser**: Browse 1000+ models from Hugging Face
- **Task-Based Filtering**: Filter models by task type (text-generation, translation, summarization, etc.)
- **One-Click Downloads**: Download models directly from the app
- **Model Details**: View size, parameters, downloads, likes, and tags before downloading
- **Delete Models**: Free up disk space by removing unwanted models
- **Status Indicators**: Green checkmarks show which models are already downloaded

#### 💬 Chat Interface
- **Multiple Conversations**: Create and manage unlimited conversations
- **Conversation History**: All chats saved to local SQLite database
- **Rename Conversations**: Give your chats meaningful names
- **Message Persistence**: Never lose your conversation history

#### 📄 Document Support
- **File Upload**: Upload PDF, Word (docx), and TXT files
- **Document Parsing**: Automatic extraction of text from documents

#### ⚙️ Device Management
- **Device Status Display**: See if you're using GPU or CPU
- **Visual Indicators**: 🟢 Green (GPU active) | 🟡 Yellow (CPU active) | 🔴 Red (GPU unavailable)
- **Easy Toggle**: Switch between CPU and GPU with one click
- **Automatic Detection**: Detects CUDA-capable GPUs automatically

### 📋 What's Coming Next

- [ ] **CI/CD Pipeline**: Automated builds and packaging
- [ ] **Standalone Executables**: PyInstaller packaging for Windows/Linux/macOS
- [ ] **GitHub Releases**: Automated release generation
- [ ] **Code Signing**: Signed binaries for macOS and Windows
- [ ] **Model Quantization Support**: Run larger models with less RAM (GGUF, 8-bit, 4-bit)
- [ ] **Themes**: Dark mode and custom themes
- [ ] **Voice Input/Output**: Speech-to-text and text-to-speech
- [ ] **Multi-language UI**: Internationalization support
- [ ] **Image Generation**: Support for text-to-image models (Stable Diffusion)
- [ ] **More Tests**: Comprehensive test coverage
- [ ] **Performance Monitoring**: Built-in profiling and optimization tools

## 🏗️ Technology Stack

- **GUI Framework**: PyQt6
- **AI Framework**: Hugging Face Transformers + PyTorch
- **Model Source**: Hugging Face Hub
- **Document Parsing**: PyMuPDF (PDF), python-docx (Word)
- **Database**: SQLite (local conversation storage)
- **Device Support**: CUDA (GPU) or CPU

## 📦 Installation

### Prerequisites

1. **Python 3.8+** (Python 3.13+ recommended)
2. **Git** (for cloning the repository)
3. **(Optional) CUDA**: For GPU acceleration

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/ai-chat-app.git
   cd ai-chat-app
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   ./run.sh  # On Windows: python src/main.py
   ```

5. **Download your first model**:
   - Click "📥 Browse Models" in the app
   - Search for "Qwen/Qwen2.5-3B-Instruct" (small, fast, good quality)
   - Click "Download Model"
   - Wait for download to complete
   - Start chatting!

## 🚀 Usage

### Starting a Conversation

1. Click "+ New Conversation" in the left sidebar
2. Select a downloaded model from the dropdown
3. Type your message and press Send
4. Watch the AI respond in real-time!

### Uploading Documents

1. Click "Upload File" button
2. Select a PDF, Word, or TXT file
3. The file appears as a badge above the input
4. Type your question about the document
5. The AI will use the document content in its response

### Managing Models

1. Click "📥 Browse Models"
2. Use the Task dropdown to filter models by type
3. Search for specific models
4. Click on a model to see details (size, parameters, downloads)
5. Click "Download Model" to add it to your collection
6. Downloaded models show with a ✓ green checkmark

### Switching Devices

1. Look at the top-right corner for device status
2. 🟢 = GPU active, 🟡 = CPU active
3. Click "Switch to GPU/CPU" to change devices
4. Confirm the switch in the dialog
5. The model will be reloaded on the new device

## 📂 Project Structure

```
ai-chat-app/
├── src/                          # Application source code
│   ├── main.py                   # Application entry point
│   ├── gui/
│   │   ├── main_window.py        # Main application window
│   │   └── model_browser.py      # Model browser dialog
│   ├── database/
│   │   └── db_manager.py         # SQLite conversation storage
│   ├── models/
│   │   └── huggingface_service.py # HF Transformers integration
│   └── parsers/
│       └── document_parser.py    # PDF/Word/TXT parsers
├── tests/                        # Test files
│   ├── test_setup.py             # Dependency verification
│   └── test_components.py        # Component tests
├── scripts/                      # Build & packaging
│   ├── build.sh                  # Linux/macOS build script
│   ├── build.bat                 # Windows build script
│   └── ai-chat.spec              # PyInstaller config
├── docs/                         # Documentation
│   └── CHANGELOG.md              # Version history
├── requirements.txt              # Python dependencies
├── requirements-dev.txt          # Development dependencies
├── run.sh                        # Linux/macOS launcher
└── README.md                     # This file
```

## 🔒 Privacy & Security

- **No API Keys**: All inference happens locally
- **No Data Collection**: Your conversations never leave your machine
- **No Internet Required**: After downloading models, works completely offline
- **Local Database**: All data stored in local SQLite database
- **Open Source**: Full transparency—review the code yourself

## 🐛 Known Issues (Alpha)

- [ ] Model downloads don't show detailed progress (only status messages)
- [ ] Very large models (70B+) may cause memory issues on systems with limited RAM
- [ ] First inference is slow due to model loading
- [ ] No model unloading between chats (keeps last model in memory)
- [ ] Device switching requires model reload

## 🤝 Contributing

This is an alpha project and contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 Development Roadmap

### Phase 1: Stability (Current - Alpha)
- [x] Core functionality complete
- [ ] Bug fixes and stability improvements
- [ ] More comprehensive testing
- [ ] User feedback collection

### Phase 2: Packaging
- [ ] PyInstaller integration
- [ ] Automated build pipeline
- [ ] GitHub Actions CI/CD
- [ ] Signed executables

### Phase 3: Features
- [ ] Advanced model management (quantization, pruning)
- [ ] Export/import conversations
- [ ] Themes and customization
- [ ] Performance optimizations

### Phase 4: Expansion
- [ ] Multi-modal support (images, audio)
- [ ] Plugin architecture
- [ ] Cloud sync (optional)

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Hugging Face](https://huggingface.co/) for the amazing model hub and transformers library
- [PyQt](https://www.riverbankcomputing.com/software/pyqt/) for the GUI framework
- [PyTorch](https://pytorch.org/) for the deep learning framework
- All the open-source model creators who make their work freely available

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ai-chat-app/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/ai-chat-app/discussions)
- **Email**: moez@rjiba.de 

## ⚠️ Disclaimer

This is alpha software. While it works well for some use cases, it may contain bugs or unexpected behavior. The AI models downloaded are provided by third parties on Hugging Face. Please review model licenses and ensure you comply with them. AI-generated responses may be inaccurate, biased, or inappropriate. Use at your own discretion.

---

**Made with ❤️ by Moez Rjiba 

*Star ⭐ this repo if you find it useful!*
