"""
Main window for AI Chat application
"""

from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QPushButton,
    QComboBox,
    QListWidget,
    QSplitter,
    QLabel,
    QFileDialog,
    QMessageBox,
    QListWidgetItem,
    QFrame,
    QInputDialog,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QTextCursor
import sys
from pathlib import Path
from database.db_manager import DatabaseManager
from models.huggingface_service import HuggingFaceService
from parsers.document_parser import DocumentParser
from gui.model_browser import ModelBrowserDialog

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))


class StreamWorker(QThread):
    """Worker thread for streaming responses from Hugging Face"""

    chunk_received = pyqtSignal(str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, hf_service, model, messages):
        super().__init__()
        self.hf_service = hf_service
        self.model = model
        self.messages = messages
        self.full_response = ""

    def run(self):
        """Run the streaming request"""
        try:
            for chunk in self.hf_service.chat(self.model, self.messages, stream=True):
                self.full_response += chunk
                self.chunk_received.emit(chunk)
            self.finished.emit(self.full_response)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Chat - Powered by Hugging Face")
        self.setGeometry(100, 100, 1200, 800)

        # Initialize services
        self.db = DatabaseManager()
        self.hf_service = HuggingFaceService()
        self.current_conversation_id = None
        self.current_messages = []
        self.stream_worker = None
        self.attachments = []  # List of {filename: str, content: str}

        # Setup UI
        self._setup_ui()
        self._load_models()
        self._load_conversations()

    def _setup_ui(self):
        """Setup the user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel - Conversation history
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)

        # Right panel - Chat interface
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)

        # Set initial sizes (30% left, 70% right)
        splitter.setSizes([300, 900])

        main_layout.addWidget(splitter)

    def _create_left_panel(self) -> QWidget:
        """Create left panel with conversation history"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Title
        title = QLabel("Conversations")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)

        # New conversation button
        self.new_conv_btn = QPushButton("+ New Conversation")
        self.new_conv_btn.clicked.connect(self._new_conversation)
        layout.addWidget(self.new_conv_btn)

        # Conversation list
        self.conv_list = QListWidget()
        self.conv_list.itemClicked.connect(self._load_conversation)
        layout.addWidget(self.conv_list)

        # Rename conversation button
        self.rename_conv_btn = QPushButton("Rename Conversation")
        self.rename_conv_btn.clicked.connect(self._rename_conversation)
        layout.addWidget(self.rename_conv_btn)

        # Delete conversation button
        self.delete_conv_btn = QPushButton("Delete Conversation")
        self.delete_conv_btn.clicked.connect(self._delete_conversation)
        layout.addWidget(self.delete_conv_btn)

        return panel

    def _create_right_panel(self) -> QWidget:
        """Create right panel with chat interface"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Top bar with model selection
        top_bar = QHBoxLayout()

        model_label = QLabel("Model:")
        top_bar.addWidget(model_label)

        self.model_combo = QComboBox()
        self.model_combo.setMinimumWidth(200)
        top_bar.addWidget(self.model_combo)

        # Browse models button
        browse_models_btn = QPushButton("📥 Browse Models")
        browse_models_btn.clicked.connect(self._open_model_browser)
        browse_models_btn.setToolTip("Download new models from Hugging Face")
        top_bar.addWidget(browse_models_btn)

        top_bar.addStretch()

        # Device selector
        device_label = QLabel("Device:")
        top_bar.addWidget(device_label)

        self.device_status_label = QLabel()
        self.device_status_label.setMinimumWidth(180)
        self.device_status_label.setMaximumHeight(30)
        self.device_status_label.setStyleSheet(
            "padding: 5px 10px; "
            "font-weight: bold; "
            "border: 1px solid #ccc; "
            "border-radius: 3px;"
        )
        self.device_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(self.device_status_label)

        self.device_toggle_btn = QPushButton()
        self.device_toggle_btn.clicked.connect(self._toggle_device)
        self.device_toggle_btn.setToolTip("Switch between CPU and GPU")
        self.device_toggle_btn.setMinimumWidth(120)
        self.device_toggle_btn.setMaximumWidth(120)
        self.device_toggle_btn.setMaximumHeight(30)
        top_bar.addWidget(self.device_toggle_btn)

        # Update device status
        self._update_device_status()

        layout.addLayout(top_bar)

        # Chat display area
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Arial", 11))
        layout.addWidget(self.chat_display)

        # Attachments area
        self.attachments_container = QWidget()
        self.attachments_layout = QHBoxLayout(self.attachments_container)
        self.attachments_layout.setContentsMargins(5, 5, 5, 5)
        self.attachments_container.setMaximumHeight(50)
        self.attachments_container.hide()  # Hidden by default
        layout.addWidget(self.attachments_container)

        # Input area
        input_layout = QHBoxLayout()

        # File upload button
        self.upload_btn = QPushButton("Upload File")
        self.upload_btn.clicked.connect(self._upload_file)
        input_layout.addWidget(self.upload_btn)

        # Message input
        self.message_input = QTextEdit()
        self.message_input.setMaximumHeight(100)
        self.message_input.setPlaceholderText("Type your message here...")
        self.message_input.setFont(QFont("Arial", 11))
        input_layout.addWidget(self.message_input)

        # Send button
        self.send_btn = QPushButton("Send")
        self.send_btn.clicked.connect(self._send_message)
        self.send_btn.setMinimumWidth(80)
        input_layout.addWidget(self.send_btn)

        layout.addLayout(input_layout)

        return panel

    def _load_models(self):
        """Load available Hugging Face models"""
        models = self.hf_service.get_available_models()

        if not models:
            QMessageBox.warning(
                self,
                "No Models Found",
                "No Hugging Face models found. Please download a model first using:\n\n"
                "📥 Browse Models button",
            )
            self.model_combo.addItem("No models available")
        else:
            self.model_combo.addItems(models)

    def _load_conversations(self):
        """Load conversation history"""
        self.conv_list.clear()
        conversations = self.db.get_all_conversations()

        for conv in conversations:
            item = QListWidgetItem(conv["title"])
            item.setData(Qt.ItemDataRole.UserRole, conv["id"])
            self.conv_list.addItem(item)

    def _new_conversation(self):
        """Create a new conversation"""
        if self.model_combo.currentText() == "No models available":
            QMessageBox.warning(
                self, "No Model", "Please download a model first."
            )
            return

        model = self.model_combo.currentText()
        title = "Untitled"

        self.current_conversation_id = self.db.create_conversation(title, model)
        self.current_messages = []
        self.chat_display.clear()
        self.message_input.clear()
        self.attachments.clear()
        self._update_attachment_badges()

        self._load_conversations()

    def _load_conversation(self, item: QListWidgetItem):
        """Load a conversation"""
        conv_id = item.data(Qt.ItemDataRole.UserRole)
        self.current_conversation_id = conv_id

        # Load messages
        messages = self.db.get_messages(conv_id)
        self.current_messages = [
            {"role": msg["role"], "content": msg["content"]} for msg in messages
        ]

        # Display messages
        self.chat_display.clear()
        for msg in messages:
            self._display_message(msg["role"], msg["content"])

        # Clear any pending attachments
        self.attachments.clear()
        self._update_attachment_badges()

        # Set model
        conv = self.db.get_conversation(conv_id)
        if conv:
            index = self.model_combo.findText(conv["model"])
            if index >= 0:
                self.model_combo.setCurrentIndex(index)

    def _rename_conversation(self):
        """Rename the selected conversation"""
        current_item = self.conv_list.currentItem()
        if not current_item:
            QMessageBox.warning(
                self, "No Selection", "Please select a conversation to rename."
            )
            return

        conv_id = current_item.data(Qt.ItemDataRole.UserRole)
        conv = self.db.get_conversation(conv_id)

        if not conv:
            return

        # Show input dialog with current title
        new_title, ok = QInputDialog.getText(
            self, "Rename Conversation", "Enter new title:", text=conv["title"]
        )

        if ok and new_title.strip():
            # Update in database
            self.db.update_conversation_title(conv_id, new_title.strip())

            # Refresh conversation list
            self._load_conversations()

            QMessageBox.information(
                self, "Success", f"Conversation renamed to: {new_title.strip()}"
            )

    def _delete_conversation(self):
        """Delete the selected conversation"""
        current_item = self.conv_list.currentItem()
        if not current_item:
            QMessageBox.warning(
                self, "No Selection", "Please select a conversation to delete."
            )
            return

        reply = QMessageBox.question(
            self,
            "Delete Conversation",
            "Are you sure you want to delete this conversation?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            conv_id = current_item.data(Qt.ItemDataRole.UserRole)
            self.db.delete_conversation(conv_id)

            if conv_id == self.current_conversation_id:
                self.current_conversation_id = None
                self.current_messages = []
                self.chat_display.clear()

            self._load_conversations()

    def _send_message(self):
        """Send a message"""
        user_message = self.message_input.toPlainText().strip()

        if not user_message and not self.attachments:
            return

        if not self.current_conversation_id:
            self._new_conversation()

        # Disable send button during processing
        self.send_btn.setEnabled(False)
        self.message_input.setEnabled(False)
        self.upload_btn.setEnabled(False)

        # Build complete message with attachments
        complete_message = user_message

        if self.attachments:
            # Add attachment content to message for AI
            attachment_context = "\n\n---\n"
            for attachment in self.attachments:
                attachment_context += f"\n[Attached File: {attachment['filename']}]\n"
                attachment_context += attachment["content"][:10000]  # Limit per file
                if len(attachment["content"]) > 10000:
                    attachment_context += "\n\n... (content truncated for length)"
                attachment_context += "\n---\n"

            complete_message += attachment_context

        # Display message (show user's text + attachment badges in chat)
        display_text = user_message
        if self.attachments:
            display_text += "\n📎 " + ", ".join(
                [a["filename"] for a in self.attachments]
            )

        self._display_message("user", display_text)

        # Save to database (save complete message with attachments)
        self.db.add_message(self.current_conversation_id, "user", complete_message)
        self.current_messages.append({"role": "user", "content": complete_message})

        # Clear input and attachments
        self.message_input.clear()
        self.attachments.clear()
        self._update_attachment_badges()

        # Prepare assistant response placeholder
        self._display_message("assistant", "")

        # Start streaming response
        model = self.model_combo.currentText()
        self.stream_worker = StreamWorker(self.hf_service, model, self.current_messages)
        self.stream_worker.chunk_received.connect(self._on_chunk_received)
        self.stream_worker.finished.connect(self._on_response_finished)
        self.stream_worker.error.connect(self._on_error)
        self.stream_worker.start()

    def _upload_file(self):
        """Upload and parse a document file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Document", "", "Documents (*.pdf *.docx *.doc *.txt)"
        )

        if file_path:
            try:
                # Parse the document
                content = DocumentParser.parse_file(file_path)
                filename = Path(file_path).name

                # Add to attachments list
                self.attachments.append({"filename": filename, "content": content})

                # Update badge display
                self._update_attachment_badges()

                QMessageBox.information(
                    self,
                    "File Attached",
                    f"Attached: {filename}\n"
                    f"Characters: {len(content)}\n\n"
                    f"The file content will be sent with your next message.",
                )

            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to parse file:\n{str(e)}")

    def _update_attachment_badges(self):
        """Update the visual display of attachment badges"""
        # Clear existing badges
        while self.attachments_layout.count():
            item = self.attachments_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Show or hide container
        if self.attachments:
            self.attachments_container.show()

            # Add label
            label = QLabel("Attachments:")
            label.setStyleSheet("font-weight: bold;")
            self.attachments_layout.addWidget(label)

            # Create badge for each attachment
            for idx, attachment in enumerate(self.attachments):
                badge = self._create_attachment_badge(attachment["filename"], idx)
                self.attachments_layout.addWidget(badge)

            self.attachments_layout.addStretch()
        else:
            self.attachments_container.hide()

    def _create_attachment_badge(self, filename: str, index: int) -> QWidget:
        """Create a visual badge for an attachment"""
        badge = QFrame()
        badge.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        badge.setStyleSheet("""
            QFrame {
                background-color: #e3f2fd;
                border: 1px solid #2196f3;
                border-radius: 4px;
                padding: 4px 8px;
            }
        """)

        badge_layout = QHBoxLayout(badge)
        badge_layout.setContentsMargins(4, 2, 4, 2)
        badge_layout.setSpacing(8)

        # Filename label
        name_label = QLabel(filename)
        name_label.setFont(QFont("Arial", 9))
        badge_layout.addWidget(name_label)

        # Remove button
        remove_btn = QPushButton("✕")
        remove_btn.setMaximumSize(QSize(20, 20))
        remove_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #f44336;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #ffebee;
                border-radius: 2px;
            }
        """)
        remove_btn.clicked.connect(lambda: self._remove_attachment(index))
        badge_layout.addWidget(remove_btn)

        return badge

    def _remove_attachment(self, index: int):
        """Remove an attachment"""
        if 0 <= index < len(self.attachments):
            self.attachments.pop(index)
            self._update_attachment_badges()

    def _display_message(self, role: str, content: str):
        """Display a message in the chat"""
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        if role == "user":
            cursor.insertHtml(f"<p><b>You:</b><br>{self._format_text(content)}</p><br>")
        else:
            cursor.insertHtml(
                f"<p><b>Assistant:</b><br>{self._format_text(content)}</p><br>"
            )

        self.chat_display.setTextCursor(cursor)
        self.chat_display.ensureCursorVisible()

    def _format_text(self, text: str) -> str:
        """Format text for HTML display"""
        return text.replace("\n", "<br>").replace(" ", "&nbsp;")

    def _on_chunk_received(self, chunk: str):
        """Handle received chunk from stream"""
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertHtml(self._format_text(chunk))
        self.chat_display.setTextCursor(cursor)
        self.chat_display.ensureCursorVisible()

    def _on_response_finished(self, full_response: str):
        """Handle completed response"""
        # Save assistant message
        self.db.add_message(self.current_conversation_id, "assistant", full_response)
        self.current_messages.append({"role": "assistant", "content": full_response})

        # Re-enable input
        self.send_btn.setEnabled(True)
        self.message_input.setEnabled(True)
        self.upload_btn.setEnabled(True)
        self.message_input.setFocus()

    def _on_error(self, error_msg: str):
        """Handle error"""
        QMessageBox.critical(self, "Error", f"Failed to get response:\n{error_msg}")
        self.send_btn.setEnabled(True)
        self.message_input.setEnabled(True)
        self.upload_btn.setEnabled(True)

    def _update_device_status(self):
        """Update device status display"""
        import torch

        current_device = self.hf_service.device
        gpu_available = torch.cuda.is_available()

        # Base style for status label
        base_style = (
            "padding: 5px 10px; "
            "font-weight: bold; "
            "border: 1px solid #ccc; "
            "border-radius: 3px;"
        )

        # Update status label
        if current_device == "cuda":
            if gpu_available:
                gpu_name = torch.cuda.get_device_name(0)
                # Shorten GPU name if too long
                if len(gpu_name) > 20:
                    gpu_name = gpu_name[:17] + "..."
                self.device_status_label.setText(f"🟢 GPU: {gpu_name}")
                self.device_status_label.setStyleSheet(base_style + "color: #4CAF50;")
            else:
                # Should not happen, but handle it
                self.device_status_label.setText("🔴 GPU (unavailable)")
                self.device_status_label.setStyleSheet(base_style + "color: #f44336;")
        else:
            self.device_status_label.setText("🟡 CPU")
            self.device_status_label.setStyleSheet(base_style + "color: #FF9800;")

        # Update toggle button
        if gpu_available:
            if current_device == "cuda":
                self.device_toggle_btn.setText("Switch to CPU")
                self.device_toggle_btn.setEnabled(True)
                self.device_toggle_btn.setStyleSheet("")
            else:
                self.device_toggle_btn.setText("Switch to GPU")
                self.device_toggle_btn.setEnabled(True)
                self.device_toggle_btn.setStyleSheet("")
        else:
            self.device_toggle_btn.setText("GPU Unavailable")
            self.device_toggle_btn.setEnabled(False)
            self.device_toggle_btn.setStyleSheet("color: #999;")

    def _toggle_device(self):
        """Toggle between CPU and GPU"""
        import torch

        if not torch.cuda.is_available():
            QMessageBox.warning(
                self,
                "GPU Unavailable",
                "No CUDA-capable GPU detected. Cannot switch to GPU mode.",
            )
            return

        # Get current device
        current_device = self.hf_service.device

        # Toggle device
        if current_device == "cuda":
            new_device = "cpu"
            message = "Switching to CPU mode.\n\nThe current model will be unloaded and reloaded on CPU."
        else:
            new_device = "cuda"
            message = "Switching to GPU mode.\n\nThe current model will be unloaded and reloaded on GPU."

        # Confirm with user
        reply = QMessageBox.question(
            self,
            "Change Device",
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            # Unload current model
            self.hf_service.unload_model()

            # Update device
            self.hf_service.device = new_device

            # Update UI
            self._update_device_status()

            QMessageBox.information(
                self,
                "Device Changed",
                f"Successfully switched to {new_device.upper()}.\n\n"
                f"The next model you load will use {new_device.upper()}.",
            )

    def _open_model_browser(self):
        """Open the model browser dialog"""
        dialog = ModelBrowserDialog(self)
        dialog.exec()

        # Refresh model list after dialog closes
        self._load_models()

    def closeEvent(self, event):
        """Handle window close event"""
        self.db.close()
        event.accept()
