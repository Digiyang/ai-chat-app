"""
Model Browser Dialog - Browse and download Hugging Face models
"""

from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QLabel,
    QTextEdit,
    QProgressBar,
    QMessageBox,
    QWidget,
    QLineEdit,
    QFrame,
    QComboBox,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
import sys
from pathlib import Path
import requests
from models.huggingface_service import HuggingFaceService

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))


class ModelDownloadWorker(QThread):
    """Worker thread for downloading models"""

    progress = pyqtSignal(str, int)  # status message, percentage
    finished = pyqtSignal(bool, str)  # success, message

    def __init__(self, hf_service, model_name):
        super().__init__()
        self.hf_service = hf_service
        self.model_name = model_name
        self._is_running = True

    def run(self):
        """Download the model"""
        try:
            self.progress.emit("Starting download from Hugging Face...", 0)

            for progress_data in self.hf_service.download_model(self.model_name):
                if not self._is_running:
                    self.finished.emit(False, "Download cancelled")
                    return

                if "error" in progress_data:
                    self.finished.emit(False, f"Error: {progress_data['error']}")
                    return

                # Extract progress info
                status = progress_data.get("status", "")
                completed = progress_data.get("completed", 0)
                total = progress_data.get("total", 0)

                if total > 0:
                    percentage = int((completed / total) * 100)
                    self.progress.emit(status, percentage)
                else:
                    self.progress.emit(status, -1)

            self.finished.emit(True, f"Successfully downloaded {self.model_name}")

        except Exception as e:
            self.finished.emit(False, f"Error downloading model: {str(e)}")

    def stop(self):
        """Stop the download"""
        self._is_running = False


class ModelBrowserDialog(QDialog):
    """Dialog for browsing and downloading Hugging Face models"""

    # Hugging Face API endpoint
    HF_API_URL = "https://huggingface.co/api/models"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Model Browser - Download AI Models from Hugging Face")
        self.resize(900, 700)

        self.hf_service = HuggingFaceService()
        self.download_worker = None
        self.installed_models = []
        self.available_models = []
        self.available_tasks = []

        self._setup_ui()
        self._load_installed_models()
        self._fetch_available_tasks()
        self._fetch_available_models()

    def _setup_ui(self):
        """Setup the user interface"""
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("Browse and Download AI Models from Hugging Face")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        # Subtitle
        subtitle = QLabel("Popular text-generation models sorted by downloads")
        subtitle.setStyleSheet("color: #666;")
        layout.addWidget(subtitle)

        # Main content area
        content_layout = QHBoxLayout()

        # Left: Model list
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Installed Models Section
        installed_label = QLabel("📥 Downloaded Models:")
        installed_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        installed_label.setStyleSheet("color: #4CAF50;")
        left_layout.addWidget(installed_label)

        self.installed_model_list = QListWidget()
        self.installed_model_list.setMaximumHeight(150)
        self.installed_model_list.currentRowChanged.connect(
            self._on_installed_model_selected
        )
        left_layout.addWidget(self.installed_model_list)

        self.installed_count_label = QLabel("No models downloaded yet")
        self.installed_count_label.setStyleSheet(
            "color: #666; font-style: italic; font-size: 10px;"
        )
        left_layout.addWidget(self.installed_count_label)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        left_layout.addWidget(separator)

        # Available Models Section
        models_label = QLabel("🌐 Available Models from Hugging Face:")
        models_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        left_layout.addWidget(models_label)

        # Task filter
        task_filter_layout = QHBoxLayout()
        task_filter_label = QLabel("Task:")
        task_filter_layout.addWidget(task_filter_label)

        self.task_combo = QComboBox()
        self.task_combo.addItem("Loading tasks...")
        self.task_combo.setEnabled(False)
        self.task_combo.currentTextChanged.connect(self._on_task_changed)
        task_filter_layout.addWidget(self.task_combo)
        task_filter_layout.addStretch()

        left_layout.addLayout(task_filter_layout)

        # Search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText(
            "Search models... (e.g., llama, code, vision)"
        )
        self.search_box.textChanged.connect(self._filter_models)
        left_layout.addWidget(self.search_box)

        # Custom model input
        custom_layout = QHBoxLayout()
        self.custom_model_input = QLineEdit()
        self.custom_model_input.setPlaceholderText(
            "Or enter Hugging Face model ID (e.g., meta-llama/Llama-3.2-1B)"
        )
        custom_layout.addWidget(self.custom_model_input)

        custom_download_btn = QPushButton("Download")
        custom_download_btn.clicked.connect(self._download_custom_model)
        custom_download_btn.setMaximumWidth(100)
        custom_layout.addWidget(custom_download_btn)

        left_layout.addLayout(custom_layout)

        self.model_list = QListWidget()
        self.model_list.currentRowChanged.connect(self._on_model_selected)
        left_layout.addWidget(self.model_list)

        self.status_label = QLabel("Loading models from Hugging Face...")
        self.status_label.setStyleSheet("color: #666; font-style: italic;")
        left_layout.addWidget(self.status_label)

        content_layout.addWidget(left_panel, 1)

        # Right: Model details
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        details_label = QLabel("Model Details:")
        details_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        right_layout.addWidget(details_label)

        self.model_name_label = QLabel("Select a model")
        self.model_name_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        right_layout.addWidget(self.model_name_label)

        self.model_size_label = QLabel("")
        right_layout.addWidget(self.model_size_label)

        self.model_status_label = QLabel("")
        self.model_status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        right_layout.addWidget(self.model_status_label)

        self.model_desc = QTextEdit()
        self.model_desc.setReadOnly(True)
        self.model_desc.setMaximumHeight(150)
        right_layout.addWidget(self.model_desc)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        right_layout.addWidget(self.progress_bar)

        self.progress_label = QLabel("")
        self.progress_label.setVisible(False)
        right_layout.addWidget(self.progress_label)

        # Download button
        self.download_btn = QPushButton("Download Model")
        self.download_btn.clicked.connect(self._download_model)
        self.download_btn.setEnabled(False)
        self.download_btn.setMinimumHeight(40)
        right_layout.addWidget(self.download_btn)

        # Delete button
        self.delete_btn = QPushButton("Delete Model")
        self.delete_btn.clicked.connect(self._delete_model)
        self.delete_btn.setEnabled(False)
        self.delete_btn.setMinimumHeight(40)
        self.delete_btn.setStyleSheet("background-color: #f44336; color: white;")
        self.delete_btn.setVisible(False)  # Hidden by default
        right_layout.addWidget(self.delete_btn)

        right_layout.addStretch()

        content_layout.addWidget(right_panel, 1)

        layout.addLayout(content_layout)

        # Bottom buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        refresh_btn = QPushButton("Refresh Installed Models")
        refresh_btn.clicked.connect(self._load_installed_models)
        button_layout.addWidget(refresh_btn)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)

        layout.addLayout(button_layout)

        # Populate model list
        self._populate_model_list()

    def _format_size(self, size_bytes):
        """Convert bytes to human-readable format"""
        if not size_bytes or size_bytes == 0:
            return "Unknown"

        # Convert to appropriate unit
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"

    def _fetch_model_size(self, model, item):
        """Fetch the size of a model from HF API"""
        try:
            model_id = model["name"]
            url = f"https://huggingface.co/api/models/{model_id}"

            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                model_details = response.json()

                # Get size from usedStorage field
                size_bytes = model_details.get("usedStorage", 0)

                if size_bytes > 0:
                    # Cache the size in the model dict
                    model["size_bytes"] = size_bytes
                    item.setData(Qt.ItemDataRole.UserRole, model)

                    # Update the UI
                    size_str = self._format_size(size_bytes)
                    self.model_size_label.setText(f"Size: {size_str}")

                    # Also get parameter count if available
                    if "safetensors" in model_details:
                        params = model_details["safetensors"].get("total", 0)
                        if params > 0:
                            # Convert to billions/millions
                            if params >= 1_000_000_000:
                                params_str = f"{params / 1_000_000_000:.1f}B"
                            elif params >= 1_000_000:
                                params_str = f"{params / 1_000_000:.0f}M"
                            else:
                                params_str = f"{params:,}"

                            self.model_size_label.setText(
                                f"Size: {size_str} ({params_str} parameters)"
                            )
                else:
                    self.model_size_label.setText("Size: Unknown")
            else:
                self.model_size_label.setText(
                    f"Size: Could not fetch (HTTP {response.status_code})"
                )

        except Exception as e:
            self.model_size_label.setText(f"Size: Error fetching ({str(e)})")
            print(f"Error fetching model size for {model['name']}: {e}")

    def _fetch_available_tasks(self):
        """Fetch available tasks from Hugging Face by sampling models"""
        try:
            self.status_label.setText("Discovering available tasks...")

            # Fetch a diverse sample of models to discover tasks
            params = {
                "sort": "downloads",
                "direction": -1,
            }

            response = requests.get(self.HF_API_URL, params=params, timeout=15)

            if response.status_code == 200:
                models = response.json()

                # Extract unique pipeline_tag values
                tasks_set = set()
                for model in models:
                    pipeline_tag = model.get("pipeline_tag", "")
                    if pipeline_tag:
                        tasks_set.add(pipeline_tag)

                # Sort tasks alphabetically
                self.available_tasks = sorted(list(tasks_set))

                # Populate the dropdown
                self.task_combo.blockSignals(True)
                self.task_combo.clear()

                # Add tasks to dropdown
                for task in self.available_tasks:
                    self.task_combo.addItem(task)

                # Set default to text-generation if available
                if "text-generation" in self.available_tasks:
                    index = self.available_tasks.index("text-generation")
                    self.task_combo.setCurrentIndex(index)

                self.task_combo.setEnabled(True)
                self.task_combo.blockSignals(False)

                self.status_label.setText(
                    f"Found {len(self.available_tasks)} task types"
                )

            else:
                raise Exception(f"HF API returned {response.status_code}")

        except Exception as e:
            print(f"Failed to fetch tasks: {e}")
            # Fallback to text-generation
            self.task_combo.clear()
            self.task_combo.addItem("text-generation")
            self.task_combo.setEnabled(True)
            self.available_tasks = ["text-generation"]
            self.status_label.setText("Using default task: text-generation")

    def _fetch_available_models(self, task=None):
        """Fetch available models from Hugging Face"""
        if task is None:
            task = self.task_combo.currentText()

        self.status_label.setText(f"Loading {task} models from Hugging Face...")
        self.available_models = []

        try:
            # Fetch from Hugging Face API
            params = {
                "filter": task,  # Filter by task
                "sort": "downloads",  # Most popular first
                "direction": -1,  # Descending
            }

            response = requests.get(self.HF_API_URL, params=params, timeout=15)

            if response.status_code == 200:
                hf_models = response.json()

                # Process Hugging Face models
                for model in hf_models:
                    model_id = model.get("id", "")  # e.g., "meta-llama/Llama-2-7b-hf"

                    # Skip if no id
                    if not model_id:
                        continue

                    # Extract model name for display
                    model_name = (
                        model_id.split("/")[-1] if "/" in model_id else model_id
                    )

                    # Get metadata
                    likes = model.get("likes", 0)
                    downloads = model.get("downloads", 0)
                    tags = model.get("tags", [])
                    created_at = model.get("createdAt", "")
                    pipeline_tag = model.get("pipeline_tag", "")
                    library_name = model.get("library_name", "")

                    # Format creation date
                    created_date = ""
                    if created_at:
                        try:
                            from datetime import datetime

                            dt = datetime.fromisoformat(
                                created_at.replace("Z", "+00:00")
                            )
                            created_date = dt.strftime("%B %Y")
                        except Exception as e:
                            print(f"Error parsing date for model {model_id}: {e}")
                            created_date = created_at[:10]  # Just the date part

                    # Build description from metadata
                    description_parts = []
                    description_parts.append(f"📦 Model: {model_id}")
                    if pipeline_tag:
                        description_parts.append(f"🔧 Task: {pipeline_tag}")
                    if library_name:
                        description_parts.append(f"📚 Library: {library_name}")
                    if created_date:
                        description_parts.append(f"📅 Created: {created_date}")

                    description = "\n".join(description_parts)

                    # Extract useful tags (skip technical ones)
                    useful_tags = []
                    skip_prefixes = [
                        "arxiv:",
                        "base_model:",
                        "license:",
                        "endpoints_",
                        "region:",
                        "deploy:",
                    ]
                    for tag in tags[:15]:  # Limit to 15 tags
                        if not any(tag.startswith(prefix) for prefix in skip_prefixes):
                            if tag not in ["transformers", "safetensors", pipeline_tag]:
                                useful_tags.append(tag)

                    model_info = {
                        "name": model_id,  # Use full HF model ID
                        "display_name": model_name,
                        "size": "N/A",  # Size not directly available
                        "description": description,
                        "likes": likes,
                        "downloads": downloads,
                        "tags": useful_tags,
                        "created_at": created_date,
                        "pipeline_tag": pipeline_tag,
                        "library_name": library_name,
                        "source": "huggingface",
                    }

                    self.available_models.append(model_info)

                self.status_label.setText(
                    f"Loaded {len(self.available_models)} {task} models from Hugging Face"
                )

            else:
                raise Exception(f"HF API returned {response.status_code}")

        except Exception as e:
            # If HF fails, show error
            print(f"Failed to fetch from Hugging Face: {e}")
            self.status_label.setText(
                f"⚠️ Failed to load models from Hugging Face: {str(e)}"
            )
            QMessageBox.warning(
                self,
                "API Error",
                f"Could not load models from Hugging Face.\n\n{str(e)}\n\nPlease check your internet connection.",
            )

        # Populate the list
        self._populate_model_list()

    def _populate_model_list(self, filter_text=""):
        """Populate the model list with optional filtering"""
        self.model_list.clear()

        for model in self.available_models:
            model_name = model.get("display_name") or model.get("name", "")

            # Apply filter if provided
            if filter_text:
                search_text = filter_text.lower()
                # Search in name, description, and tags
                search_fields = [
                    model_name.lower(),
                    model.get("name", "").lower(),
                    model.get("description", "").lower(),
                    " ".join(model.get("tags", [])).lower(),
                ]
                if not any(search_text in field for field in search_fields):
                    continue

            # Display format: model name with download count
            downloads = model.get("downloads", 0)
            if downloads >= 1_000_000:
                downloads_str = f"{downloads / 1_000_000:.1f}M"
            elif downloads >= 1_000:
                downloads_str = f"{downloads / 1_000:.0f}K"
            else:
                downloads_str = str(downloads)

            # Check if model is already downloaded
            is_installed = model.get("name", "") in self.installed_models

            if is_installed:
                display_text = f"✓ {model_name} • {downloads_str} downloads"
            else:
                display_text = f"{model_name} • {downloads_str} downloads"

            item = QListWidgetItem(display_text)
            item.setData(Qt.ItemDataRole.UserRole, model)

            # Style installed models with green color
            if is_installed:
                item.setForeground(Qt.GlobalColor.darkGreen)

            self.model_list.addItem(item)

        # Update count
        if filter_text:
            self.status_label.setText(
                f"Found {self.model_list.count()} models matching '{filter_text}'"
            )
        else:
            self.status_label.setText(f"{self.model_list.count()} models available")

    def _filter_models(self, text):
        """Filter models based on search text"""
        self._populate_model_list(text)

    def _on_task_changed(self, task):
        """Handle task filter change"""
        # Clear search box
        self.search_box.clear()

        # Fetch models for new task
        self._fetch_available_models(task)

    def _download_custom_model(self):
        """Download a custom model entered by user"""
        custom_name = self.custom_model_input.text().strip()

        if not custom_name:
            QMessageBox.warning(
                self, "No Model Name", "Please enter a Hugging Face model ID."
            )
            return

        reply = QMessageBox.question(
            self,
            "Download Custom Model",
            f"Download model: {custom_name}?\n\n"
            f"Note: This will attempt to download the model.\n"
            f"Make sure the model ID is correct.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self._start_download(custom_name)
            self.custom_model_input.clear()

    def _load_installed_models(self):
        """Load list of installed models"""
        self.installed_models = self.hf_service.get_available_models()
        self._populate_installed_models_list()

    def _populate_installed_models_list(self):
        """Populate the installed models list"""
        self.installed_model_list.clear()

        if not self.installed_models:
            self.installed_count_label.setText("No models downloaded yet")
            return

        for model_name in self.installed_models:
            # Display model name
            display_name = (
                model_name.split("/")[-1] if "/" in model_name else model_name
            )
            item = QListWidgetItem(f"✓ {display_name}")
            item.setData(Qt.ItemDataRole.UserRole, model_name)
            item.setToolTip(model_name)  # Show full name on hover
            self.installed_model_list.addItem(item)

        count = len(self.installed_models)
        self.installed_count_label.setText(
            f"{count} model{'s' if count != 1 else ''} downloaded"
        )

    def _on_installed_model_selected(self, row):
        """Handle selection of an installed model"""
        if row < 0:
            return

        # Block signals to prevent recursion, then deselect the other list
        self.model_list.blockSignals(True)
        self.model_list.setCurrentRow(-1)
        self.model_list.blockSignals(False)

        item = self.installed_model_list.item(row)
        model_name = item.data(Qt.ItemDataRole.UserRole)

        # Display model name
        self.model_name_label.setText(model_name)

        # Show installed status
        self.model_status_label.setText("✓ Downloaded")
        self.model_status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")

        # Build description
        desc_parts = []
        desc_parts.append(f"📦 Model: {model_name}")
        desc_parts.append("")
        desc_parts.append("This model is already downloaded and ready to use.")
        desc_parts.append("")
        desc_parts.append("📁 Cached at: ~/.cache/huggingface/hub/")
        desc_parts.append("")
        desc_parts.append(
            f"🔗 View on Hugging Face: https://huggingface.co/{model_name}"
        )

        self.model_desc.setText("\n".join(desc_parts))

        # Size info
        self.model_size_label.setText("Size: Calculating...")

        # Fetch size if not cached
        self._fetch_installed_model_size(model_name)

        # Show delete button, hide download button
        self.download_btn.setVisible(False)
        self.delete_btn.setVisible(True)
        self.delete_btn.setEnabled(True)
        self.delete_btn.setText(f"Delete {model_name}")

    def _fetch_installed_model_size(self, model_name):
        """Fetch size of an installed model"""
        try:
            # Try to get size from HF API
            url = f"https://huggingface.co/api/models/{model_name}"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                model_details = response.json()
                size_bytes = model_details.get("usedStorage", 0)

                if size_bytes > 0:
                    size_str = self._format_size(size_bytes)

                    # Get parameters if available
                    if "safetensors" in model_details:
                        params = model_details["safetensors"].get("total", 0)
                        if params > 0:
                            if params >= 1_000_000_000:
                                params_str = f"{params / 1_000_000_000:.1f}B"
                            elif params >= 1_000_000:
                                params_str = f"{params / 1_000_000:.0f}M"
                            else:
                                params_str = f"{params:,}"

                            self.model_size_label.setText(
                                f"Size: {size_str} ({params_str} parameters)"
                            )
                        else:
                            self.model_size_label.setText(f"Size: {size_str}")
                    else:
                        self.model_size_label.setText(f"Size: {size_str}")
                else:
                    self.model_size_label.setText("Size: Unknown")
            else:
                self.model_size_label.setText("Size: Could not fetch")

        except Exception as e:
            self.model_size_label.setText("Size: Error fetching")
            print(f"Error fetching size for {model_name}: {e}")

    def _on_model_selected(self, row):
        """Handle model selection"""
        if row < 0:
            return

        # Block signals to prevent recursion, then deselect the other list
        self.installed_model_list.blockSignals(True)
        self.installed_model_list.setCurrentRow(-1)
        self.installed_model_list.blockSignals(False)

        item = self.model_list.item(row)
        model = item.data(Qt.ItemDataRole.UserRole)

        # Display model name
        self.model_name_label.setText(model["name"])

        # Build detailed description with metadata
        desc_parts = []

        # Basic info
        desc_parts.append(model.get("description", "No description available"))
        desc_parts.append("")  # Empty line

        # Statistics
        desc_parts.append("📊 Statistics:")
        downloads = model.get("downloads", 0)
        desc_parts.append(f"   ⬇️  Downloads: {downloads:,}")
        likes = model.get("likes", 0)
        desc_parts.append(f"   ❤️  Likes: {likes:,}")

        if model.get("created_at"):
            desc_parts.append(f"   📅 Created: {model['created_at']}")

        desc_parts.append("")  # Empty line

        # Tags
        tags = model.get("tags", [])
        if tags:
            desc_parts.append("🏷️  Tags:")
            # Display tags in a readable format
            tag_line = "   " + ", ".join(tags[:10])  # Show first 10 tags
            if len(tags) > 10:
                tag_line += f" (+{len(tags) - 10} more)"
            desc_parts.append(tag_line)

        desc_parts.append("")  # Empty line
        desc_parts.append(
            f"🔗 View on Hugging Face: https://huggingface.co/{model['name']}"
        )

        self.model_desc.setText("\n".join(desc_parts))

        # Fetch model size (if not already cached)
        if "size_bytes" not in model:
            self.model_size_label.setText("Size: Fetching...")
            self._fetch_model_size(model, item)
        else:
            size_str = self._format_size(model["size_bytes"])
            self.model_size_label.setText(f"Size: {size_str}")

        # Check if already installed
        is_installed = model["name"] in self.installed_models

        if is_installed:
            self.model_status_label.setText("✓ Already Installed")
            self.model_status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            self.download_btn.setVisible(False)
            self.delete_btn.setVisible(True)
            self.delete_btn.setEnabled(True)
            self.delete_btn.setText(f"Delete {model['name']}")
        else:
            self.model_status_label.setText("Not Installed")
            self.model_status_label.setStyleSheet("color: #FF9800; font-weight: bold;")
            self.download_btn.setVisible(True)
            self.download_btn.setText(f"Download {model['name']}")
            self.download_btn.setEnabled(True)
            self.delete_btn.setVisible(False)

    def _download_model(self):
        """Download the selected model"""
        current_item = self.model_list.currentItem()
        if not current_item:
            return

        model = current_item.data(Qt.ItemDataRole.UserRole)

        # Build download message with size if available
        size_info = ""
        if "size_bytes" in model and model["size_bytes"] > 0:
            size_str = self._format_size(model["size_bytes"])
            size_info = f" ({size_str})"

        message = (
            f"Download {model['name']}{size_info}?\n\n"
            f"This may take several minutes depending on your internet connection."
        )

        reply = QMessageBox.question(
            self,
            "Download Model",
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self._start_download(model["name"])

    def _start_download(self, model_name):
        """Start downloading a model"""
        self.download_btn.setEnabled(False)
        self.download_btn.setText("Downloading...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_label.setVisible(True)
        self.progress_label.setText("Starting download...")

        self.download_worker = ModelDownloadWorker(self.hf_service, model_name)
        self.download_worker.progress.connect(self._on_download_progress)
        self.download_worker.finished.connect(self._on_download_finished)
        self.download_worker.start()

    def _on_download_progress(self, message, percentage):
        """Handle download progress updates"""
        self.progress_label.setText(message)
        if percentage >= 0:
            self.progress_bar.setValue(percentage)
        else:
            self.progress_bar.setMaximum(0)  # Indeterminate

    def _on_download_finished(self, success, message):
        """Handle download completion"""
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)

        if success:
            QMessageBox.information(self, "Success", message)
            self._load_installed_models()
            # Refresh available models list to show green checkmark
            self._populate_model_list()
            self._on_model_selected(self.model_list.currentRow())
        else:
            QMessageBox.critical(self, "Download Failed", message)
            self.download_btn.setEnabled(True)
            self.download_btn.setText("Download Model")

    def _delete_model(self):
        """Delete the selected model"""
        # Check if selection is from installed list or available list
        installed_item = self.installed_model_list.currentItem()
        if installed_item:
            model_name = installed_item.data(Qt.ItemDataRole.UserRole)
        else:
            current_item = self.model_list.currentItem()
            if not current_item:
                return
            model = current_item.data(Qt.ItemDataRole.UserRole)
            model_name = model["name"]

        # Confirm deletion
        reply = QMessageBox.question(
            self,
            "Delete Model",
            f"Are you sure you want to delete {model_name}?\n\n"
            f"This will permanently remove the model from your system.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            # Attempt to delete
            success = self.hf_service.delete_model(model_name)

            if success:
                QMessageBox.information(
                    self, "Success", f"Successfully deleted {model_name}"
                )
                # Refresh installed models list
                self._load_installed_models()
                # Refresh available models list to remove green checkmark
                self._populate_model_list()
                # Update the current model's display
                self._on_model_selected(self.model_list.currentRow())
            else:
                QMessageBox.critical(
                    self,
                    "Delete Failed",
                    f"Failed to delete {model_name}.\n\n"
                    f"The model may not exist or there was an error accessing the cache.",
                )

    def closeEvent(self, event):
        """Handle window close"""
        if self.download_worker and self.download_worker.isRunning():
            reply = QMessageBox.question(
                self,
                "Download in Progress",
                "A download is in progress. Cancel it?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.download_worker.stop()
                self.download_worker.wait()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
