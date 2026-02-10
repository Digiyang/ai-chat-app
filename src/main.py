#!/usr/bin/env python3
"""
AI Chat Desktop Application
Main entry point for the application
"""

import sys
from PyQt6.QtWidgets import QApplication
from gui.main_window import MainWindow


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("AI Chat")
    app.setOrganizationName("AI Chat")

    # Create and show main window
    main_window = MainWindow()
    main_window.show()

    # Start event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
