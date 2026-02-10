# Changelog

## Version 1.6-alpha - Hugging Face Migration

### Changed
- **Migrated from Ollama to Hugging Face Transformers** for local AI inference
  - Models downloaded directly from Hugging Face Hub
  - Supports GPU/CPU detection and switching
  - Streaming responses with TextIteratorStreamer

### Added
- **Device Selector**: Toggle between CPU and GPU with visual status indicators
- **Downloaded Models Section**: Separate container showing installed models with count
- **Green Checkmarks**: Downloaded models marked with ✓ in the available models list
- **Dynamic Task Filter**: Task types fetched from Hugging Face API (pipeline_tag field)
- **Model Delete**: Remove downloaded models to free disk space

### Technical Details
- New `HuggingFaceService` replaces `OllamaService`
- Uses `AutoTokenizer` and `AutoModelForCausalLM` for model loading
- Models cached in `~/.cache/huggingface/hub/`
- Dynamic task discovery from top HF models

---

## Version 1.5 - Model Sizes & Delete

### Added
- **Real Model Sizes**: Displays actual model sizes
- **Delete Models**: Remove installed models directly from the app

### Changed
- Model browser shows model name with size
- Download button hides when model is installed
- Delete button only shows for installed models

---

## Version 1.4 - Dynamic Model Library

### Changed
- **Dynamic Model Fetching**: Models fetched from API instead of hard-coded list

### Added
- **Search/Filter**: Search box to find models quickly
- **Custom Model Entry**: Download any model by name

---

## Version 1.3 - Model Browser & Packaging

### Added
- **Model Browser Dialog**: Browse and download models directly from the app
- **App Packaging Support**: PyInstaller configuration for Windows, Linux, macOS

---

## Version 1.2 - UI Improvements

### Added
- **Rename Conversation**: Rename conversations from the sidebar

### Changed
- **Message Spacing**: Better readability with increased spacing
- **Default Conversation Title**: Changed to "Untitled"

---

## Version 1.1 - Attachment Badge System

### Fixed
- File upload UI improvement: files no longer dump content into message input

### Added
- **Attachment Badge System**: Clean visual badges for attached files

### Changed
- **File Upload Behavior**: Files added to attachment list instead of input box

---

## Version 1.0 - Initial Release

### Features
- PyQt6 cross-platform GUI
- AI integration with streaming
- Document parsing (PDF, Word, TXT)
- SQLite conversation storage
- Model selection
- Conversation management
