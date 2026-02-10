"""
Database manager for conversation storage using SQLite
"""

import sqlite3
from typing import List, Dict, Optional


class DatabaseManager:
    """Manages SQLite database for conversation storage"""

    def __init__(self, db_path: str = "chat_app.db"):
        """Initialize database manager

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn = None
        self._init_database()

    def _init_database(self):
        """Create database tables if they don't exist"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries

        cursor = self.conn.cursor()

        # Conversations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                model TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Messages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            )
        """)

        # Attachments table (for uploaded files)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                file_type TEXT NOT NULL,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE
            )
        """)

        self.conn.commit()

    def create_conversation(self, title: str, model: str) -> int:
        """Create a new conversation

        Args:
            title: Conversation title
            model: AI model name

        Returns:
            conversation_id: ID of created conversation
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO conversations (title, model) VALUES (?, ?)", (title, model)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_all_conversations(self) -> List[Dict]:
        """Get all conversations ordered by most recent

        Returns:
            List of conversation dictionaries
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, title, model, created_at, updated_at
            FROM conversations
            ORDER BY updated_at DESC
        """)
        return [dict(row) for row in cursor.fetchall()]

    def get_conversation(self, conversation_id: int) -> Optional[Dict]:
        """Get a specific conversation by ID

        Args:
            conversation_id: ID of conversation

        Returns:
            Conversation dictionary or None
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM conversations WHERE id = ?", (conversation_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_conversation_timestamp(self, conversation_id: int):
        """Update conversation's updated_at timestamp

        Args:
            conversation_id: ID of conversation
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (conversation_id,),
        )
        self.conn.commit()

    def update_conversation_title(self, conversation_id: int, new_title: str):
        """Update conversation's title

        Args:
            conversation_id: ID of conversation
            new_title: New title for the conversation
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE conversations SET title = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (new_title, conversation_id),
        )
        self.conn.commit()

    def delete_conversation(self, conversation_id: int):
        """Delete a conversation and all its messages

        Args:
            conversation_id: ID of conversation to delete
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
        self.conn.commit()

    def add_message(self, conversation_id: int, role: str, content: str) -> int:
        """Add a message to a conversation

        Args:
            conversation_id: ID of conversation
            role: Message role ('user' or 'assistant')
            content: Message content

        Returns:
            message_id: ID of created message
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
            (conversation_id, role, content),
        )
        self.conn.commit()

        # Update conversation timestamp
        self.update_conversation_timestamp(conversation_id)

        return cursor.lastrowid

    def get_messages(self, conversation_id: int) -> List[Dict]:
        """Get all messages for a conversation

        Args:
            conversation_id: ID of conversation

        Returns:
            List of message dictionaries
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """
            SELECT id, conversation_id, role, content, timestamp
            FROM messages
            WHERE conversation_id = ?
            ORDER BY timestamp ASC
        """,
            (conversation_id,),
        )
        return [dict(row) for row in cursor.fetchall()]

    def add_attachment(
        self, message_id: int, filename: str, file_type: str, content: str
    ) -> int:
        """Add an attachment to a message

        Args:
            message_id: ID of message
            filename: Name of file
            file_type: Type of file (pdf, docx, txt)
            content: Extracted text content

        Returns:
            attachment_id: ID of created attachment
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO attachments (message_id, filename, file_type, content)
               VALUES (?, ?, ?, ?)""",
            (message_id, filename, file_type, content),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_attachments(self, message_id: int) -> List[Dict]:
        """Get all attachments for a message

        Args:
            message_id: ID of message

        Returns:
            List of attachment dictionaries
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM attachments WHERE message_id = ?", (message_id,))
        return [dict(row) for row in cursor.fetchall()]

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def __del__(self):
        """Destructor to ensure connection is closed"""
        self.close()
