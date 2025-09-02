#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vodafone Copilot - Smart Reply Application (Complete Functional Version)
An intelligent customer service assistant with keyword matching and Excel integration

Author: Abdallah Soliman
Supervisored by: Amr Farouk
Version: 2.0.0
"""

import sys
import os
import math
import random
import unicodedata
from functools import partial

try:
    from PyQt5.QtWidgets import *
    from PyQt5.QtCore import *
    from PyQt5.QtGui import *
    print("✓ PyQt5 imported successfully")
except ImportError as e:
    print(f"✗ PyQt5 import failed: {e}")
    sys.exit(1)

# Constants for image sizing
MAX_IMAGE_WIDTH = 300  # Maximum image width in pixels
MAX_IMAGE_HEIGHT = 250  # Maximum image height in pixels

try:
    import openpyxl
    print("✓ openpyxl imported successfully")
except ImportError as e:
    print(f"✗ openpyxl import failed: {e}")
    sys.exit(1)

# ============================================================================
# SECTION 1: CONSTANTS AND CONFIGURATION
# ============================================================================

# Application constants
APP_NAME = "Vodafone Copilot"
APP_VERSION = "2.0.0"
ORGANIZATION = "Smart Support"

# Default settings
DEFAULT_TYPING_SPEED = 30  # milliseconds between characters
DEFAULT_FADE_DURATION = 600  # milliseconds for fade effects
DEFAULT_BUTTON_DELAY = 200  # milliseconds between button animations

# UI Constants
MAX_CHAT_WIDTH = 500
MAX_IMAGE_WIDTH = 480
MAX_IMAGE_HEIGHT = 500
SIDEBAR_EXPANDED_WIDTH = 120
SIDEBAR_COLLAPSED_WIDTH = 0

# Colors (using CSS-style values for consistency)
PRIMARY_COLOR = "#b50d46"  # Vodafone red
SECONDARY_COLOR = "#d1175a"  # Hover red
DARK_COLOR = "#9a0b3d"  # Pressed red
BACKGROUND_COLOR = "#1e293b"  # Dark blue-gray
CHAT_USER_COLOR = "rgba(181, 13, 70, 0.8)"  # User bubble
CHAT_BOT_COLOR = "rgba(71, 85, 105, 0.6)"  # Bot bubble

# ============================================================================
# SECTION 2: UTILITY CLASSES AND FUNCTIONS
# ============================================================================

class FontManager:
    """Manages font selection and application for Arabic and English text"""
    
    def __init__(self):
        self.arabic_fonts = [
            "Segoe UI", "Tahoma", "Arial Unicode MS", 
            "Microsoft Sans Serif", "DejaVu Sans"
        ]
        self.english_fonts = [
            "Segoe UI", "Arial", "Calibri", "Verdana", "Tahoma"
        ]
        self.fallback_font = "Arial"
        
    def is_arabic_text(self, text):
        """Check if text contains Arabic characters"""
        if not text:
            return False
        
        clean_text = str(text).replace('\n', ' ').strip()
        for char in clean_text:
            try:
                if 'ARABIC' in unicodedata.name(char, ''):
                    return True
            except ValueError:
                continue
        return False
    
    def get_font(self, size=12, bold=False, italic=False, for_arabic=False):
        """Get appropriate font for the given parameters"""
        font_families = self.arabic_fonts if for_arabic else self.english_fonts
        
        for family in font_families:
            font = QFont(family, size)
            font.setBold(bold)
            font.setItalic(italic)
            
            # Test if font family is available
            font_info = QFontInfo(font)
            if font_info.family() == family:
                return font
        
        # Fallback font
        font = QFont(self.fallback_font, size)
        font.setBold(bold)
        font.setItalic(italic)
        return font
    
    def apply_font_to_widget(self, widget, size=12, bold=False, italic=False, text=""):
        """Apply appropriate font to a widget based on text content"""
        try:
            is_arabic = self.is_arabic_text(text) if text else False
            font = self.get_font(size, bold, italic, is_arabic)
            widget.setFont(font)
        except Exception as e:
            print(f"Font application error: {e}")

# Global font manager instance
_font_manager = None

def get_font_manager():
    """Get the global font manager instance"""
    global _font_manager
    if _font_manager is None:
        _font_manager = FontManager()
    return _font_manager

# ============================================================================
# SECTION 3: CORE UI COMPONENTS
# ============================================================================

class TypingAnimationWidget(QLabel):
    """Widget that displays text with typing animation effect"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.target_text = ""
        self.current_text = ""
        self.char_index = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_typing)
        self.setWordWrap(True)
        self.setTextFormat(Qt.RichText)
        
        # Setup for text wrapping and layout
        self.setMaximumWidth(480)
        
    def start_typing(self, text, typing_speed=30):
        """Start typing animation with given text and speed"""
        self.original_text = str(text)  # Store original text
        self.target_text = self.original_text  # Use original for typing
        
        self.current_text = ""
        self.char_index = 0
        
        # Apply font using FontManager
        try:
            font_manager = get_font_manager()
            is_arabic = font_manager.is_arabic_text(text)
            typing_font = font_manager.get_font(size=14, bold=True, for_arabic=is_arabic)
            self.setFont(typing_font)
            
            # Let Qt handle direction automatically for mixed content
                
        except Exception as e:
            print(f"Typing font error: {e}")
        
        self.timer.start(typing_speed)

    def _wrap_html(self, text):
        """Wrap text in HTML with proper styling and newline support"""
        return f'<div style="line-height: 1.4; color: #f1f5f9; padding: 0px; white-space: pre-line;">{text}</div>'

    def update_typing(self):
        """Update text character by character"""
        if self.char_index < len(self.target_text):
            self.current_text += self.target_text[self.char_index]
            self.setText(self._wrap_html(self.current_text))
            self.char_index += 1
        else:
            self.timer.stop()

class ModernButton(QPushButton):
    """Custom modern button with hover effects"""
    
    def __init__(self, text="", parent=None, button_type="primary"):
        super().__init__(text, parent)
        self.button_type = button_type
        
        # Enable text wrapping for long text
        self.setWordWrap(True) if hasattr(self, 'setWordWrap') else None
        
        self.apply_styling()
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setOffset(0, 2)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)
        
    def apply_styling(self):
        """Apply button styling"""
        if self.button_type == "primary":
            self.setStyleSheet(f"""
                QPushButton {{
                    background: {PRIMARY_COLOR};
                    border: none;
                    border-radius: 6px;
                    color: #ffffff;
                    font-weight: bold;
                    font-size: 14px;
                    padding: 6px 8px;
                    min-height: 24px;
                    letter-spacing: 0.02px;
                    line-height: 1.2;
                }}
                QPushButton:hover {{
                    background: {SECONDARY_COLOR};
                    transform: translateY(-2px);
                    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.3);
                }}
                QPushButton:pressed {{
                    transform: translateY(0px);
                    background: {DARK_COLOR};
                }}
            """)
            
            # Apply FontManager after CSS
            try:
                font_manager = get_font_manager()
                font_manager.apply_font_to_widget(self, size=14, bold=True, text=self.text())
            except Exception as e:
                print(f"ModernButton font error: {e}")

class FadeInButton(ModernButton):
    """Button with fade in animation effect"""
    
    def __init__(self, text="", parent=None, button_type="primary"):
        super().__init__(text, parent, button_type)
        
        # Remove shadow effect to avoid conflicts
        self.setGraphicsEffect(None)
        
        # Setup opacity effect
        self.opacity_effect = QGraphicsOpacityEffect()
        self.opacity_effect.setOpacity(0.0)  # Start transparent
        self.setGraphicsEffect(self.opacity_effect)
        
        # Create animation for opacity
        self.fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_animation.setDuration(DEFAULT_FADE_DURATION)
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.setEasingCurve(QEasingCurve.OutQuad)
        
        # Restore shadow effect after fade in completes
        self.fade_animation.finished.connect(self._restore_shadow_effect)
        
    def _restore_shadow_effect(self):
        """Restore shadow effect after fade in"""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(8)
        shadow.setOffset(0, 2)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)
        
    def show_with_fade(self, delay=0):
        """Show button with fade in effect and optional delay"""
        if delay > 0:
            QTimer.singleShot(delay, self._start_fade)
        else:
            self._start_fade()
            
    def _start_fade(self):
        """Start fade in effect"""
        self.show()
        self.fade_animation.start()

class FixedBackgroundWidget(QWidget):
    """Widget with background image and rotating spotlight effect"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._pixmap = QPixmap()
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.animate_spotlight)
        self.angle = 0.0
        self.base_opacity = 0.3
        self.spotlight_radius = 100
        self.spotlight_x = 0
        self.spotlight_y = 0
        
        # Variables for random width variation
        self.beam_width_base = 60
        self.beam_width_current = 60
        self.beam_width_target = 60
        self.beam_width_change_counter = 0
        
    def set_background_image(self, image_path):
        """Set background image and start animation"""
        if os.path.exists(image_path):
            try:
                self._pixmap = QPixmap(image_path)
                print(f"Loaded background image: {image_path}")
                self.timer.start(80)  # Fast animation speed - 80ms
            except Exception as e:
                print(f"Failed to load background image: {e}")
                self._pixmap = QPixmap()
        else:
            print(f"Background image not found: {image_path}")
            self._pixmap = QPixmap()
        self.update()
    
    def animate_spotlight(self):
        """Animate the spotlight effect"""
        try:
            # Linear beam movement instead of circular - fast speed
            self.angle += 0.05  # Fast original speed
            
            if self.angle > 2 * math.pi:
                self.angle = 0.0
            
            # Change beam width randomly periodically
            self.beam_width_change_counter += 1
            if self.beam_width_change_counter >= 40:  # Change width every 40 frames
                self.beam_width_target = random.randint(20, 120)
                self.beam_width_change_counter = 0
            
            # Move current width gradually towards target width
            if self.beam_width_current < self.beam_width_target:
                self.beam_width_current += 0.8
            elif self.beam_width_current > self.beam_width_target:
                self.beam_width_current -= 0.8
            
            rect = self.rect()
            center_x = rect.center().x()
            center_y = rect.center().y()
            
            # Calculate beam point from center to screen edge
            beam_length = max(rect.width(), rect.height()) * 0.6
            
            self.spotlight_x = center_x + (beam_length * math.cos(self.angle))
            self.spotlight_y = center_y + (beam_length * math.sin(self.angle))
            
            # Ensure beam stays within screen bounds
            self.spotlight_x = max(0, min(rect.width(), self.spotlight_x))
            self.spotlight_y = max(0, min(rect.height(), self.spotlight_y))
            
            self.update()
            
        except Exception as e:
            print(f"Animation error: {e}")
        
    def paintEvent(self, event):
        """Paint the background with spotlight effect"""
        if self._pixmap.isNull():
            return
            
        try:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.SmoothPixmapTransform)
            
            rect = self.rect()
            if rect.width() <= 0 or rect.height() <= 0:
                return
                
            smaller_dimension = min(rect.width(), rect.height())
            bg_size = int(smaller_dimension * 0.6)
            bg_size = max(90, min(300, bg_size))
            
            scaled_pixmap = self._pixmap.scaled(
                bg_size, bg_size, 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            
            img_x = rect.center().x() - scaled_pixmap.width() // 2
            img_y = rect.center().y() - scaled_pixmap.height() // 2
            
            # Draw background with low opacity
            painter.setOpacity(self.base_opacity)
            painter.drawPixmap(img_x, img_y, scaled_pixmap)
            
            # Create beam area from center to beam point
            center_x = rect.center().x()
            center_y = rect.center().y()
            
            # Draw rectangular beam instead of circle
            beam_width = self.beam_width_current
            
            # Calculate beam angle
            dx = self.spotlight_x - center_x
            dy = self.spotlight_y - center_y
            length = math.sqrt(dx*dx + dy*dy)
            
            if length > 0:
                # Normalize direction
                unit_x = dx / length
                unit_y = dy / length
                
                # Calculate perpendicular points for beam
                perp_x = -unit_y * beam_width / 2
                perp_y = unit_x * beam_width / 2
                
                # Create beam polygon
                beam_points = [
                    (int(center_x + perp_x), int(center_y + perp_y)),
                    (int(center_x - perp_x), int(center_y - perp_y)),
                    (int(self.spotlight_x - perp_x), int(self.spotlight_y - perp_y)),
                    (int(self.spotlight_x + perp_x), int(self.spotlight_y + perp_y))
                ]
                
                polygon = QPolygon([QPoint(x, y) for x, y in beam_points])
                painter.setClipRegion(QRegion(polygon))
                
                # Draw bright beam
                painter.setOpacity(0.8)
                painter.drawPixmap(img_x, img_y, scaled_pixmap)
            
            painter.end()
            
        except Exception as e:
            print(f"Paint error: {e}")

# ============================================================================
# SECTION 4: ADVANCED UI COMPONENTS
# ============================================================================

class ChatBubble(QFrame):
    """Custom chat bubble widget with modern design"""
    
    def __init__(self, text, is_user=False, message_type="normal", parent=None):
        super().__init__(parent)
        self.is_user = is_user
        self.message_type = message_type
        self.setup_ui(text)
        
    def setup_ui(self, text):
        """Setup the chat bubble UI"""
        layout = QHBoxLayout()
        layout.setContentsMargins(3, 3, 3, 3)
        layout.setSpacing(0)

        # Detect language for alignment
        lang = self.detect_language(text)

        # Create text widget
        self.text_widget = QLabel()
        self.text_widget.setWordWrap(True)
        self.text_widget.setTextFormat(Qt.RichText)
        self.text_widget.setOpenExternalLinks(True)
        
        if self.message_type == "system":
            self.text_widget.setMaximumHeight(500)
        
        # Set text with CSS that respects newlines - faster than HTML parsing
        if '\n' in text:
            # Use CSS white-space: pre-line to handle \n automatically
            wrapped_text = f'<div style="white-space: pre-line; line-height: 1.4;">{text}</div>'
            formatted_text = wrapped_text
        else:
            formatted_text = text
            
        self.text_widget.setText(formatted_text)

        # Use FontManager for appropriate font
        font_manager = get_font_manager()
        is_arabic = font_manager.is_arabic_text(text)
        message_font = font_manager.get_font(bold=True, for_arabic=is_arabic)
        self.text_widget.setFont(message_font)
        
        # Let Qt handle text direction automatically based on content
        # Remove forced layout direction to allow Unicode BiDi to work

        # Set size policy and constraints
        self.text_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.text_widget.setMaximumWidth(MAX_IMAGE_WIDTH)
        
        if hasattr(self.text_widget, 'setMinimumHeight'):
            self.text_widget.setMinimumHeight(30)

        # Configure interaction based on message type
        if self.message_type == "system":
            # Allow link interaction for system messages
            if hasattr(self.text_widget, 'setTextInteractionFlags'):
                self.text_widget.setTextInteractionFlags(Qt.LinksAccessibleByMouse | Qt.LinksAccessibleByKeyboard)
            self.text_widget.setFocusPolicy(Qt.NoFocus)
        else:
            # Disable interaction for regular messages
            if hasattr(self.text_widget, 'setTextInteractionFlags'):
                self.text_widget.setTextInteractionFlags(Qt.NoTextInteraction)
            if hasattr(self.text_widget, 'setAttribute'):
                self.text_widget.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            self.text_widget.setFocusPolicy(Qt.NoFocus)

        # Add widget to layout
        layout.addWidget(self.text_widget, 1)
        self.setLayout(layout)

        # Set maximum width for the entire bubble frame
        self.setMaximumWidth(MAX_CHAT_WIDTH)
        self.setMaximumHeight(1000)

        # Configure frame interaction
        self.setFocusPolicy(Qt.NoFocus)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)

        # Apply styling and font
        self.apply_styling()
        self.apply_font_manager(text)
        
    def detect_language(self, text):
        """Detect if text is Arabic or English"""
        if not text:
            return 'en'
        
        clean_text = str(text).replace('\n', ' ').strip()
        
        for char in clean_text:
            try:
                if 'ARABIC' in unicodedata.name(char, ''):
                    return 'ar'
            except ValueError:
                continue
        return 'en'
        
    def apply_styling(self):
        """Apply modern styling to the chat bubble"""
        # Set object name for theme detection
        if hasattr(self, 'text_widget'):
            self.text_widget.setObjectName("chat_bubble")
        
        if self.is_user:
            # User message styling
            self.setStyleSheet(f"""
                QFrame {{
                    background: {CHAT_USER_COLOR};
                    border-radius: 12px;
                    margin: 4px 8px 4px 15px;
                    border: 1px solid rgba(181, 13, 70, 0.3);
                    box-shadow: 0 2px 8px rgba(181, 13, 70, 0.8);
                }}
                QLabel {{
                    color: #f8fafc;
                    background: transparent;
                    padding: 8px 12px;
                    font-size: 14px;
                    font-weight: bold;
                    letter-spacing: 0.05px;
                    line-height: 1.2;
                    outline: none;
                    border: none;
                    word-wrap: break-word;
                    vertical-align: middle;
                    text-align: left;
                }}
                QLabel:focus {{
                    outline: none;
                    border: none;
                }}
            """)
        elif self.message_type == "system":
            # System message styling
            self.setStyleSheet("""
                QFrame {
                    background: #ee5a52;
                    border-radius: 12px;
                    margin: 4px 8px 4px 15px;
                    border: 1px solid rgba(238, 90, 82, 0.3);
                    box-shadow: 0 2px 8px rgba(238, 90, 82, 0.8);
                }
                QLabel {
                    color: #f8fafc;
                    background: transparent;
                    padding: 8px 12px;
                    font-size: 14px;
                    font-weight: bold;
                    letter-spacing: 0.05px;
                    line-height: 1.2;
                    outline: none;
                    border: none;
                    vertical-align: middle;
                    text-align: left;
                }
                QLabel:focus {
                    outline: none;
                    border: none;
                }
            """)
        elif self.message_type == "notification":
            # Notification message styling
            self.setStyleSheet("""
                QFrame {
                    background: rgba(255, 0, 0, 0.2);
                    border-radius: 8px;
                    margin: 2px 20px 2px 20px;
                    border: none;
                    max-width: 300px;
                }
                QLabel {
                    color: #ffffff;
                    background: transparent;
                    padding: 6px 10px;
                    font-size: 12px;
                    font-weight: bold;
                    letter-spacing: 0.02px;
                    line-height: 1.3;
                    text-align: center;
                    outline: none;
                    border: none;
                }
                QLabel:focus {
                    outline: none;
                    border: none;
                }
            """)
        else:
            # Bot message styling
            self.setStyleSheet(f"""
                QFrame {{
                    background: {CHAT_BOT_COLOR};
                    border-radius: 12px;
                    margin: 4px 8px 4px 15px;
                    border: 1px solid rgba(148, 163, 184, 0.2);
                    box-shadow: 0 2px 8px rgba(71, 85, 105, 0.8);
                }}
                QLabel {{
                    color: #f1f5f9;
                    background: transparent;
                    padding: 8px 12px;
                    font-size: 14px;
                    font-weight: bold;
                    letter-spacing: 0.05px;
                    line-height: 1.2;
                    outline: none;
                    border: none;
                    vertical-align: middle;
                    text-align: left;
                }}
                QLabel:focus {{
                    outline: none;
                    border: none;
                }}
            """)
            
        # Add subtle shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(8)
        shadow.setOffset(0, 2)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)

    def apply_font_manager(self, text):
        """Apply FontManager settings to override CSS fonts"""
        try:
            font_manager = get_font_manager()
            
            # Determine if text is Arabic
            is_arabic = font_manager.is_arabic_text(text)
            
            # Get appropriate font
            bubble_font = font_manager.get_font(
                size=14,
                bold=True,
                for_arabic=is_arabic
            )
            
            # Apply font to the text widget
            if hasattr(self, 'text_widget') and self.text_widget:
                self.text_widget.setFont(bubble_font)
                
        except Exception as e:
            print(f"Error applying FontManager to ChatBubble: {e}")

class SidebarWidget(QFrame):
    """Modern animated sidebar widget"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.is_expanded = False
        self.collapsed_width = SIDEBAR_COLLAPSED_WIDTH
        self.expanded_width = SIDEBAR_EXPANDED_WIDTH
        self.setup_ui()
        
    def setup_ui(self):
        """Setup sidebar UI"""
        self.setFixedWidth(0)  # Start completely hidden
        self.setStyleSheet("""
            QFrame {
                background: rgba(30, 41, 59, 0.95);
                border-top-left-radius: 24px;
                border-bottom-left-radius: 24px;
                backdrop-filter: blur(20px);
            }
        """)
        
        # Store layout reference
        self._sidebar_layout = QVBoxLayout()
        self._sidebar_layout.setContentsMargins(8, 80, 8, 12)
        self._sidebar_layout.setSpacing(8)
        
        # Store references to buttons for hiding/showing
        self.sidebar_buttons = []
        
        # Add sidebar buttons
        self.add_sidebar_button("🛠️", "Debug", "debug")
        self.add_sidebar_button("📜", "About", "about")
        
        self._sidebar_layout.addStretch()
        
        # Version label
        self.version_label = QLabel(f"v{APP_VERSION}")
        self.version_label.setStyleSheet("""
            color: rgba(255, 255, 255, 0.7);
            font-family: "Arial";
            font-size: 10px;
            font-weight: bold;
            padding: 5px;
        """)
        self.version_label.setAlignment(Qt.AlignCenter)
        self._sidebar_layout.addWidget(self.version_label)
        
        self.setLayout(self._sidebar_layout)
        
        # Initially hide all buttons since sidebar starts collapsed
        self.hide_sidebar_content()
        
    def add_sidebar_button(self, icon, text, action):
        """Add a button to the sidebar with icon and text always visible"""
        button = QPushButton()
        button.setMinimumHeight(32)
        button.setMinimumWidth(100)
        button.setMaximumWidth(110)
        
        # Apply CSS first
        button.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY_COLOR};
                border: none;
                border-radius: 8px;
                color: #ffffff;
                font-family: 'Arial', sans-serif;
                font-size: 14px;  
                font-weight: bold;
                padding: 5px 10px;  
                text-align: left;
            }}
            QPushButton:hover {{
                background: {SECONDARY_COLOR};
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
            }}
            QPushButton:pressed {{
                background: {DARK_COLOR};
            }}
        """)
        
        button.setText(f"{icon}  {text}")
        
        # Apply FontManager after CSS to override font
        try:
            font_manager = get_font_manager()
            font_manager.apply_font_to_widget(button, size=14, bold=True, text=text)
        except Exception as e:
            print(f"Sidebar button font error: {e}")
        
        # Set text direction based on content
        button.setLayoutDirection(Qt.RightToLeft if any(ord(c) > 0x0600 for c in text) else Qt.LeftToRight)
        button.clicked.connect(lambda: self.handle_action(action))
        self.sidebar_buttons.append(button)
        if hasattr(self, '_sidebar_layout'):
            self._sidebar_layout.addWidget(button)
        
    def handle_action(self, action):
        """Handle sidebar button actions"""
        if self.parent_window:
            self.parent_window.handle_sidebar_action(action)
    
    def hide_sidebar_content(self):
        """Hide all sidebar content when collapsed"""
        for button in self.sidebar_buttons:
            button.hide()
        self.version_label.hide()
    
    def show_sidebar_content(self):
        """Show all sidebar content when expanded"""
        for button in self.sidebar_buttons:
            button.show()
        self.version_label.show()
            
    def toggle_sidebar(self):
        """Animate sidebar expansion/collapse"""
        if self.is_expanded:
            target_width = 0  # Completely hide when collapsed
            # Hide content when collapsing
            self.hide_sidebar_content()
        else:
            target_width = self.expanded_width
            # Show content when expanding
            self.show_sidebar_content()
            
        self.animation = QPropertyAnimation(self, b"maximumWidth")
        self.animation.setDuration(300)
        self.animation.setStartValue(self.width())
        self.animation.setEndValue(target_width)
        self.animation.setEasingCurve(QEasingCurve.InOutCubic)
        
        # Also animate minimum width to ensure complete hiding
        self.animation2 = QPropertyAnimation(self, b"minimumWidth")
        self.animation2.setDuration(300)
        self.animation2.setStartValue(self.width())
        self.animation2.setEndValue(target_width)
        self.animation2.setEasingCurve(QEasingCurve.InOutCubic)
        
        self.animation.start()
        self.animation2.start()
        
        self.is_expanded = not self.is_expanded

# ============================================================================
# SECTION 5: CHAT TAB COMPONENT
# ============================================================================

class ChatTab(QWidget):
    """Individual chat tab widget"""
    
    def __init__(self, parent_window, tab_name="1"):
        super().__init__()
        self.parent_window = parent_window
        self.tab_name = tab_name
        self.all_messages = []
        self.user_name = ""
        self.user_name_en = ""
        self.waiting_for_name = False
        self.waiting_for_english_name = False
        self.current_step_id = None
        # Each tab has its independent language
        self.preferred_language = "ar"  # Default language for tab
        
        self.setup_chat_ui()
        
    def setup_chat_ui(self):
        """Setup UI for this chat tab"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Create a container for the chat area with fixed background
        chat_container = QWidget()
        chat_container_layout = QVBoxLayout(chat_container)
        chat_container_layout.setContentsMargins(0, 0, 0, 0)
        
        # Fixed background widget
        self.fixed_background = FixedBackgroundWidget(chat_container)
        bg_image = self.parent_window._find_background_image()
        print(f"Background image path: {bg_image}")
        if bg_image:
            print("Setting background image...")
            self.fixed_background.set_background_image(bg_image)
        else:
            print("No background image to set")

        # Chat area (scrollable)
        self.chat_scroll = QScrollArea(chat_container)
        self.chat_scroll.setWidgetResizable(True)
        self.chat_scroll.setFrameShape(QFrame.NoFrame)
        self.chat_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # Set scrollbar styles
        self.chat_scroll.setStyleSheet("""
            QScrollArea { 
                background: transparent; 
                border: none; 
            }
            QScrollBar:vertical {
                background: transparent;
                width: 12px;
                margin: 4px 2px 4px 2px;
            }
            QScrollBar::handle:vertical {
                background: rgba(148, 163, 184, 0.35);
                min-height: 24px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(148, 163, 184, 0.55);
            }
            QScrollBar::handle:vertical:pressed {
                background: #b50d46;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px; width: 0px; border: none; background: transparent;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: rgba(15, 23, 42, 0.20);
                border-radius: 6px;
            }
        """)

        # Chat widget + layout
        self.chat_widget = QWidget()
        self.chat_widget.setObjectName('chatWidget')
        
        self.chat_layout = QVBoxLayout(self.chat_widget)
        self.chat_layout.setContentsMargins(12, 12, 12, 12)
        self.chat_layout.setSpacing(8)
        self.chat_layout.addStretch()
        self.chat_scroll.setWidget(self.chat_widget)
        
        # Make sure the viewport is transparent to show the background
        self.chat_scroll.viewport().setStyleSheet("background: transparent;")
        
        # Position fixed background and scroll area in the container
        chat_container_layout.addWidget(self.chat_scroll)
        
        # Position the fixed background to cover the scroll area
        def resize_background():
            self.fixed_background.setGeometry(chat_container.rect())
        
        chat_container.resizeEvent = lambda event: (
            QWidget.resizeEvent(chat_container, event),
            resize_background()
        )[-1]
        
        resize_background()  # Initial positioning

        layout.addWidget(chat_container, 1)
        
    def add_chat_message(self, text, is_user=False, message_type="normal", use_typing=False):
        """Add a message to this chat tab"""
        # Apply text formatting for better display (unless it's user message)
        if not is_user and hasattr(self.parent_window, 'apply_text_formatting'):
            text = self.parent_window.apply_text_formatting(text)
        
        # Remove the stretch from the end
        self.chat_layout.takeAt(self.chat_layout.count() - 1)
        
        if use_typing and not is_user:
            # Create typing animation widget
            typing_widget = TypingAnimationWidget()
            bubble = ChatBubble("", is_user, message_type)
            try:
                existing = bubble.text_widget
                if existing is not None:
                    bubble.layout().removeWidget(existing)
                    existing.deleteLater()
            except Exception:
                pass
            bubble.text_widget = typing_widget
            bubble.layout().addWidget(typing_widget)
            self.chat_layout.addWidget(bubble)
            typing_widget.start_typing(text, self.parent_window.typing_speed)
        else:
            bubble = ChatBubble(text, is_user, message_type)
            self.chat_layout.addWidget(bubble)
        
        # Add stretch back to the end
        self.chat_layout.addStretch()
        
        # Store message for copying
        self.all_messages.append(text)
        
        # Auto-scroll to bottom
        QTimer.singleShot(100, self.scroll_to_bottom)

    def scroll_to_bottom(self):
        """Scroll chat area to bottom"""
        scrollbar = self.chat_scroll.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        # Ensure images stay visible after scrolling
        self.ensure_images_visible()
    
    def ensure_images_visible(self):
        """Ensure all images in the chat remain visible above other elements"""
        try:
            # Find all image containers in the layout
            for i in range(self.chat_layout.count()):
                item = self.chat_layout.itemAt(i)
                if item and item.widget():
                    widget = item.widget()
                    # Check if this widget contains images
                    if hasattr(widget, 'layout') and widget.layout():
                        for j in range(widget.layout().count()):
                            child_item = widget.layout().itemAt(j)
                            if child_item and child_item.widget():
                                child_widget = child_item.widget()
                                if isinstance(child_widget, QLabel) and child_widget.pixmap():
                                    # This is an image label, bring it to front
                                    widget.raise_()
                                    child_widget.raise_()
                                    # Force a repaint to ensure visibility
                                    widget.repaint()
                                    child_widget.repaint()
                                    print(f"Raised image {getattr(child_widget, 'image_id', 'unknown')} to front")
        except Exception as e:
            print(f"Error ensuring images visible: {e}")

# ============================================================================
# SECTION 6: MAIN APPLICATION CLASS
# ============================================================================

class SmartReplyCore(QMainWindow):
    """Main application window with modern PyQt5 design"""
    
    def __init__(self):
        super().__init__()
        self.current_sheet = None
        self.current_step_id = None
        self.user_name = ""
        self.user_name_en = ""
        self.waiting_for_name = False
        self.waiting_for_english_name = False
        self.workbook = None  # Add workbook reference
        
        # Initialize tray_icon to None to prevent errors
        self.tray_icon = None
        
        # Tab management
        self.chat_tabs = []  # List of ChatTab instances
        self.tab_counter = 1
        
        # Default typing speed
        self.typing_speed = DEFAULT_TYPING_SPEED
        
        # Debug mode for analysis messages
        self.debug_mode = False
        
        # Load Excel data
        self.load_excel_data()
        
        # Setup UI
        self.setup_ui()
        self.setup_styling()
        
        # Setup system tray
        self.setup_system_tray()
        
        # Restore window geometry/state from previous runs
        self._restore_window_settings()

    def _restore_window_settings(self):
        """Restore saved window geometry and state"""
        try:
            settings = QSettings()
            geo = settings.value('mainWindow/geometry')
            state = settings.value('mainWindow/windowState')
            if geo is not None:
                self.restoreGeometry(geo)
            if state is not None:
                self.restoreState(state)
            # Ensure requested height
            try:
                h = 750
                self.resize(self.width() if self.width() > 0 else self.size().width(), h)
            except Exception:
                pass
        except Exception:
            pass

    def closeEvent(self, event):
        """Save window geometry/state on close"""
        try:
            settings = QSettings()
            settings.setValue('mainWindow/geometry', self.saveGeometry())
            settings.setValue('mainWindow/windowState', self.saveState())
        except Exception:
            pass
        
        # Close application completely
        if hasattr(self, 'tray_icon') and self.tray_icon:
            self.tray_icon.hide()
        event.accept()
        QApplication.quit()

    def resizeEvent(self, event):
        """Update background image size when window is resized"""
        super().resizeEvent(event)
        # Force repaint of the fixed background widget
        if hasattr(self, 'fixed_background'):
            self.fixed_background.update()

    def setup_ui(self):
        """Build the main window UI"""
        # Basic window
        self.setWindowTitle(APP_NAME)

        # Central widget and root layout
        central = QWidget(self)
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(12)

        # Main content area (left)
        main = QWidget(self)
        main.setObjectName("mainArea")
        main_layout = QVBoxLayout(main)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(10)
        root.addWidget(main, 1)

        # Sidebar (right)
        self.sidebar = SidebarWidget(self)
        root.addWidget(self.sidebar)

        # Header row
        header_row = QHBoxLayout()
        header_row.setSpacing(8)
        title = QLabel(APP_NAME)
        tf = title.font()
        tf.setPointSize(14)
        tf.setBold(True)
        title.setFont(tf)
        title.setStyleSheet("color: #e2e8f0;")
        header_row.addWidget(title)
        header_row.addStretch(1)

        # Add "+" button on the left
        self.new_tab_btn = ModernButton("+")
        self.new_tab_btn.clicked.connect(self.create_new_tab)
        self.new_tab_btn.setToolTip("شات جديد / New Chat")
        header_row.addWidget(self.new_tab_btn)

        # Language toggle button in the center
        self.language_btn = ModernButton("English")
        self.language_btn.clicked.connect(self.toggle_language)
        self.language_btn.setToolTip("التبديل بين العربية والإنجليزية")
        header_row.addWidget(self.language_btn)

        # Sidebar toggle
        self.sidebar_btn = ModernButton("☰")
        self.sidebar_btn.clicked.connect(self.toggle_sidebar)
        self.sidebar_btn.setFixedWidth(40)
        header_row.addWidget(self.sidebar_btn)

        main_layout.addLayout(header_row)

        # Create tab widget for multiple chats
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(False)  # We'll add buttons manually
        self.tab_widget.setMovable(True)
        
        # Style the tab widget
        self.tab_widget.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid rgba(148, 163, 184, 0.2);
                border-radius: 8px;
                background: transparent;
            }}
            QTabWidget::tab-bar {{
                alignment: left;
            }}
            QTabBar::tab {{
                background: rgba(30, 41, 59, 0.1);
                color: #e2e8f0;
                padding: 6px 6px 6px 6px;
                margin-right: 2px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                min-width: 50px;
                max-width: 50px;
                font-weight: bold;
                font-size: 12px;
                border: 1px solid rgba(148, 163, 184, 0.2);
                text-align: center;
            }}
            QTabBar::tab:selected {{
                background: {CHAT_USER_COLOR};
                color: white;
                border: 1px solid rgba(181, 13, 70, 0.6);
                text-align: center;
                font-size: 12px;
                font-weight: bold;
            }}
            QTabBar::tab:hover {{
                background: rgba(181, 13, 70, 0.6);
                text-align: center;
                font-size: 12px;
                font-weight: bold;
            }}
            QTabBar::close-button {{
                background: rgba(255, 255, 255, 0.1);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                width: 16px;
                height: 16px;
                margin: 2px;
                font-size: 12px;
                font-weight: bold;
            }}
            QTabBar::close-button:hover {{
                background: rgba(255, 0, 0, 0.6);
                color: white;
                border: 1px solid rgba(255, 0, 0, 0.8);
            }}
            QTabBar QToolButton {{
                background: transparent;
                padding: 4px;
            }}
        """)
        
        # Connect tab change signal to update language button
        self.tab_widget.currentChanged.connect(self.update_language_button)
        
        # Create first tab
        self.create_new_tab()
        
        # Setup custom close button styling after creating tabs
        self.setup_tab_close_buttons()
        
        main_layout.addWidget(self.tab_widget, 1)

        # Input row
        input_row = QHBoxLayout()
        input_row.setSpacing(8)
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("")
        # Make typing area taller and comfortable
        self.input_field.setFixedHeight(44)
        self.input_field.setStyleSheet(
            "QLineEdit {"
            "  background: rgba(15, 23, 42, 0.30);"
            "  color: #f8fafc;"
            "  border: 1px solid rgba(148, 163, 184, 0.25);"
            "  border-radius: 12px;"
            "  padding: 10px 12px;"
            "}"
            f"QLineEdit:focus {{ border: 1px solid {PRIMARY_COLOR}; }}"
        )
        self.input_field.returnPressed.connect(self.handle_input)
        # Live font switching for Arabic typing in input
        self.input_field.textChanged.connect(self._update_input_font_for_language)
        send_btn = ModernButton("Send")
        send_btn.clicked.connect(self.handle_input)
        
        analyze_btn = ModernButton("Analyze")
        analyze_btn.clicked.connect(self.analyze_system_data)
        
        input_row.addWidget(self.input_field, 1)
        input_row.addWidget(send_btn)
        input_row.addWidget(analyze_btn)
        main_layout.addLayout(input_row)

        # Final reply box (read-only)
        self.client_reply = QTextEdit()
        self.client_reply.setReadOnly(True)
        self.client_reply.setPlaceholderText("")
        self.client_reply.setFixedHeight(100)
        self.client_reply.setStyleSheet(
            "QTextEdit { background: rgba(15, 23, 42, 0.30); color: #f8fafc; border-radius: 12px; padding: 10px; font-size: 14px; }"
        )
        main_layout.addWidget(self.client_reply)

    def setup_styling(self):
        """Setup application styling"""
        self.setStyleSheet(f"""
            QMainWindow {{
                background: {BACKGROUND_COLOR};
            }}
        """)

    def _find_background_image(self) -> str:
        """Try to locate a background image in common places"""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = [
            os.path.join(base_dir, 'images', 'vodafone_bg.png'),
            os.path.join(base_dir, 'vodafone_bg.png'),
            os.path.join(base_dir, 'images', 'background.png'),
            os.path.join(base_dir, 'background.png'),
            os.path.join(base_dir, 'images', '1.jpg'),
            os.path.join(base_dir, 'images', '2.jpg'), 
            os.path.join(base_dir, 'images', '3.jpg'),
            os.path.join(base_dir, 'images', 'logo.png'),
            os.path.join(base_dir, 'logo.png'),
        ]
        for p in candidates:
            if os.path.exists(p):
                print(f"Found background image: {p}")
                return p
        print("No background image found!")
        return ''

    # Continue with the rest of the methods...
    # [The rest of the methods from the original file would go here, maintaining the same functionality]

    def _update_input_font_for_language(self, text: str):
        """Switch input field font using FontManager"""
        try:
            font_manager = get_font_manager()
            is_arabic = font_manager.is_arabic_text(text)
            
            current_font = self.input_field.font()
            new_font = font_manager.get_font(
                size=current_font.pointSize(),
                bold=current_font.bold(),
                italic=current_font.italic(),
                for_arabic=is_arabic
            )
            
            if new_font.family() != current_font.family():
                self.input_field.setFont(new_font)
                
        except Exception as e:
            print(f"Font update error: {e}")

    def add_chat_message(self, text, is_user=False, message_type="normal", use_typing=False):
        """Add a message to the current active chat tab"""
        if not text or not text.strip():
            print("Prevented empty bubble - no text")
            return
            
        current_tab = self.get_current_chat_tab()
        if current_tab:
            current_tab.add_chat_message(text, is_user, message_type, use_typing)

    def scroll_to_bottom(self):
        """Scroll current chat area to bottom"""
        current_tab = self.get_current_chat_tab()
        if current_tab:
            current_tab.scroll_to_bottom()

    def handle_input(self):
        """Handle user input for current tab"""
        text = self.input_field.text().strip()
        if not text:
            return
        self.input_field.clear()
        
        current_tab = self.get_current_chat_tab()
        if not current_tab:
            return

        # Handle name input
        if current_tab.waiting_for_name:
            current_tab.user_name = text
            current_tab.waiting_for_name = False
            self.add_chat_message(text, is_user=True)
            
            # Ask for English name based on current language
            current_tab.waiting_for_english_name = True
            if current_tab.preferred_language == "ar":
                english_question = "What's your name in English? (أو اكتب 'نفس الاسم' إذا كان نفس الاسم)"
                placeholder = "English name..."
            else:
                english_question = "What's your name in English? (or type 'same name' if it's the same)"
                placeholder = "English name..."
                
            self.add_chat_message(english_question, message_type="bot", use_typing=True)
            self.input_field.setPlaceholderText(placeholder)
            return
            
        # Handle English name input
        if current_tab.waiting_for_english_name:
            current_tab.waiting_for_english_name = False
            
            if text.lower() in ["نفس الاسم", "same", "same name"]:
                current_tab.user_name_en = current_tab.user_name
            else:
                current_tab.user_name_en = text
                self.add_chat_message(text, is_user=True)
            
            self.input_field.setPlaceholderText("")
            
            # Save both names to Excel
            self.save_user_names_to_excel(current_tab.user_name, current_tab.user_name_en)
            
            self.show_start_buttons()
            return

        # Handle goodbye words
        goodbye_words = ["بااااي", "باي", "bye", "goodbye"]
        if any(word in text.lower() for word in goodbye_words):
            self.add_chat_message(text, is_user=True)
            if current_tab.preferred_language == "ar":
                goodbye_msg = "وداعاً! سأعود للبداية."
            else:
                goodbye_msg = "Goodbye! I'll restart from the beginning."
            self.add_chat_message(goodbye_msg, message_type="bot", use_typing=True)
            QTimer.singleShot(1000, self.reset_scenario)
            return

        # Handle text edit mode
        is_text_edit_mode = (hasattr(current_tab, 'text_edit_mode') and current_tab.text_edit_mode) or getattr(self, 'global_text_edit_mode', False)
        
        if is_text_edit_mode:
            self.add_chat_message(text, is_user=True)
            
            # Get input count and current progress
            input_count = getattr(current_tab, 'input_count', 1)
            input_received = getattr(current_tab, 'input_received', 0)
            collected_inputs = getattr(current_tab, 'collected_inputs', [])
            
            # Add current input to collection
            collected_inputs.append(text)
            input_received += 1
            current_tab.input_received = input_received
            current_tab.collected_inputs = collected_inputs
            
            print(f"Received input {input_received}/{input_count}: {text}")
            
            # Check if we need more inputs
            if input_received < input_count:
                # Ask for next input
                if current_tab.preferred_language == "ar":
                    next_prompt = f"من فضلك اكتب الكلمة التالية ({input_received + 1}/{input_count}):"
                    placeholder_text = f"الكلمة رقم {input_received + 1}..."
                else:
                    next_prompt = f"Please type the next word ({input_received + 1}/{input_count}):"
                    placeholder_text = f"Word #{input_received + 1}..."
                
                # Show prompt for next input
                self.add_chat_message(next_prompt, message_type="bot", use_typing=True)
                
                # Update placeholder after a short delay
                QTimer.singleShot(1000, lambda: self.input_field.setPlaceholderText(placeholder_text))
                return
            else:
                # We have all inputs, now process them
                print(f"All {input_count} inputs collected: {collected_inputs}")
                
                # Reset text edit mode flags
                current_tab.text_edit_mode = False
                if hasattr(self, 'global_text_edit_mode'):
                    self.global_text_edit_mode = False
                
                # Store the collected inputs for word replacement
                current_tab.collected_words = collected_inputs
                
                # Reset input field placeholder
                self.input_field.setPlaceholderText("")
                
                # Get step information to show Agent message
                current_step_row = getattr(current_tab, 'current_step_row', None)
                current_headers = getattr(current_tab, 'current_headers', None)
                
                if current_step_row and current_headers:
                    # Show appropriate Agent message based on language
                    # Try different column names for agent messages
                    agent_col = None
                    if current_tab.preferred_language == "ar":
                        # Try Arabic columns first
                        for col_name in ["Agent_Message_ar", "Agent_Question_ar", "Agent_Response_ar"]:
                            if col_name in current_headers:
                                agent_col = col_name
                                break
                    
                    # If no Arabic column found, try English
                    if not agent_col:
                        for col_name in ["Agent_Message", "Agent_Question", "Agent_Response"]:
                            if col_name in current_headers:
                                agent_col = col_name
                                break
                    
                    if agent_col:
                        agent_idx = current_headers.index(agent_col)
                        agent_msg = self.current_sheet.cell(row=current_step_row, column=agent_idx + 1).value
                        if agent_msg:
                            # Replace collected words in the agent message
                            agent_msg = str(agent_msg)
                            
                            # First, process any calculation variables
                            agent_msg = self.process_calculation_variables(agent_msg, collected_inputs)
                            
                            # Then replace regular word variables
                            for i, word in enumerate(collected_inputs, 1):
                                agent_msg = agent_msg.replace(f"{{word{i}}}", word)
                                agent_msg = agent_msg.replace(f"{{Word{i}}}", word)
                                agent_msg = agent_msg.replace(f"{{WORD{i}}}", word.upper())
                            
                            # Apply text formatting for better display
                            agent_msg = self.apply_text_formatting(agent_msg)
                            
                            print(f"✅ Showing agent message: {agent_msg}")
                            self.add_chat_message(agent_msg, message_type="bot", use_typing=True)
                        else:
                            print(f"⚠️ Agent message column '{agent_col}' is empty")
                    else:
                        print(f"❌ No agent message column found in headers: {current_headers}")
                    
                    # Load final message to customer reply area  
                    final_msg_col = "Final_Message_to_Customer_ar" if current_tab.preferred_language == "ar" and "Final_Message_to_Customer_ar" in current_headers else "Final_Message_to_Customer"
                    if final_msg_col in current_headers:
                        msg_idx = current_headers.index(final_msg_col)
                        final_msg = self.current_sheet.cell(row=current_step_row, column=msg_idx + 1).value
                        if final_msg:
                            # Replace collected words in the final message
                            final_msg = str(final_msg)
                            
                            # First, process any calculation variables
                            final_msg = self.process_calculation_variables(final_msg, collected_inputs)
                            
                            # Then replace regular word variables
                            for i, word in enumerate(collected_inputs, 1):
                                final_msg = final_msg.replace(f"{{word{i}}}", word)
                                final_msg = final_msg.replace(f"{{Word{i}}}", word)
                                final_msg = final_msg.replace(f"{{WORD{i}}}", word.upper())
                            
                            # Replace name variables before showing
                            final_msg = self.replace_name_variables(final_msg, current_tab)
                            
                            # Apply text formatting for better display
                            final_msg = self.apply_text_formatting(final_msg)
                            
                            try:
                                font_manager = get_font_manager()
                                is_arabic = font_manager.is_arabic_text(final_msg)
                                reply_font = font_manager.get_font(
                                    size=14,
                                    bold=self.client_reply.font().bold(),
                                    for_arabic=is_arabic
                                )
                                self.client_reply.setFont(reply_font)
                            except Exception as e:
                                print(f"Reply font error: {e}")
                                
                            self.client_reply.setText(final_msg)
                            
                            # Copy to clipboard automatically
                            clipboard = QApplication.clipboard()
                            clipboard.setText(final_msg)
                
                return
            
        # Regular message handling
        self.add_chat_message(text, is_user=True)
        self.process_user_message(text)

    def process_user_message(self, message):
        """Process user message and find matching response"""
        current_tab = self.get_current_chat_tab()
        if not current_tab:
            return
            
        msg_lower = message.lower()
        
        # Search in preferred language first
        matched = None
        preferred_lang_map = self.keyword_map.get(current_tab.preferred_language, {})
        for keyword in preferred_lang_map:
            if keyword in msg_lower:
                matched = preferred_lang_map[keyword]
                break
                
        if not matched:
            for word in msg_lower.split():
                if word in preferred_lang_map:
                    matched = preferred_lang_map[word]
                    break
        
        # Try other language as fallback
        if not matched:
            other_lang = 'en' if current_tab.preferred_language == 'ar' else 'ar'
            other_lang_map = self.keyword_map.get(other_lang, {})
            for keyword in other_lang_map:
                if keyword in msg_lower:
                    matched = other_lang_map[keyword]
                    break
                    
            if not matched:
                for word in msg_lower.split():
                    if word in other_lang_map:
                        matched = other_lang_map[word]
                        break
                    
        if matched:
            # Use preferred language for the response
            question = self.get_localized_response(matched, "question", current_tab)
            self.add_chat_message(question, message_type="bot", use_typing=True)
            self.add_action_buttons(matched)
            
            # Show final message if available
            final_message = self.get_localized_response(matched, "final_message", current_tab)
            if final_message and str(final_message).strip():
                try:
                    font_manager = get_font_manager()
                    is_arabic = current_tab.preferred_language == 'ar'
                    reply_font = font_manager.get_font(
                        size=14,
                        bold=self.client_reply.font().bold(),
                        for_arabic=is_arabic
                    )
                    self.client_reply.setFont(reply_font)
                except Exception as e:
                    print(f"Reply font error: {e}")
                self.client_reply.setText(final_message)
        else:
            no_match_msg = "No matching scenario found. Try different keywords." if current_tab.preferred_language == "en" else "لم يتم العثور على سيناريو مطابق. جرب كلمات مفتاحية مختلفة."
            self.add_chat_message(no_match_msg, message_type="notification")

    def get_localized_response(self, matched_data, field_type, current_tab):
        """Get response in preferred language"""
        if field_type == "question":
            # Get question from the matched data structure based on preferred language
            if current_tab.preferred_language == "ar":
                # Get from Arabic keyword map
                ar_keywords = list(self.keyword_map['ar'].keys())
                if ar_keywords:
                    # Find the Arabic version of this scenario
                    for ar_keyword in ar_keywords:
                        ar_data = self.keyword_map['ar'][ar_keyword]
                        # Check if same scenario (same targets)
                        if ar_data.get('targets') == matched_data.get('targets'):
                            question = self.replace_name_variables(ar_data.get('question', ''), current_tab)
                            return self.apply_text_formatting(question)
            else:
                # Get from English keyword map
                en_keywords = list(self.keyword_map['en'].keys())
                if en_keywords:
                    # Find the English version of this scenario
                    for en_keyword in en_keywords:
                        en_data = self.keyword_map['en'][en_keyword]
                        # Check if same scenario (same targets)
                        if en_data.get('targets') == matched_data.get('targets'):
                            question = self.replace_name_variables(en_data.get('question', ''), current_tab)
                            return self.apply_text_formatting(question)
            
            # Fallback to original question
            fallback_question = self.replace_name_variables(matched_data.get('question', ''), current_tab)
            return self.apply_text_formatting(fallback_question)
            
        elif field_type == "final_message":
            # Get final message based on preferred language
            if current_tab.preferred_language == "ar":
                # Try to find Arabic version from Arabic keyword map
                ar_keywords = list(self.keyword_map.get('ar', {}).keys())
                for ar_keyword in ar_keywords:
                    ar_data = self.keyword_map['ar'][ar_keyword]
                    # Check if same scenario (same targets)
                    if ar_data.get('targets') == matched_data.get('targets'):
                        final_msg = ar_data.get('final_message', '')
                        if final_msg and str(final_msg).strip() and str(final_msg).strip() not in ['None', 'none', '']:
                            formatted_msg = self.replace_name_variables(str(final_msg), current_tab)
                            return self.apply_text_formatting(formatted_msg)
                        break
            else:
                # Try to find English version from English keyword map
                en_keywords = list(self.keyword_map.get('en', {}).keys())
                for en_keyword in en_keywords:
                    en_data = self.keyword_map['en'][en_keyword]
                    # Check if same scenario (same targets)
                    if en_data.get('targets') == matched_data.get('targets'):
                        final_msg = en_data.get('final_message', '')
                        if final_msg and str(final_msg).strip() and str(final_msg).strip() not in ['None', 'none', '']:
                            formatted_msg = self.replace_name_variables(str(final_msg), current_tab)
                            return self.apply_text_formatting(formatted_msg)
                        break
            
            # Fallback to original final message
            final_msg = matched_data.get('final_message', '')
            if final_msg and str(final_msg).strip() and str(final_msg).strip() not in ['None', 'none', '']:
                formatted_msg = self.replace_name_variables(str(final_msg), current_tab)
                return self.apply_text_formatting(formatted_msg)
            return ""
            
        return ""

    def add_action_buttons(self, matched_data):
        """Add interactive buttons to chat"""
        current_tab = self.get_current_chat_tab()
        if not current_tab:
            return
            
        # Remove the stretch from the end
        current_tab.chat_layout.takeAt(current_tab.chat_layout.count() - 1)
        
        # Create button container
        button_container = QWidget()
        button_layout = QVBoxLayout()
        button_layout.setContentsMargins(15, 8, 5, 8)
        button_layout.setSpacing(6)

        buttons_to_animate = []
        max_button_width = 0

        for btn_key in ['Button_1', 'Button_2', 'Button_3', 'Button_4']:
            if btn_key in matched_data['buttons'] and matched_data['buttons'][btn_key]:
                # Get button text in preferred language
                btn_text = self.get_button_text_in_preferred_language(matched_data, btn_key, current_tab)
                target_key = f"{btn_key}_Target"

                # Check for goodbye button
                goodbye_words = ["بااااي", "باي", "bye", "goodbye"]
                is_goodbye = any(word in btn_text.lower() for word in goodbye_words)

                button = FadeInButton(btn_text)
                button.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
                button.setMaximumWidth(200)
                
                # Use FontManager for appropriate font
                try:
                    font_manager = get_font_manager()
                    button.setStyleSheet(f"""
                        QPushButton {{
                            background: {PRIMARY_COLOR};
                            border: none;
                            border-radius: 10px;
                            color: #ffffff;
                            font-weight: bold;
                            font-size: 14px;
                            padding: 10px 12px;
                            text-align: center;
                            min-height: 28px;
                            letter-spacing: 0.05px;
                            line-height: 1.4;
                        }}
                        QPushButton:hover {{
                            background: {SECONDARY_COLOR};
                            transform: translateY(-1px);
                        }}
                        QPushButton:pressed {{
                            background: {DARK_COLOR};
                            transform: translateY(0px);
                        }}
                    """)
                    font_manager.apply_font_to_widget(button, size=14, bold=True, text=btn_text)
                except Exception as e:
                    print(f"Button font error: {e}")

                if is_goodbye:
                    button.clicked.connect(partial(self.handle_goodbye_button, btn_text))
                elif target_key in matched_data['targets'] and matched_data['targets'][target_key]:
                    target = matched_data['targets'][target_key]
                    button.clicked.connect(partial(self.navigate_scenario, target))
                else:
                    continue

                button_layout.addWidget(button, 0, Qt.AlignRight)
                buttons_to_animate.append(button)
                
                try:
                    w = button.sizeHint().width()
                    if w > max_button_width:
                        max_button_width = w
                except Exception:
                    pass

        # Normalize widths
        try:
            if buttons_to_animate and max_button_width > 0:
                uniform_w = int(max_button_width)
                for b in buttons_to_animate:
                    b.setMinimumWidth(uniform_w)
                    b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Minimum)
        except Exception:
            pass

        button_container.setLayout(button_layout)
        current_tab.chat_layout.addWidget(button_container)

        # Add stretch back
        current_tab.chat_layout.addStretch()

        # Apply fade in effect on buttons with gradual delay
        delays = [200, 400, 600, 800]
        for i, button in enumerate(buttons_to_animate):
            delay = delays[i] if i < len(delays) else 800 + (i-3) * 200
            button.show_with_fade(delay)

        # Scroll to bottom
        QTimer.singleShot(100, self.scroll_to_bottom)

    def get_button_text_in_preferred_language(self, matched_data, btn_key, current_tab):
        """Get button text in user's preferred language"""
        if current_tab.preferred_language == "ar":
            # Get from Arabic keyword map
            ar_keywords = list(self.keyword_map['ar'].keys())
            if ar_keywords:
                # Find the Arabic version of this scenario
                for ar_keyword in ar_keywords:
                    ar_data = self.keyword_map['ar'][ar_keyword]
                    # Check if same scenario (same targets)
                    if ar_data.get('targets') == matched_data.get('targets'):
                        ar_buttons = ar_data.get('buttons', {})
                        if btn_key in ar_buttons and ar_buttons[btn_key]:
                            return ar_buttons[btn_key]
        else:
            # Get from English keyword map
            en_keywords = list(self.keyword_map['en'].keys())
            if en_keywords:
                # Find the English version of this scenario
                for en_keyword in en_keywords:
                    en_data = self.keyword_map['en'][en_keyword]
                    # Check if same scenario (same targets)
                    if en_data.get('targets') == matched_data.get('targets'):
                        en_buttons = en_data.get('buttons', {})
                        if btn_key in en_buttons and en_buttons[btn_key]:
                            return en_buttons[btn_key]
        
        # Fallback to original button text
        return matched_data['buttons'].get(btn_key, '')

    def handle_goodbye_button(self, btn_text):
        """Handle goodbye button click"""
        self.add_chat_message(btn_text, is_user=True)
        goodbye_msg = "وداعاً! سأعود للبداية." if self.detect_language(btn_text) == "ar" else "Goodbye! I'll restart from the beginning."
        self.add_chat_message(goodbye_msg, message_type="bot", use_typing=True)
        QTimer.singleShot(1000, self.reset_scenario)

    def detect_language(self, text):
        """Detect if text is Arabic or English"""
        font_manager = get_font_manager()
        return "ar" if font_manager.is_arabic_text(text) else "en"

    def navigate_scenario(self, target):
        """Navigate to a specific scenario sheet and load step"""
        target = str(target).strip()

        try:
            # Check for sheet name + step ID format
            if ':' in target or '-' in target:
                separator = ':' if ':' in target else '-'
                parts = target.split(separator, 1)
                
                if len(parts) == 2:
                    sheet_part = parts[0].strip()
                    step_part = parts[1].strip()
                    
                    if step_part.isdigit():
                        step_id = int(step_part)
                        
                        # Find matching sheet
                        sheet_part_upper = sheet_part.upper()
                        for sheet_name in self.workbook.sheetnames:
                            if sheet_name.upper() == sheet_part_upper:
                                self.current_sheet = self.workbook[sheet_name]
                                self.current_step_id = step_id
                                self.load_step_by_id(step_id)
                                return
                        
                        # Sheet not found
                        error_msg = f"Sheet '{sheet_part}' not found in: {self.workbook.sheetnames}"
                        self.add_chat_message(error_msg, message_type="system")
                        return

            # Check for sheet name match first
            target_upper = target.upper()
            for sheet_name in self.workbook.sheetnames:
                if sheet_name.upper() == target_upper:
                    self.current_sheet = self.workbook[sheet_name]
                    self.current_step_id = 1
                    self.load_step_by_id(1)
                    return

            # Check for step ID (in current sheet)
            if target.isdigit():
                if self.current_sheet:
                    self.current_step_id = int(target)
                    self.load_step_by_id(int(target))
                    return
                else:
                    self.add_chat_message("No active sheet. Please navigate to a sheet first.", message_type="system")
                    return

            # If no match found, show error
            error_msg = f"Target not found: '{target}' in sheets: {self.workbook.sheetnames}"
            self.add_chat_message(error_msg, message_type="system")

        except Exception as e:
            error_msg = f"Navigation error: {str(e)}"
            self.add_chat_message(error_msg, message_type="system")

    def load_step_by_id(self, step_id):
        """Load a specific step from the current sheet"""
        if not self.current_sheet:
            self.add_chat_message("No active scenario sheet", message_type="system")
            return

        headers = [cell.value for cell in self.current_sheet[1]]
        
        print(f"Loading step ID: {step_id} from sheet: {self.current_sheet.title}")

        try:
            step_id_col = headers.index("Step_ID") + 1 if "Step_ID" in headers else None
            if not step_id_col:
                self.add_chat_message("Step_ID column not found", message_type="system")
                return

            for row in range(2, self.current_sheet.max_row + 1):
                current_id = self.current_sheet.cell(row=row, column=step_id_col).value
                print(f"Checking row {row}: Step_ID = {current_id}")

                if str(current_id) == str(step_id):
                    self.load_step(row)
                    self.current_step_id = step_id
                    print(f"Successfully loaded step ID: {step_id} from row: {row}")
                    return

            self.add_chat_message(f"Step ID {step_id} not found", message_type="system")
        except Exception as e:
            self.add_chat_message(f"Error loading step: {str(e)}", message_type="system")

    def load_step(self, row):
        """Load step content from Excel row"""
        try:
            sheet = self.current_sheet
            headers = [cell.value for cell in sheet[1]]
            current_tab = self.get_current_chat_tab()

            # Check if this step has text edit mode enabled FIRST
            is_text_edit_mode = self.check_if_text_edit_mode(row, headers)
            
            # Only show Agent Question if NOT in text edit mode
            if not is_text_edit_mode:
                # Load question - use tab's preferred language
                question_col = "Agent_Question_ar" if current_tab.preferred_language == "ar" and "Agent_Question_ar" in headers else "Agent_Question"
                if question_col in headers:
                    q_idx = headers.index(question_col)
                    question = sheet.cell(row=row, column=q_idx + 1).value
                    if question:
                        # Replace name variables before showing
                        question = self.replace_name_variables(question, current_tab)
                        self.add_chat_message(question, message_type="bot", use_typing=True)

            # Load image(s) if available - supports multiple images separated by comma
            image_col = "Image_Path"
            if image_col in headers:
                print(f"Found Image_Path column in headers")
                img_idx = headers.index(image_col)
                image_paths_raw = sheet.cell(row=row, column=img_idx + 1).value
                print(f"Image path(s) from Excel: {image_paths_raw}")
                if image_paths_raw:
                    # Split by comma or semicolon to support multiple images
                    image_paths = [path.strip() for path in str(image_paths_raw).replace(';', ',').split(',') if path.strip()]
                    print(f"Found {len(image_paths)} image(s) to load")
                    
                    for i, image_path in enumerate(image_paths):
                        print(f"Processing image {i+1}/{len(image_paths)}: {image_path}")
                        # Convert relative path to absolute if needed
                        if not os.path.isabs(image_path):
                            # Assume images are in same directory as script or in 'images' subfolder
                            base_dir = os.path.dirname(os.path.abspath(__file__))
                            image_path = os.path.join(base_dir, "images", image_path)
                            print(f"Converted to absolute path: {image_path}")
                        
                        # Add delay for each image: 400ms base + 700ms for each additional image to prevent interference
                        delay = 400 + (i * 700)  # First image at 400ms, second at 1100ms, etc.
                        QTimer.singleShot(delay, lambda path=image_path: self.add_image_message(path))
                    
                    # Calculate when to show buttons (after all images have appeared + fade in time)
                    last_image_delay = 400 + ((len(image_paths) - 1) * 700) + 600  # +600ms for fade in
                    QTimer.singleShot(last_image_delay + 200, lambda: self.check_text_edit_or_buttons(row, headers))
                    print(f"Text edit check or buttons will appear after {last_image_delay + 200}ms")
                else:
                    print("No image path specified in Excel")
                    # Check for text edit mode or show buttons immediately if no images
                    self.check_text_edit_or_buttons(row, headers)
            else:
                print("Image_Path column not found in headers")
                # Check for text edit mode or show buttons immediately if no Image_Path column
                self.check_text_edit_or_buttons(row, headers)

            # Load final message - use tab's preferred language
            final_msg_col = "Final_Message_to_Customer_ar" if current_tab.preferred_language == "ar" and "Final_Message_to_Customer_ar" in headers else "Final_Message_to_Customer"
            if final_msg_col in headers:
                msg_idx = headers.index(final_msg_col)
                final_msg = sheet.cell(row=row, column=msg_idx + 1).value
                if final_msg:
                    # Replace name variables before showing
                    final_msg = self.replace_name_variables(str(final_msg), current_tab)
                    
                    try:
                        font_manager = get_font_manager()
                        is_arabic = font_manager.is_arabic_text(final_msg)
                        reply_font = font_manager.get_font(
                            size=14,
                            bold=self.client_reply.font().bold(),
                            for_arabic=is_arabic
                        )
                        self.client_reply.setFont(reply_font)
                    except Exception as e:
                        print(f"Reply font error: {e}")
                        
                    self.client_reply.setText(final_msg)
                    
                    # Copy to clipboard automatically
                    clipboard = QApplication.clipboard()
                    clipboard.setText(final_msg)
                    
        except Exception as e:
            self.add_chat_message(f"Failed to load step: {str(e)}", message_type="system")

    def check_if_text_edit_mode(self, row, headers):
        """Check if a step has text edit mode enabled"""
        try:
            # Check if text edit mode is enabled - support multiple column names
            text_edit_col = None
            possible_edit_cols = ["Text_Edit_Mode", "text_edit_mode", "input_count"]
            
            for col_name in possible_edit_cols:
                if col_name in headers:
                    text_edit_col = col_name
                    break
            
            if text_edit_col:
                edit_idx = headers.index(text_edit_col)
                edit_mode = self.current_sheet.cell(row=row, column=edit_idx + 1).value
                
                # Check if value indicates text edit mode is enabled
                if edit_mode:
                    if str(edit_mode).lower() in ['1', 'true', 'yes', 'نعم']:
                        return True
                    elif isinstance(edit_mode, (int, float)) and edit_mode > 0:
                        return True
            
            return False
            
        except Exception as e:
            print(f"Error checking text edit mode: {e}")
            return False

    def check_text_edit_or_buttons(self, row, headers):
        """Check if text edit mode is enabled, otherwise show buttons"""
        try:
            print(f"🔍 check_text_edit_or_buttons called for row {row}")
            
            # Check if text edit mode is enabled - support multiple column names
            text_edit_col = None
            possible_edit_cols = ["Text_Edit_Mode", "text_edit_mode", "input_count"]
            
            for col_name in possible_edit_cols:
                if col_name in headers:
                    text_edit_col = col_name
                    print(f"✅ Found text edit column: {text_edit_col}")
                    break
            
            if text_edit_col:
                edit_idx = headers.index(text_edit_col)
                edit_mode = self.current_sheet.cell(row=row, column=edit_idx + 1).value
                print(f"📊 {text_edit_col} value: {edit_mode} (type: {type(edit_mode)})")
                
                # Check if value indicates text edit mode is enabled
                is_enabled = False
                if edit_mode:
                    if str(edit_mode).lower() in ['1', 'true', 'yes', 'نعم']:
                        is_enabled = True
                    elif isinstance(edit_mode, (int, float)) and edit_mode > 0:
                        is_enabled = True
                
                if is_enabled:
                    print(f"🚀 Text edit mode is ENABLED - calling handle_text_edit_mode")
                    # Activate text edit mode
                    self.handle_text_edit_mode(row, headers)
                    return
                else:
                    print(f"❌ Text edit mode is DISABLED or invalid value: {edit_mode}")
            else:
                print(f"❌ No text edit column found in headers: {headers}")
            
            # If no text edit mode, show normal buttons
            print(f"🔘 Showing normal buttons instead")
            self.load_step_buttons(row, headers)
            
        except Exception as e:
            print(f"💥 Error in check_text_edit_or_buttons: {str(e)}")
            # Fallback to normal buttons
            self.load_step_buttons(row, headers)

    def add_image_message(self, image_path):
        """Add image to chat"""
        try:
            print(f"Attempting to load image: {image_path}")
            current_tab = self.get_current_chat_tab()
            if not current_tab:
                print("No current tab found")
                return
                
            if os.path.exists(image_path):
                print(f"Image file exists: {image_path}")
                # Remove the stretch from the end
                current_tab.chat_layout.takeAt(current_tab.chat_layout.count() - 1)
                
                # Create simple image container without styling
                image_container = QWidget()
                image_container.setStyleSheet("""
                    QWidget {
                        background: transparent; 
                        border: none;
                    }
                """)
                image_container.setAttribute(Qt.WA_TranslucentBackground, True)
                image_container.raise_()  # Bring to front
                
                image_layout = QVBoxLayout()
                image_layout.setContentsMargins(3, 3, 3, 3)  # Match chat bubble margins
                
                # Create image label
                image_label = QLabel()
                pixmap = QPixmap(image_path)
                
                if pixmap.isNull():
                    print(f"Failed to load pixmap from: {image_path}")
                    return
                
                print(f"Original image size: {pixmap.width()}x{pixmap.height()}")
                
                # Scale image to fit chat area
                max_width = MAX_IMAGE_WIDTH
                max_height = MAX_IMAGE_HEIGHT
                
                # Scale image maintaining aspect ratio
                if pixmap.width() > max_width or pixmap.height() > max_height:
                    pixmap = pixmap.scaled(max_width, max_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    print(f"Scaled image to fit within {max_width}x{max_height}")
                else:
                    print("Image size is within limits, no scaling needed")
                
                image_label.setPixmap(pixmap)
                image_label.setAlignment(Qt.AlignCenter)
                # Remove all styling - no borders, background, or padding + ensure proper stacking
                image_label.setStyleSheet("""
                    QLabel {
                        border: none;
                        background: transparent;
                        padding: 0px;
                        margin: 0px;
                    }
                """)
                image_label.setAttribute(Qt.WA_TranslucentBackground, True)
                image_label.raise_()  # Bring image to front
                
                # Set initial opacity to 0 for fade in effect
                opacity_effect = QGraphicsOpacityEffect()
                opacity_effect.setOpacity(0.0)  # Start completely transparent
                image_label.setGraphicsEffect(opacity_effect)
                
                # Ensure proper widget hierarchy and visibility
                image_label.setParent(image_container)
                image_label.setAttribute(Qt.WA_OpaquePaintEvent, False)
                
                image_layout.addWidget(image_label)
                
                # Add a small spacer for better visual separation when multiple images
                spacer = QWidget()
                spacer.setFixedHeight(3)  # Consistent spacing with regular messages
                spacer.setStyleSheet("background: transparent;")
                image_layout.addWidget(spacer)
                
                image_container.setLayout(image_layout)
                
                # Insert image container into layout and ensure proper stacking
                current_tab.chat_layout.addWidget(image_container)
                image_container.show()  # Explicitly show the container
                image_label.show()      # Explicitly show the label
                
                # Ensure the image container is on top
                image_container.raise_()
                
                # Add a unique identifier to prevent interference between multiple images
                image_label.image_id = f"image_{id(image_label)}"
                print(f"Processing image with ID: {image_label.image_id}")
                
                # Apply fade in effect immediately (the image is already transparent)
                self.apply_fade_in_effect(image_label)
                
                # Add stretch back
                current_tab.chat_layout.addStretch()
                
                # Scroll to bottom and ensure images are visible
                QTimer.singleShot(100, self.scroll_to_bottom)
                QTimer.singleShot(200, current_tab.ensure_images_visible)
                QTimer.singleShot(300, lambda: image_container.raise_())  # Additional assurance
                print("Image added successfully to chat")
                
            else:
                print(f"Image file not found: {image_path}")
                # Try alternative paths
                base_dir = os.path.dirname(os.path.abspath(__file__))
                alt_paths = [
                    os.path.join(base_dir, image_path),
                    os.path.join(base_dir, "images", os.path.basename(image_path)),
                    os.path.join(base_dir, os.path.basename(image_path))
                ]
                
                for alt_path in alt_paths:
                    print(f"Trying alternative path: {alt_path}")
                    if os.path.exists(alt_path):
                        print(f"Found image at alternative path: {alt_path}")
                        self.add_image_message(alt_path)  # Recursive call with correct path
                        return
                
                print("Image not found in any alternative paths")
                
        except Exception as e:
            print(f"Error loading image: {e}")
            import traceback
            traceback.print_exc()

    def apply_fade_in_effect(self, image_label):
        """Apply fade in effect to image using QPropertyAnimation"""
        try:
            # Get the existing opacity effect
            opacity_effect = image_label.graphicsEffect()
            if not opacity_effect:
                print("No opacity effect found, creating new one")
                opacity_effect = QGraphicsOpacityEffect()
                opacity_effect.setOpacity(0.0)
                image_label.setGraphicsEffect(opacity_effect)
            
            # Create animation
            fade_animation = QPropertyAnimation(opacity_effect, b"opacity")  # Create unique animation
            fade_animation.setDuration(500)  # Shorter duration to avoid overlap
            fade_animation.setStartValue(0.0)  # Start transparent
            fade_animation.setEndValue(1.0)   # End fully opaque
            fade_animation.setEasingCurve(QEasingCurve.OutCubic)  # Smooth easing
            
            # Save animation reference in the image itself to prevent deletion
            image_label.fade_animation = fade_animation
            
            # Add callback to ensure opacity stays at 1.0
            def lock_opacity():
                try:
                    if opacity_effect and opacity_effect.opacity() < 1.0:
                        opacity_effect.setOpacity(1.0)
                    # Ensure image stays in foreground after animation
                    if hasattr(image_label, 'parent') and image_label.parent():
                        image_label.parent().raise_()
                        image_label.raise_()
                    # Clean up animation reference to prevent overlap
                    if hasattr(image_label, 'fade_animation'):
                        delattr(image_label, 'fade_animation')
                    print(f"Image {getattr(image_label, 'image_id', 'unknown')} opacity locked to 1.0 and raised to front")
                except Exception as e:
                    print(f"Error in lock_opacity: {e}")
            
            fade_animation.finished.connect(lock_opacity)
            
            # Start animation
            fade_animation.start()
            print("Fade in animation started for image")
            
        except Exception as e:
            print(f"Error applying fade in effect: {e}")
            # Fallback: just show the image immediately
            try:
                if hasattr(image_label, 'graphicsEffect') and image_label.graphicsEffect():
                    image_label.graphicsEffect().setOpacity(1.0)
            except:
                pass

    def handle_text_edit_mode(self, row, headers):
        """Handle text editing mode - prompts user for text and provides edited version"""
        try:
            print(f"🎯 handle_text_edit_mode called for row {row}")
            
            current_tab = self.get_current_chat_tab()
            if not current_tab:
                print(f"❌ No current tab found")
                return
            
            print(f"✅ Current tab found: {current_tab}")
            
            # Check for valid text edit mode
            text_edit_col = None
            possible_edit_cols = ["Text_Edit_Mode", "text_edit_mode", "input_count"]
            
            for col_name in possible_edit_cols:
                if col_name in headers:
                    text_edit_col = col_name
                    break
            
            if not text_edit_col:
                print(f"❌ Text edit column not found in headers: {headers}")
                return
                
            edit_idx = headers.index(text_edit_col)
            edit_mode = self.current_sheet.cell(row=row, column=edit_idx + 1).value
            
            # Verify text edit mode is actually enabled
            is_enabled = False
            if edit_mode:
                if str(edit_mode).lower() in ['1', 'true', 'yes', 'نعم']:
                    is_enabled = True
                elif isinstance(edit_mode, (int, float)) and edit_mode > 0:
                    is_enabled = True
            
            if not is_enabled:
                print(f"❌ Edit mode verification failed: {edit_mode}")
                return
                
            # Get input count from Excel - how many inputs to expect
            input_count = 1  # Default to 1 input
            input_count_col = None
            possible_count_cols = ["Input_Count", "input_count", "InputCount"]
            
            for col_name in possible_count_cols:
                if col_name in headers:
                    input_count_col = col_name
                    break
            
            if input_count_col:
                print(f"✅ Found input count column: {input_count_col}")
                count_idx = headers.index(input_count_col)
                excel_count = self.current_sheet.cell(row=row, column=count_idx + 1).value
                print(f"📊 Raw {input_count_col} value from Excel: {excel_count} (type: {type(excel_count)})")
                
                if excel_count:
                    if isinstance(excel_count, (int, float)) and excel_count > 0:
                        input_count = int(excel_count)
                        print(f"✅ Found input count in Excel: {input_count}")
                    elif str(excel_count).isdigit():
                        input_count = int(excel_count)
                        print(f"✅ Found input count in Excel: {input_count}")
                    else:
                        print(f"⚠️ Input count value in Excel: {excel_count} (using default: 1)")
                else:
                    print(f"⚠️ Empty input count value in Excel (using default: 1)")
            else:
                print(f"❌ Input count column not found in Excel headers: {headers}")
                print("Using default input count: 1")
                
            # Get edit prompt and rules from Excel
            prompt_col_ar = "Edit_Prompt_ar" if "Edit_Prompt_ar" in headers else None
            prompt_col_en = "Edit_Prompt" if "Edit_Prompt" in headers else None
            rules_col_ar = "Edit_Rules_ar" if "Edit_Rules_ar" in headers else None
            rules_col_en = "Edit_Rules" if "Edit_Rules" in headers else None
            
            # Select language-appropriate columns
            if current_tab.preferred_language == "ar":
                prompt_col = prompt_col_ar if prompt_col_ar else prompt_col_en
                rules_col = rules_col_ar if rules_col_ar else rules_col_en
            else:
                prompt_col = prompt_col_en if prompt_col_en else prompt_col_ar
                rules_col = rules_col_en if rules_col_en else rules_col_ar
            
            # Get prompt and rules text
            prompt_text = ""
            edit_rules = ""
            
            if prompt_col:
                prompt_idx = headers.index(prompt_col)
                prompt_text = self.current_sheet.cell(row=row, column=prompt_idx + 1).value
                if prompt_text:
                    prompt_text = str(prompt_text)
            
            if rules_col:
                rules_idx = headers.index(rules_col)
                edit_rules = self.current_sheet.cell(row=row, column=rules_idx + 1).value
                if edit_rules:
                    edit_rules = str(edit_rules)
            
            # Activate text edit mode for this tab
            current_tab.text_edit_mode = True
            current_tab.edit_prompt = prompt_text
            current_tab.edit_rules = edit_rules
            current_tab.current_step_row = row
            current_tab.current_headers = headers
            current_tab.input_count = input_count
            current_tab.input_received = 0  # Track how many inputs received so far
            current_tab.collected_inputs = []  # Store all inputs
            
            # Also set a global flag as backup
            self.global_text_edit_mode = True
            self.global_edit_rules = edit_rules
            self.global_current_tab = current_tab
            
            # Update input field placeholder to guide user
            if current_tab.preferred_language == "ar":
                if input_count > 1:
                    placeholder_text = f"اكتب الكلمة الأولى ({current_tab.input_received + 1}/{input_count})..."
                    # Add explanatory message about collecting words
                    if not prompt_text:  # Only if no custom prompt
                        explanation = f"نقدر نكتب دلوقتي اول ادخال وندوس enter "
                        self.add_chat_message(explanation, message_type="bot", use_typing=True)
                else:
                    placeholder_text = "اكتب النص المطلوب تعديله..."
            else:
                if input_count > 1:
                    placeholder_text = f"Type first word ({current_tab.input_received + 1}/{input_count})..."
                    # Add explanatory message about collecting words  
                    if not prompt_text:  # Only if no custom prompt
                        explanation = f"You can now type the first input and press enter"
                        self.add_chat_message(explanation, message_type="bot", use_typing=True)
                else:
                    placeholder_text = "Type text to edit..."
            
            self.input_field.setPlaceholderText(placeholder_text)
            
            # Show custom prompt if available
            if prompt_text:
                self.add_chat_message(prompt_text, message_type="bot", use_typing=True)
            
            print(f"✅ Text edit mode activated successfully with {input_count} expected inputs")
            
        except Exception as e:
            print(f"Error in handle_text_edit_mode: {str(e)}")
            self.add_chat_message("حدث خطأ في نظام تعديل النصوص", message_type="system")

    def load_step_buttons(self, row, headers):
        """Load buttons for a step"""
        try:
            sheet = self.current_sheet
            current_tab = self.get_current_chat_tab()
            btn_data = {"buttons": {}, "targets": {}}
            
            for i in range(1, 5):
                btn_col = f"Button_{i}_ar" if current_tab.preferred_language == "ar" and f"Button_{i}_ar" in headers else f"Button_{i}"
                target_col = f"Button_{i}_Target"
                
                if btn_col in headers and target_col in headers:
                    btn_idx = headers.index(btn_col)
                    target_idx = headers.index(target_col)
                    
                    btn_text = sheet.cell(row=row, column=btn_idx + 1).value
                    btn_target = sheet.cell(row=row, column=target_idx + 1).value
                    
                    if not btn_text and current_tab.preferred_language == "ar":
                        eng_btn_col = f"Button_{i}"
                        if eng_btn_col in headers:
                            eng_btn_idx = headers.index(eng_btn_col)
                            btn_text = sheet.cell(row=row, column=eng_btn_idx + 1).value
                    
                    if btn_text and btn_target:
                        btn_data['buttons'][f"Button_{i}"] = str(btn_text)
                        btn_data['targets'][f"Button_{i}_Target"] = str(btn_target)

            if any(btn_data['buttons'].values()):
                self.add_action_buttons(btn_data)
                
        except Exception as e:
            print(f"Error loading step buttons: {e}")
            self.add_chat_message(f"Error loading step buttons: {str(e)}", message_type="system")

    def replace_name_variables(self, text, current_tab=None):
        """Replace name variables in text using appropriate names"""
        if not current_tab:
            current_tab = self.get_current_chat_tab()
            
        if current_tab and text:
            text = str(text)
            
            # Replace {name} with Arabic name if available
            if current_tab.user_name and isinstance(current_tab.user_name, str):
                text = text.replace("{name}", current_tab.user_name)
                text = text.replace("{NAME}", current_tab.user_name.upper())
            
            # Replace {name1} with English name if available, otherwise Arabic name
            name_for_name1 = ""
            if current_tab.user_name_en and isinstance(current_tab.user_name_en, str):
                name_for_name1 = current_tab.user_name_en
            elif current_tab.user_name and isinstance(current_tab.user_name, str):
                name_for_name1 = current_tab.user_name
                
            if name_for_name1:
                text = text.replace("{name1}", name_for_name1)
                text = text.replace("{NAME1}", name_for_name1.upper())
                
        return text

    def analyze_system_data(self):
        """Analyze system data using rules from Data_Analysis sheet"""
        print("🔍 Analysis button clicked!")
        
        current_tab = self.get_current_chat_tab()
        if not current_tab:
            print("❌ No current tab found")
            return
            
        data = self.input_field.text().strip()
        print(f"📝 Input data: '{data}'")
        
        if not data:
            print("❌ No input data provided")
            if self.debug_mode:
                if current_tab.preferred_language == "ar":
                    self.add_chat_message("يرجى إدخال بيانات النظام للتحليل", message_type="ai_response")
                else:
                    self.add_chat_message("Please enter system data to analyze", message_type="ai_response")
            return
        
        # Show input data as notification bubble with language support (only if not from text edit mode)
        if not getattr(self, 'skip_analysis_notification', False):
            if current_tab.preferred_language == "ar":
                input_msg = f"📊 البيانات للتحليل: {data}"
            else:
                input_msg = f"📊 Data for Analysis: {data}"
            
            self.add_chat_message(input_msg, message_type="bot")
        
        try:
            print("🔄 Loading analysis rules...")
            # Load analysis rules from Excel
            analysis_rules = self.load_analysis_rules()
            if not analysis_rules:
                print("❌ No analysis rules loaded")
                return
                
            print("🔄 Parsing input data...")
            # Parse input data
            parsed_data = self.parse_system_data(data)
            print(f"📊 Parsed data: {parsed_data}")
                
            print("🔄 Finding matching rule...")
            # Find matching rule - enhanced for flexible keyword matching
            matched_rule = self.find_matching_rule(parsed_data, analysis_rules, original_input=data)
            
            if matched_rule:
                print(f"✅ Found matching rule: {matched_rule}")
                # Clear input field only after successful analysis
                self.input_field.clear()
                
                # Navigate to target scenario
                target = matched_rule.get('target', '')
                if target:
                    print(f"🎯 Navigating to target: {target}")
                    # Direct navigation without showing analysis report
                    self.navigate_scenario(target)
                else:
                    print("❌ No target specified in matched rule")
            else:
                print("❌ No matching rule found")
                # No matching rule found - no message shown
                pass
                
        except Exception as e:
            print(f"❌ Analysis error: {e}")
            import traceback
            traceback.print_exc()
            # Silent error handling - no message shown
            pass
        finally:
            # Reset the flag after analysis completion
            if hasattr(self, 'skip_analysis_notification'):
                self.skip_analysis_notification = False

    def load_analysis_rules(self):
        """Load analysis rules from Data_Analysis sheet"""
        try:
            workbook = self.workbook
            if 'Data_Analysis' not in workbook.sheetnames:
                print("❌ Data_Analysis sheet not found")
                return []
                
            sheet = workbook['Data_Analysis']
            headers = [cell.value for cell in sheet[1]]
            rules = []
            
            print(f"🔍 Available headers: {headers}")
            
            # Find Target column index with flexible matching
            target_col_index = None
            for i in range(len(headers) - 1, -1, -1):
                if headers[i]:
                    header_lower = str(headers[i]).lower()
                    print(f"🔍 Checking header [{i}]: '{headers[i]}' -> '{header_lower}'")
                    # Match variations of "target"
                    if any(keyword in header_lower for keyword in ['target', 'tareget', 'goto', 'navigate']):
                        target_col_index = i
                        print(f"✅ Found target column at index {i}: '{headers[i]}'")
                        break
            
            if target_col_index is None:
                print("❌ No target column found, using last column as default")
                target_col_index = len(headers) - 1
            
            print(f"📊 Loading rules from Data_Analysis sheet...")
            loaded_rules = 0
            
            for row_num in range(2, sheet.max_row + 1):
                row_data = [cell.value for cell in sheet[row_num]]
                
                # Skip empty rows
                if not row_data[0]:
                    continue
                    
                rule = {
                    'rule_id': row_data[0],
                    'conditions': {},
                    'target': row_data[target_col_index] if target_col_index < len(row_data) and row_data[target_col_index] else ''
                }
                
                # Map conditions to headers (skip first column and target column)
                for i in range(1, len(headers)):
                    if i == target_col_index:  # Skip target column
                        continue
                    if i < len(row_data) and row_data[i] is not None:
                        condition_value = str(row_data[i]).strip()
                        if condition_value and condition_value.lower() != 'any':
                            rule['conditions'][headers[i]] = condition_value
                            
                if rule['conditions'] or rule['target']:
                    rules.append(rule)
                    loaded_rules += 1
                    print(f"✅ Loaded rule {rule['rule_id']}: target='{rule['target']}', conditions={len(rule['conditions'])}")
            
            print(f"📊 Total rules loaded: {loaded_rules}")
            return rules
            
        except Exception as e:
            print(f"❌ Error loading analysis rules: {e}")
            import traceback
            traceback.print_exc()
            return []

    def parse_system_data(self, data):
        """Parse system data from text input - enhanced for SIM card and modem data"""
        try:
            parsed = {}
            lines = data.split('\n')
            current_section = None
            
            print(f"🔍 Parsing system data ({len(lines)} lines)...")
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Detect section headers (e.g., ---Basic Data---)
                if line.startswith('---') and line.endswith('---'):
                    current_section = line.replace('---', '').strip()
                    print(f"📁 Found section: {current_section}")
                    continue
                
                # Handle normal separated data
                if ':' in line or '\t' in line:
                    if '\t' in line:
                        parts = line.split('\t', 1)
                    else:
                        parts = line.split(':', 1)
                    
                    if len(parts) >= 2:
                        key = parts[0].strip()
                        value = parts[1].strip()
                        
                        # Clean up key names for better matching
                        key_clean = self._clean_key_name(key)
                        
                        # Add section prefix if available
                        if current_section:
                            section_clean = current_section.lower().replace(' ', '_')
                            full_key = f"{section_clean}_{key_clean}"
                        else:
                            full_key = key_clean
                        
                        # Store the processed value
                        if value:
                            parsed[full_key] = value
                            print(f"  ✅ {full_key}: {value}")
                        else:
                            parsed[full_key] = "empty"
                            print(f"  ⚪ {full_key}: empty")
                        
                        # Also store with original key for backward compatibility
                        if key != full_key:
                            parsed[key] = value if value else "empty"
                        
                        continue
                
                # Handle concatenated text without separators
                parsed_line = self._parse_concatenated_line(line)
                if parsed_line:
                    parsed.update(parsed_line)
            
            print(f"📊 Total parsed fields: {len(parsed)}")
            return parsed
            
        except Exception as e:
            print(f"Error parsing system data: {e}")
            return {}
    
    def _clean_key_name(self, key):
        """Clean key name for better matching"""
        import re
        # Remove quotes and parentheses
        key_clean = re.sub(r'["\(\)]', '', key)
        # Replace spaces and special chars with underscores
        key_clean = re.sub(r'[\s\-\.]+', '_', key_clean)
        # Convert to lowercase
        key_clean = key_clean.lower()
        # Remove trailing underscores
        key_clean = key_clean.strip('_')
        return key_clean
    
    def _parse_concatenated_line(self, line):
        """Parse concatenated text like 'Connection duration_V410 days 15 hours 5 minutes 48 seconds'"""
        import re
        parsed = {}
        
        try:
            # Define patterns for different data types
            patterns = [
                # Connection duration
                (r'Connection duration[_\s]*([^0-9]*?)(\d+\s*days?\s*\d+\s*hours?\s*\d+\s*minutes?\s*\d+\s*seconds?)', 'Connection duration'),
                
                # WLAN devices number
                (r'Connected WLAN devices[_\s]*\([^)]*\)[_\s]*(\d+)', 'Connected WLAN devices'),
                
                # WLAN status
                (r'WLAN\s*(?:2\.4GHZ|5GHZ)?\s*status[_\s]*\([^)]*\)[_\s]*(On|Off)', 'WLAN status'),
                
                # SSID name
                (r'SSID name[_\s]*(?:\([^)]*\))?[_\s]*([A-Za-z0-9_-]+)', 'SSID name'),
                
                # Connected devices 5GHZ
                (r'Connected WLAN devices[_\s]*\(5GHZ\)[_\s]*\([^)]*\)[_\s]*(\d+)', 'Connected WLAN devices (5GHZ)'),
                
                # Connected Ethernet devices
                (r'Connected Ethernet devices[_\s]*\([^)]*\)[_\s]*(\d+)', 'Connected Ethernet devices'),
                (r'Connected Etherenet devices[_\s]*\([^)]*\)[_\s]*(\d+)', 'Connected Ethernet devices'),  # Handle typo
                
                # USB storage devices
                (r'USB storage devices[_\s]*(\d+)', 'USB storage devices'),
                
                # Hardware/Software version
                (r'Hardware version[_\s]*(V[\d\.]+)', 'Hardware version'),
                (r'Software version[_\s]*(V[\d\.]+[A-Z0-9_]*)', 'Software version'),
                
                # IP address
                (r'IPV?4 address[_\s]*(\d+\.\d+\.\d+\.\d+)', 'IPv4 address'),
                
                # Serial number
                (r'Serial Number[_\s]*([A-Z0-9]+)', 'Serial Number'),
                
                # Line rates
                (r'Upstream line rate[_\s]*(\d+)\s*kbps', 'Upstream line rate (kbit/s)'),
                (r'Downstream line rate[_\s]*(\d+)\s*kbps', 'Downstream line rate (kbit/s)'),
                (r'Max upstream rate[_\s]*(\d+)\s*kbps', 'Maximum upstream rate (kbit/s)'),
                (r'Max downstream rate[_\s]*(\d+)\s*kbps', 'Maximum downstream rate (kbit/s)'),
            ]
            
            for pattern, key_name in patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    value = match.group(1)
                    self._process_parsed_value(parsed, key_name, value)
                    
        except Exception as e:
            print(f"Error parsing concatenated line: {e}")
            
        return parsed
    
    def _process_parsed_value(self, parsed, key, value):
        """Process and store parsed value with appropriate type conversion"""
        try:
            # Extract duration in hours for comparison
            if 'duration' in key.lower():
                parsed[key] = value
                # Also extract total hours for numeric comparison
                duration_hours = self.extract_duration_hours(value)
                if duration_hours is not None:
                    parsed[f"{key} (hours)"] = duration_hours
            
            # Extract numeric values from speed strings
            elif any(unit in value.lower() for unit in ['kbit/s', 'mbps', 'gbps']):
                import re
                numbers = re.findall(r'\d+', value)
                if numbers:
                    parsed[key] = int(numbers[0])
                parsed[f"{key} (raw)"] = value  # Keep original for reference
            
            # Handle IP address ranges
            elif 'address' in key.lower() and '.' in value:
                parsed[key] = value
                # Extract IP class for analysis
                ip_class = self.get_ip_class(value)
                if ip_class:
                    parsed[f"{key} (class)"] = ip_class
            
            # Handle ON/OFF values
            elif value.upper() in ['ON', 'OFF', 'ENABLED', 'DISABLED']:
                parsed[key] = value.upper()
                # Also add numeric representation for analysis
                parsed[f"{key} (numeric)"] = 1 if value.upper() in ['ON', 'ENABLED'] else 0
            
            # Handle pure numeric values
            elif value.isdigit():
                parsed[key] = int(value)
            
            # Handle alphanumeric values (versions, SSIDs, etc.)
            else:
                parsed[key] = value
                
        except Exception as e:
            print(f"Error processing value {key}={value}: {e}")
    
    def extract_duration_hours(self, duration_str):
        """Extract total hours from duration string like '7 days 1 hours 8 minutes 58 seconds'"""
        try:
            import re
            total_hours = 0
            
            # Extract days
            days_match = re.search(r'(\d+)\s*days?', duration_str, re.IGNORECASE)
            if days_match:
                total_hours += int(days_match.group(1)) * 24
            
            # Extract hours
            hours_match = re.search(r'(\d+)\s*hours?', duration_str, re.IGNORECASE)
            if hours_match:
                total_hours += int(hours_match.group(1))
            
            # Extract minutes (convert to fraction of hour)
            minutes_match = re.search(r'(\d+)\s*minutes?', duration_str, re.IGNORECASE)
            if minutes_match:
                total_hours += int(minutes_match.group(1)) / 60
            
            return round(total_hours, 2) if total_hours > 0 else None
            
        except Exception:
            return None
    
    def get_ip_class(self, ip_address):
        """Get IP address class (A, B, C, Private, etc.)"""
        try:
            parts = ip_address.split('.')
            if len(parts) != 4:
                return None
                
            first_octet = int(parts[0])
            
            # Private IP ranges
            if first_octet == 10:
                return "Private_A"
            elif first_octet == 172 and 16 <= int(parts[1]) <= 31:
                return "Private_B" 
            elif first_octet == 192 and int(parts[1]) == 168:
                return "Private_C"
            
            # Public IP classes
            elif 1 <= first_octet <= 126:
                return "Public_A"
            elif 128 <= first_octet <= 191:
                return "Public_B"
            elif 192 <= first_octet <= 223:
                return "Public_C"
            
            return "Other"
            
        except Exception:
            return None

    def find_matching_rule(self, parsed_data, rules, original_input=""):
        """Find the first rule that matches the parsed data or contains matching keywords"""
        try:
            print(f"🔍 Looking for matching rule among {len(rules)} rules...")
            print(f"📊 Parsed data keys: {list(parsed_data.keys())}")
            print(f"📝 Original input: '{original_input}'")
            
            # First priority: Try exact data matching (existing system)
            for i, rule in enumerate(rules):
                print(f"🔍 Checking rule {i+1}/{len(rules)}: ID={rule.get('rule_id')}")
                if self.rule_matches_data(rule, parsed_data):
                    print(f"✅ Rule {rule.get('rule_id')} matches parsed data!")
                    return rule
            
            # Second priority: Try flexible keyword matching in any column
            if original_input:
                print("🔍 No exact data match found, trying keyword matching...")
                for i, rule in enumerate(rules):
                    print(f"🔍 Checking keywords for rule {i+1}/{len(rules)}: ID={rule.get('rule_id')}")
                    if self.rule_matches_keywords(rule, original_input):
                        print(f"✅ Rule {rule.get('rule_id')} matches keywords!")
                        return rule
            
            print("❌ No matching rule found")
            return None
            
        except Exception as e:
            print(f"❌ Error in find_matching_rule: {e}")
            return None

    def rule_matches_keywords(self, rule, input_text):
        """Check if any condition in the rule matches keywords in the input text"""
        try:
            conditions = rule.get('conditions', {})
            input_lower = input_text.lower().strip()
            
            # Check all conditions in the rule
            for condition_key, condition_value in conditions.items():
                if condition_value is None:
                    continue
                    
                condition_str = str(condition_value).lower().strip()
                
                # Skip empty conditions and numeric-only conditions
                if not condition_str or condition_str in ['any', 'none', '']:
                    continue
                
                # Skip obvious numeric/range conditions
                if any(char in condition_str for char in ['>', '<', '=', '-', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']):
                    # But allow mixed text-numeric like "wifi_5ghz"
                    if not any(char.isalpha() for char in condition_str):
                        continue
                
                # Check for keyword matches
                keywords = self.extract_keywords(condition_str)
                for keyword in keywords:
                    if len(keyword) >= 2:  # Minimum 2 characters
                        if keyword in input_lower:
                            return True
                        
                        # Also check exact word match
                        words = input_lower.split()
                        if keyword in words:
                            return True
                        
                        # Check partial word match for Arabic/English mixed text
                        for word in words:
                            if keyword in word or word in keyword:
                                if len(keyword) >= 3 or len(word) >= 3:  # Avoid too short matches
                                    return True
            
            return False
            
        except Exception as e:
            print(f"Error in keyword matching: {e}")
            return False

    def extract_keywords(self, text):
        """Extract meaningful keywords from text"""
        import re
        
        # Remove common separators and split
        text = re.sub(r'[_\-\.\,\;\:\!\?]', ' ', text)
        words = text.split()
        
        # Filter meaningful keywords
        keywords = []
        for word in words:
            word = word.strip()
            if len(word) >= 2:  # Minimum length
                # Remove common stopwords/noise
                stopwords = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
                if word not in stopwords:
                    keywords.append(word)
        
        return keywords

    def rule_matches_data(self, rule, data):
        """Check if a rule matches the given data with enhanced SIM support"""
        try:
            conditions = rule.get('conditions', {})
            rule_id = rule.get('rule_id', 'Unknown')
            
            if not data:
                print(f"🔍 Rule {rule_id}: No data provided")
                return False
            
            print(f"🔍 Testing Rule {rule_id} with {len(conditions)} conditions:")
            
            matched_conditions = 0
            total_conditions = 0
            
            for condition_key, condition_value in conditions.items():
                if condition_value is None:
                    continue
                    
                condition_str = str(condition_value).strip()
                if not condition_str or condition_str.lower() == 'any':
                    continue
                
                total_conditions += 1
                print(f"  📊 {condition_key}: {condition_str}")
                
                # Find matching data value
                data_value = self.find_data_value(condition_key, data)
                
                if data_value is not None:
                    print(f"    Found: {data_value}")
                    if self.compare_condition_value(condition_str, data_value):
                        matched_conditions += 1
                        print(f"    ✅ MATCH")
                    else:
                        print(f"    ❌ NO MATCH")
                else:
                    print(f"    ❌ No data found")
            
            result = matched_conditions == total_conditions and total_conditions > 0
            print(f"  📊 Result: {matched_conditions}/{total_conditions} = {'✅ MATCHES' if result else '❌ FAILS'}")
            return result
                    
        except Exception as e:
            print(f"Error checking rule match: {e}")
            return False
    
    def find_data_value(self, condition_key, data):
        """Find matching data value for condition key"""
        # Try exact match first
        if condition_key in data:
            return data[condition_key]
        
        # Try flexible matching
        condition_clean = condition_key.lower().replace(' ', '').replace(':', '').replace('(', '').replace(')', '').replace('_', '')
        
        for data_key, data_value in data.items():
            data_clean = data_key.lower().replace(' ', '').replace(':', '').replace('(', '').replace(')', '').replace('_', '')
            
            if (condition_clean == data_clean or 
                condition_clean in data_clean or 
                data_clean in condition_clean):
                return data_value
        
        return None
    
    def compare_condition_value(self, condition, data_value):
        """Compare condition with data value"""
        condition_str = str(condition).strip().lower()
        data_str = str(data_value).strip().lower()
        
        # Handle empty values
        if data_str == "empty":
            data_str = ""
        
        # Exact match
        if condition_str == data_str:
            return True
        
        # Boolean matches
        if condition_str == "true" and data_str in ["true", "yes", "on", "enabled", "active"]:
            return True
        if condition_str == "false" and data_str in ["false", "no", "off", "disabled", "inactive", "none", ""]:
            return True
        if condition_str == "none" and data_str in ["none", "null", "empty", ""]:
            return True
        
        # Numeric range conditions
        if self.check_range_condition(condition, data_value):
            return True
        
        # Partial match
        if condition_str in data_str or data_str in condition_str:
            return True
        
        return False
    
    def check_range_condition(self, condition, data_value):
        """Check if data value satisfies range condition"""
        try:
            # Try to convert data to number
            try:
                data_num = float(str(data_value))
            except:
                return False
            
            condition = str(condition).strip()
            
            # Handle range with dash (e.g., "10-50")
            if '-' in condition and not condition.startswith('-'):
                try:
                    parts = condition.split('-')
                    if len(parts) == 2:
                        min_val = float(parts[0].strip())
                        max_val = float(parts[1].strip())
                        return min_val <= data_num <= max_val
                except ValueError:
                    pass
            
            # Handle comparison operators
            if condition.startswith('>='):
                threshold = float(condition[2:])
                return data_num >= threshold
            elif condition.startswith('<='):
                threshold = float(condition[2:])
                return data_num <= threshold
            elif condition.startswith('>'):
                threshold = float(condition[1:])
                return data_num > threshold
            elif condition.startswith('<'):
                threshold = float(condition[1:])
                return data_num < threshold
            
            # Try exact numeric match
            try:
                condition_num = float(condition)
                return abs(data_num - condition_num) < 0.001
            except:
                pass
                
            return False
            
        except Exception:
            return False
    
    def check_boolean_condition(self, condition, data_value):
        """Check boolean conditions"""
        condition_lower = str(condition).lower()
        data_lower = str(data_value).lower()
        
        # Boolean mappings
        true_values = ['true', 'yes', 'on', 'enabled', 'active', 'activated']
        false_values = ['false', 'no', 'off', 'disabled', 'inactive', 'none', 'empty']
        
        if condition_lower in true_values:
            return data_lower in true_values
        elif condition_lower in false_values:
            return data_lower in false_values
        
        return False

    def navigate_scenario(self, target):
        """Navigate to a specific scenario sheet and load step (enhanced from original version)"""
        target = str(target).strip()

        try:
            # Check for sheet name + step ID format (e.g., "SheetName:3" or "SheetName-3")
            if ':' in target or '-' in target:
                # Support both ":" and "-" as separators
                separator = ':' if ':' in target else '-'
                parts = target.split(separator, 1)
                
                if len(parts) == 2:
                    sheet_part = parts[0].strip()
                    step_part = parts[1].strip()
                    
                    # Check if step part is a valid number
                    if step_part.isdigit():
                        step_id = int(step_part)
                        
                        # Find matching sheet
                        sheet_part_upper = sheet_part.upper()
                        for sheet_name in self.workbook.sheetnames:
                            if sheet_name.upper() == sheet_part_upper:
                                self.current_sheet = self.workbook[sheet_name]
                                self.current_step_id = step_id
                                self.load_step_by_id(step_id)
                                return
                        
                        # Sheet not found
                        error_msg = f"Sheet '{sheet_part}' not found in: {self.workbook.sheetnames}"
                        self.add_chat_message(error_msg, message_type="system")
                        return

            # Check for sheet name match first (starts from step 1)
            target_upper = target.upper()
            for sheet_name in self.workbook.sheetnames:
                if sheet_name.upper() == target_upper:
                    self.current_sheet = self.workbook[sheet_name]
                    self.current_step_id = 1
                    self.load_step_by_id(1)
                    return

            # Check for step ID (in current sheet) - if target is numbers only
            if target.isdigit():
                if self.current_sheet:
                    self.current_step_id = int(target)
                    self.load_step_by_id(int(target))
                    return
                else:
                    self.add_chat_message("No active sheet. Please navigate to a sheet first.", message_type="system")
                    return

            # If no match found, show error
            error_msg = f"Target not found: '{target}' in sheets: {self.workbook.sheetnames}"
            self.add_chat_message(error_msg, message_type="system")

        except Exception as e:
            error_msg = f"Navigation error: {str(e)}"
            self.add_chat_message(error_msg, message_type="system")
    
    def load_step_by_id(self, step_id):
        """Load a specific step from the current sheet"""
        if not self.current_sheet:
            self.add_chat_message("No active scenario sheet", message_type="system")
            return

        # Avoid loading the same step multiple times
        if hasattr(self, 'last_loaded_step') and self.last_loaded_step == (self.current_sheet.title, step_id):
            return
            
        headers = [cell.value for cell in self.current_sheet[1]]
        
        # عرض رسالة تصحيح عند بدء تحميل الخطوة
        print(f"Loading step ID: {step_id} from sheet: {self.current_sheet.title}")

        try:
            step_id_col = headers.index("Step_ID") + 1 if "Step_ID" in headers else None
            if not step_id_col:
                self.add_chat_message("Step_ID column not found", message_type="system")
                return

            for row in range(2, self.current_sheet.max_row + 1):
                current_id = self.current_sheet.cell(row=row, column=step_id_col).value
                print(f"Checking row {row}: Step_ID = {current_id}")

                if str(current_id) == str(step_id):
                    self.load_step(row)
                    self.current_step_id = step_id
                    self.last_loaded_step = (self.current_sheet.title, step_id)
                    print(f"Successfully loaded step ID: {step_id} from row: {row}")
                    return

            self.add_chat_message(f"Step ID {step_id} not found", message_type="system")
        
        except Exception as e:
            self.add_chat_message(f"Error loading step: {str(e)}", message_type="system")

    def load_user_name_from_excel(self):
        """Load user name from Excel User sheet"""
        try:
            if 'User' in self.workbook.sheetnames:
                user_sheet = self.workbook['User']
                user_name = user_sheet.cell(row=1, column=1).value
                user_name_en = user_sheet.cell(row=1, column=2).value
                
                result = {}
                if user_name and str(user_name).strip():
                    result['ar'] = str(user_name).strip()
                if user_name_en and str(user_name_en).strip():
                    result['en'] = str(user_name_en).strip()
                    
                return result if result else None
            return None
        except Exception as e:
            return None

    def save_user_names_to_excel(self, user_name_ar, user_name_en=None):
        """Save user names to Excel User sheet"""
        try:
            # Create User sheet if it doesn't exist
            if 'User' not in self.workbook.sheetnames:
                user_sheet = self.workbook.create_sheet('User')
            else:
                user_sheet = self.workbook['User']
            
            # Save Arabic name in cell A1
            user_sheet.cell(row=1, column=1, value=user_name_ar)
            
            # Save English name in cell B1 if provided
            if user_name_en:
                user_sheet.cell(row=1, column=2, value=user_name_en)
            
            # Save the workbook
            excel_file_path = self.find_excel_file("responses.xlsx")
            self.workbook.save(excel_file_path)
            return True
        except Exception as e:
            print(f"Error saving user names: {e}")
            return False

    def show_welcome_message(self):
        """Show welcome message and ask for name"""
        current_tab = self.get_current_chat_tab()
        if not current_tab:
            return
            
        # Use appropriate welcome message based on tab's preferred language
        if current_tab.preferred_language == "ar":
            welcome_msg = "أهلا بيك , اسمك اي؟"
        else:
            welcome_msg = "Hello! What's your name?"
            
        self.add_chat_message(welcome_msg, message_type="bot", use_typing=True)
        current_tab.waiting_for_name = True
        self.input_field.setPlaceholderText("")

    def show_start_buttons(self):
        """Show start buttons after checking user name in Excel"""
        current_tab = self.get_current_chat_tab()
        if current_tab:
            # First check if user name exists in Excel
            saved_user_names = self.load_user_name_from_excel()
            
            if saved_user_names:
                # User names exist in Excel, use them
                current_tab.user_name = saved_user_names.get('ar', '')
                current_tab.user_name_en = saved_user_names.get('en', saved_user_names.get('ar', ''))
                current_tab.waiting_for_name = False
                
                # Load greeting message from Excel using "ابدأ" keyword
                matched_data = self.find_matching_response("ابدأ", current_tab)
                if matched_data:
                    greeting_msg = self.get_localized_response(matched_data, "question", current_tab)
                    if greeting_msg:
                        QTimer.singleShot(300, lambda: self.add_chat_message(greeting_msg, message_type="bot", use_typing=True))
                    
                    # Also show final message if available
                    final_message = self.get_localized_response(matched_data, "final_message", current_tab)
                    if final_message and str(final_message).strip():
                        def set_final_msg():
                            try:
                                font_manager = get_font_manager()
                                is_arabic = current_tab.preferred_language == 'ar'
                                reply_font = font_manager.get_font(
                                    size=14,
                                    bold=self.client_reply.font().bold(),
                                    for_arabic=is_arabic
                                )
                                self.client_reply.setFont(reply_font)
                            except Exception as e:
                                print(f"Reply font error: {e}")
                            self.client_reply.setText(final_message)
                        QTimer.singleShot(500, set_final_msg)
            else:
                # No user name in Excel, ask for it
                self.show_welcome_message()

    def find_matching_response(self, keyword, current_tab):
        """Find response data for a specific keyword"""
        if not hasattr(self, 'keyword_map') or not self.keyword_map:
            return None
            
        keyword_lower = keyword.lower()
        
        # Try current tab's preferred language first
        lang_map = self.keyword_map.get(current_tab.preferred_language, {})
        if keyword_lower in lang_map:
            return lang_map[keyword_lower]
            
        # Try other language as fallback
        other_lang = 'en' if current_tab.preferred_language == 'ar' else 'ar'
        other_lang_map = self.keyword_map.get(other_lang, {})
        if keyword_lower in other_lang_map:
            return other_lang_map[keyword_lower]
            
        return None

    def reset_scenario(self):
        """Reset the current chat tab and start over"""
        try:
            current_tab = self.get_current_chat_tab()
            if current_tab and hasattr(current_tab, 'chat_layout'):
                # Clear current tab's chat
                while current_tab.chat_layout.count() > 1:  # Keep the stretch
                    child = current_tab.chat_layout.takeAt(0)
                    if child.widget():
                        child.widget().deleteLater()
                        
                # Reset tab properties safely
                if hasattr(current_tab, 'all_messages'):
                    current_tab.all_messages.clear()
                if hasattr(current_tab, 'current_sheet'):
                    current_tab.current_sheet = None
                if hasattr(current_tab, 'current_step_id'):
                    current_tab.current_step_id = None
                
                # Don't clear user names - they should persist from Excel
                if hasattr(current_tab, 'waiting_for_name'):
                    current_tab.waiting_for_name = False
                if hasattr(current_tab, 'waiting_for_english_name'):
                    current_tab.waiting_for_english_name = False
                
                # Clear client reply box safely
                if hasattr(self, 'client_reply'):
                    self.client_reply.clear()
                
                # Check if user names exist in Excel, otherwise ask for them
                QTimer.singleShot(200, self.show_start_buttons)
        except Exception as e:
            print(f"Error in reset_scenario: {e}")
            try:
                QTimer.singleShot(500, self.show_start_buttons)
            except:
                pass

    def create_new_tab(self):
        """Create a new chat tab"""
        tab_name = f"CH{self.tab_counter}"
        chat_tab = ChatTab(self, tab_name)
        self.chat_tabs.append(chat_tab)
        
        # Add tab to widget
        index = self.tab_widget.addTab(chat_tab, tab_name)
        self.tab_widget.setCurrentIndex(index)
        
        # Setup close button for the new tab
        QTimer.singleShot(50, lambda: self.setup_close_button_for_tab(index))
        
        # Check for saved user name or ask for name in new tab
        QTimer.singleShot(100, self.show_start_buttons)
        
        self.tab_counter += 1

    def setup_close_button_for_tab(self, tab_index):
        """Setup close button for a specific tab"""
        try:
            tab_bar = self.tab_widget.tabBar()
            if tab_bar and tab_index < tab_bar.count():
                close_button = QPushButton("×")
                close_button.setFixedSize(14, 14)
                close_button.setStyleSheet("""
                    QPushButton {
                        background: transparent;
                        color: #ffffff;
                        font-size: 12px;
                        font-weight: bold;
                        font-family: Arial, sans-serif;
                        border: none;
                        border-radius: 0px;
                        text-align: center;
                        padding: 0px;
                        margin: 0px;
                    }
                    QPushButton:hover {
                        background: rgba(239, 68, 68, 1.0);
                        color: white;
                        border-radius: 7px;
                    }
                    QPushButton:pressed {
                        background: rgba(185, 28, 28, 1.0);
                        color: white;
                        border-radius: 7px;
                    }
                """)
                
                close_button.clicked.connect(lambda checked, idx=tab_index: self.close_tab(idx))
                tab_bar.setTabButton(tab_index, QTabBar.RightSide, close_button)
                
        except Exception as e:
            print(f"Error setting up close button: {e}")

    def close_tab(self, index):
        """Close a chat tab"""
        try:
            if index < 0 or index >= self.tab_widget.count():
                return
                
            if self.tab_widget.count() > 1:  # Keep at least one tab
                tab = self.tab_widget.widget(index)
                if tab is None:
                    return
                    
                # Remove from tab widget first
                self.tab_widget.removeTab(index)
                
                # Remove from our list if it exists
                if hasattr(self, 'chat_tabs') and tab in self.chat_tabs:
                    self.chat_tabs.remove(tab)
                    
                # Delete the widget
                tab.deleteLater()
                
            elif self.tab_widget.count() == 1:
                # If only one tab left, clear it instead of closing
                current_tab = self.get_current_chat_tab()
                if current_tab and hasattr(current_tab, 'chat_layout'):
                    # Clear the chat
                    while current_tab.chat_layout.count() > 1:  # Keep the stretch
                        child = current_tab.chat_layout.takeAt(0)
                        if child.widget():
                            child.widget().deleteLater()
                    
                    # Reset tab properties
                    if hasattr(current_tab, 'all_messages'):
                        current_tab.all_messages.clear()
                    if hasattr(current_tab, 'user_name'):
                        current_tab.user_name = ""
                    if hasattr(current_tab, 'user_name_en'):
                        current_tab.user_name_en = ""
                    if hasattr(current_tab, 'waiting_for_name'):
                        current_tab.waiting_for_name = False
                    if hasattr(current_tab, 'waiting_for_english_name'):
                        current_tab.waiting_for_english_name = False
                    if hasattr(current_tab, 'current_step_id'):
                        current_tab.current_step_id = None
                    
                    # Clear client reply box
                    if hasattr(self, 'client_reply'):
                        self.client_reply.clear()
                    
                    # Restart
                    QTimer.singleShot(200, self.show_start_buttons)
                    
        except Exception as e:
            print(f"Error closing tab: {e}")

    def get_current_chat_tab(self):
        """Get the currently active chat tab"""
        current_index = self.tab_widget.currentIndex()
        if 0 <= current_index < self.tab_widget.count():
            return self.tab_widget.widget(current_index)
        return None

    def setup_tab_close_buttons(self):
        """Setup custom close button styling"""
        self.tab_widget.setTabsClosable(True)
        
        tab_bar = self.tab_widget.tabBar()
        if tab_bar:
            for i in range(tab_bar.count()):
                try:
                    close_button = QPushButton("×")
                    close_button.setFixedSize(14, 14)
                    close_button.setStyleSheet("""
                        QPushButton {
                            background: transparent;
                            color: #ffffff;
                            font-size: 12px;
                            font-weight: bold;
                            font-family: Arial, sans-serif;
                            border: none;
                            border-radius: 0px;
                            text-align: center;
                            padding: 0px;
                            margin: 0px;
                        }
                        QPushButton:hover {
                            background: rgba(239, 68, 68, 1.0);
                            color: white;
                            border-radius: 7px;
                        }
                        QPushButton:pressed {
                            background: rgba(185, 28, 28, 1.0);
                            color: white;
                            border-radius: 7px;
                        }
                    """)
                    
                    close_button.clicked.connect(lambda checked, idx=i: self.close_tab(idx))
                    tab_bar.setTabButton(i, QTabBar.RightSide, close_button)
                    
                except Exception as e:
                    print(f"Error setting up close button for tab {i}: {e}")

    def toggle_sidebar(self):
        """Toggle sidebar visibility"""
        self.sidebar.toggle_sidebar()
        
    def handle_sidebar_action(self, action):
        """Handle sidebar button clicks"""
        if action == "debug":
            self.toggle_debug_mode()
        elif action == "about":
            self.add_chat_message(f"{APP_NAME} v{APP_VERSION}<br><br>Supervised by: Amr Farouk<br><br>Designed by: Abdallah Soliman", message_type="notification")

        # Auto-close sidebar after any action
        if hasattr(self, 'sidebar') and self.sidebar.is_expanded:
            self.sidebar.toggle_sidebar()
    
    def toggle_debug_mode(self):
        """Toggle debug mode for analysis messages"""
        self.debug_mode = not self.debug_mode
        status = "ON" if self.debug_mode else "OFF"
        self.add_chat_message(f"Debug Mode: {status}", message_type="notification")

    def update_language_button(self):
        """Update language button to reflect current tab's language"""
        current_tab = self.get_current_chat_tab()
        if current_tab:
            if current_tab.preferred_language == "ar":
                self.language_btn.setText("English")
                self.language_btn.setToolTip("التبديل بين العربية والإنجليزية")
            else:
                self.language_btn.setText("عربي")
                self.language_btn.setToolTip("Switch between Arabic and English")

    def toggle_language(self):
        """Toggle language for current tab and restart conversation"""
        current_tab = self.get_current_chat_tab()
        if not current_tab:
            return
            
        # Toggle the language
        if current_tab.preferred_language == "ar":
            current_tab.preferred_language = "en"
            self.language_btn.setText("عربي")
            self.language_btn.setToolTip("Switch between Arabic and English")
            language_msg = "Language changed to English. Starting new conversation..."
        else:
            current_tab.preferred_language = "ar"
            self.language_btn.setText("English")
            self.language_btn.setToolTip("التبديل بين العربية والإنجليزية")
            language_msg = "تم تغيير اللغة إلى العربية. بدء محادثة جديدة..."
        
        # Show language change message
        current_tab.add_chat_message(language_msg, message_type="notification")
        
        # Reset the conversation and start fresh
        QTimer.singleShot(1000, self.reset_scenario)

    def setup_system_tray(self):
        """Set up system tray icon and menu"""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            print("System tray is not available on this system.")
            self.tray_icon = None
            return

        # Create tray icon
        self.tray_icon = QSystemTrayIcon(self)
        
        # Try to load an icon, fallback to default if not found
        icon_path = os.path.join(os.path.dirname(__file__), 'icon.png')
        if os.path.exists(icon_path):
            self.tray_icon.setIcon(QIcon(icon_path))
        else:
            # Use a default icon from system
            self.tray_icon.setIcon(self.style().standardIcon(self.style().SP_ComputerIcon))
        
        # Create tray menu
        tray_menu = QMenu()
        
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        hide_action = QAction("Hide", self)
        hide_action.triggered.connect(self.hide)
        tray_menu.addAction(hide_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.tray_icon_activated)
        
        # Show tray icon
        self.tray_icon.show()
        self.tray_icon.setToolTip(APP_NAME)
        
    def tray_icon_activated(self, reason):
        """Handle tray icon activation"""
        if reason == QSystemTrayIcon.DoubleClick:
            if self.isVisible():
                self.hide()
            else:
                self.show()
                self.raise_()
                self.activateWindow()
    
    def quit_app(self):
        """Quit the application completely"""
        if hasattr(self, 'tray_icon') and self.tray_icon:
            self.tray_icon.hide()
        QApplication.quit()

# ============================================================================
# SECTION 7: DATA HANDLING AND BUSINESS LOGIC
# ============================================================================

    def load_excel_data(self):
        """Load Excel data (same logic as original)"""
        try:
            excel_file_path = self.find_excel_file("responses.xlsx")
            
            self.workbook = openpyxl.load_workbook(excel_file_path)
            self.keyword_map = self.load_keyword_map(self.workbook)
            self.data_rules = self.load_data_rules(self.workbook)
            self.work_schedule_data = self.load_work_schedule()
            
            # Print diagnostic information
            total_keywords = sum(len(lang_keywords) for lang_keywords in self.keyword_map.values())
            print(f"Loaded {total_keywords} total keywords")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load Excel file: {e}")
            sys.exit(1)

    def find_excel_file(self, filename):
        """Find Excel file in multiple possible locations"""
        possible_paths = [
            filename,
            os.path.join(os.path.dirname(sys.executable if getattr(sys, 'frozen', False) else __file__), filename),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), filename),
            os.path.join(os.path.expanduser("~"), filename),
            os.path.join(os.path.expanduser("~"), "Desktop", filename),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        return filename

    def load_keyword_map(self, workbook):
        """Load keyword mapping from Excel"""
        map_sheet = workbook['Map']
        keyword_map = {'en': {}, 'ar': {}}
        map_headers = [cell.value for cell in map_sheet[1]]
        
        for row in map_sheet.iter_rows(min_row=2, values_only=True):
            if not row[0]:  # Skip empty rows
                continue
                
            keywords_en = [kw.strip().lower() for kw in str(row[0]).split(',') if kw.strip()]
            keywords_ar = [kw.strip().lower() for kw in str(row[1]).split(',') if kw.strip()] if len(row) > 1 and row[1] else []
            
            question_en = row[2] if len(row) > 2 and row[2] else ""
            question_ar = row[3] if len(row) > 3 and row[3] is not None else question_en
            
            # Load Final_Message_to_Customer columns
            final_message_en = ""
            final_message_ar = ""
            
            if "Final_Message_to_Customer" in map_headers:
                final_idx = map_headers.index("Final_Message_to_Customer")
                final_value = row[final_idx] if final_idx < len(row) and row[final_idx] else ""
                if final_value and str(final_value).strip() not in ['None', 'none', '']:
                    final_message_en = str(final_value).strip()
            
            if "Final_Message_to_Customer_ar" in map_headers:
                final_ar_idx = map_headers.index("Final_Message_to_Customer_ar")
                final_ar_value = row[final_ar_idx] if final_ar_idx < len(row) and row[final_ar_idx] else ""
                if final_ar_value and str(final_ar_value).strip() not in ['None', 'none', '']:
                    final_message_ar = str(final_ar_value).strip()
                else:
                    final_message_ar = final_message_en
            
            buttons_en = {}
            buttons_ar = {}
            button_targets = {}
            
            for i in range(1, 5):
                btn_col = f"Button_{i}"
                target_col = f"Button_{i}_Target"
                
                if btn_col in map_headers:
                    btn_idx = map_headers.index(btn_col)
                    buttons_en[btn_col] = row[btn_idx] if btn_idx < len(row) and row[btn_idx] else None
                    
                    btn_col_ar = f"Button_{i}_ar"
                    if btn_col_ar in map_headers:
                        ar_idx = map_headers.index(btn_col_ar)
                        buttons_ar[btn_col] = row[ar_idx] if ar_idx < len(row) and row[ar_idx] else buttons_en[btn_col]
                    else:
                        buttons_ar[btn_col] = buttons_en[btn_col]
                
                if target_col in map_headers:
                    target_idx = map_headers.index(target_col)
                    if target_idx < len(row) and row[target_idx] is not None:
                        button_targets[target_col] = str(row[target_idx]).strip()
            
            # Add English keywords
            for keyword in keywords_en:
                if keyword:
                    keyword_map['en'][keyword] = {
                        "question": question_en,
                        "buttons": buttons_en,
                        "targets": button_targets,
                        "final_message": final_message_en
                    }
            
            # Add Arabic keywords
            for keyword in keywords_ar:
                if keyword:
                    keyword_map['ar'][keyword] = {
                        "question": question_ar,
                        "buttons": buttons_ar,
                        "targets": button_targets,
                        "final_message": final_message_ar
                    }
        
        return keyword_map

    def load_data_rules(self, workbook):
        """Load data analysis rules"""
        try:
            data_sheet = workbook['Data_Analysis']
            rules = []
            
            for row in data_sheet.iter_rows(min_row=2, values_only=True):
                if not row[0]:
                    continue
                
                rule = {
                    'pattern': str(row[0]).strip() if row[0] is not None else "",
                    'condition': str(row[1]).strip() if len(row) > 1 and row[1] is not None else None,
                    'message_en': str(row[2]).strip() if len(row) > 2 and row[2] is not None else "",
                    'message_ar': str(row[3]).strip() if len(row) > 3 and row[3] is not None else "",
                    'action': str(row[4]).strip().lower() if len(row) > 4 and row[4] is not None else "",
                    'target': str(row[5]).strip() if len(row) > 5 and row[5] is not None else "",
                    'priority': int(row[6]) if len(row) > 6 and str(row[6]).isdigit() else 0
                }
                rules.append(rule)
                
            rules.sort(key=lambda x: x['priority'], reverse=True)
            return rules
        except Exception as e:
            print(f"Error loading data rules: {e}")
            return []

    def load_work_schedule(self):
        """Load work schedule data"""
        try:
            plan_file_path = self.find_excel_file("Plan.xlsx")
            workbook = openpyxl.load_workbook(plan_file_path)
            schedule_sheet = workbook['Schedule']
            
            headers = [cell.value for cell in schedule_sheet[1]]
            schedule_data = {}
            
            for row in schedule_sheet.iter_rows(min_row=2, values_only=True):
                if row[0]:
                    name = str(row[0]).strip()
                    schedule_data[name] = {
                        'name': name,
                        'schedule': row[1:],
                        'headers': headers[1:]
                    }
            
            return schedule_data
        except Exception as e:
            print(f"Error loading work schedule: {e}")
            return {}

    def apply_text_formatting(self, text):
        """Apply text formatting to improve readability"""
        if not text:
            return text
            
        text = str(text)
        
        # Convert "، و" to line breaks for better formatting
        # This matches the behavior of the original version
        formatted_text = text.replace('، و', '.\n')
        
        # Also handle some other common patterns for better line breaking
        formatted_text = formatted_text.replace('، وبعد', '.\nبعد')
        formatted_text = formatted_text.replace('، وبعدها', '.\nبعدها')
        formatted_text = formatted_text.replace('، ثم', '.\nثم')
        
        return formatted_text

    def format_mixed_content_html(self, text):
        """تحويل النص المختلط إلى HTML مع محاذاة مناسبة لكل سطر"""
        if not text:
            return text
            
        # تقسيم النص إلى أسطر
        lines = text.split('\n')
        formatted_lines = []
        
        font_manager = get_font_manager()
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # تحديد إذا كان السطر عربي أم إنجليزي
            is_arabic = font_manager.is_arabic_text(line)
            
            if is_arabic:
                # السطر العربي - محاذاة يمين
                formatted_line = f'<div style="text-align: right; direction: rtl; margin: 2px 0;">{line}</div>'
            else:
                # السطر الإنجليزي - محاذاة يسار
                formatted_line = f'<div style="text-align: left; direction: ltr; margin: 2px 0;">{line}</div>'
                
            formatted_lines.append(formatted_line)
        
        return ''.join(formatted_lines)

    def process_calculation_variables(self, text, user_inputs):
        """
        Process calculation variables in text
        Supports: {calc:word1*2}, {calc:word1+word2}, {calc:word1-10}, etc.
        """
        if not text or not user_inputs:
            return text
            
        import re
        
        # Find all calculation patterns like {calc:...}
        calc_pattern = r'\{calc:([^}]+)\}'
        matches = re.findall(calc_pattern, text)
        
        for expression in matches:
            try:
                # Replace word1, word2, etc. with actual values
                calc_expr = expression
                for i, value in enumerate(user_inputs, 1):
                    # Try to convert to number if possible
                    try:
                        numeric_value = float(value)
                        calc_expr = calc_expr.replace(f'word{i}', str(numeric_value))
                    except ValueError:
                        # If not numeric, keep as string but put in quotes for safety
                        calc_expr = calc_expr.replace(f'word{i}', f'"{value}"')
                
                # Evaluate the expression safely
                # Only allow basic math operations
                allowed_chars = set('0123456789+-*/.() ')
                if all(c in allowed_chars or c == '"' for c in calc_expr.replace(' ', '')):
                    try:
                        result = eval(calc_expr)
                        # Format result nicely
                        if isinstance(result, float) and result.is_integer():
                            result = int(result)
                        
                        # Replace in original text
                        text = text.replace(f'{{calc:{expression}}}', str(result))
                        print(f"✅ Calculation: {expression} = {result}")
                    except:
                        print(f"❌ Failed to calculate: {expression}")
                        # Keep original if calculation fails
                        pass
                else:
                    print(f"⚠️ Unsafe expression: {expression}")
                    
            except Exception as e:
                print(f"❌ Error processing calculation: {expression} - {e}")
                
        return text

# ============================================================================
# SECTION 8: APPLICATION ENTRY POINT
# ============================================================================

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(ORGANIZATION)
    
    # Apply modern style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = SmartReplyCore()
    window.show()
    
    # Run application
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()

# Note: This is a partial implementation showing the organized structure.
# The remaining methods from the original file would need to be added
# following the same organizational pattern for complete functionality.
