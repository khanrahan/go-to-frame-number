"""
Script Name: Go to Frame Number
Written by: Kieran Hanrahan

Script Version: 3.0.1
Flame Version: 2025

URL: http://github.com/khanrahan/go-to-frame-number

Creation Date: 10.26.22
Update Date: 04.10.25

Description:

    Takes one or more selected clips and/or sequences and moves the positioner to a
    specific frame number.

Menus:

    Right-click selected clips and/or sequences on the Desktop Reels --> Navigate...
    --> Go to Frame Number

    Right-click selected clips and/or sequences in the Media Panel --> Navigate...
    --> Go to Frame Number

To Install:

    For all users, copy this file to:
    /opt/Autodesk/shared/python/

    For a specific user on Linux, copy this file to:
    /home/<user_name>/flame/python/

    For a specific user on Mac, copy this file to:
    /Users/<user_name>/Library/Preferences/Autodesk/flame/python/
"""

import flame
from PySide6 import QtCore, QtGui, QtWidgets

from go_to_frame_number_pyflame_button import PyFlameButton
from go_to_frame_number_pyflame_label import PyFlameLabel
from go_to_frame_number_pyflame_slider import PyFlameSlider

TITLE = 'Go to Frame Number'
VERSION_INFO = (3, 0, 1)
VERSION = '.'.join([str(num) for num in VERSION_INFO])
TITLE_VERSION = f'{TITLE} v{VERSION}'

MESSAGE_PREFIX = '[PYTHON]'


class GoToFrameNumber:
    """For moving the positioner to a frame number on a selection of timelines.

    Attributes:
        frame: The destination frame number for the positioners stored as an integer.
        selection: Passed along by the Flame app.
        window_size: A dictorionary of the starting X & Y dimension of the window.
    """

    def __init__(self, selection):
        """Start it up!

        Args:
            selection: A list of the selected Flame PyClip or PySequence objects.
        """
        self.selection = selection

        self.frame = 1

        self.message(TITLE_VERSION)
        self.message(f'Script called from {__file__}')

        self.window_size = {'x': 360, 'y': 130}

        self.main_window()

    @staticmethod
    def message(string):
        """Print message to shell window and append global MESSAGE_PREFIX."""
        print(' '.join([MESSAGE_PREFIX, string]))

    def go_to_frame(self):
        """Loop through the selections and move position to frame on each."""
        for clip in self.selection:
            clip.current_time = self.frame
            self.message(f'{clip.name.get_value()} positioner moved to '
                         f'frame {self.frame}')

    def main_window(self):
        """The only popup window."""

        def get_frame_number():
            """Store frame number."""
            self.frame = int(self.frame_slider.text())

        def okay_button():
            """Execute when ok is pressed."""
            self.go_to_frame()
            self.window.close()
            self.message('Done!')

        def cancel_button():
            """Execute when cancel is pressed."""
            self.window.close()
            self.message('Cancelled!')

        self.window = QtWidgets.QWidget()
        self.window.setMinimumSize(self.window_size['x'], self.window_size['y'])
        self.window.setStyleSheet('background-color: #272727')
        self.window.setWindowTitle(TITLE_VERSION)

        # FlameLineEdit class needs this
        self.window.setFocusPolicy(QtCore.Qt.StrongFocus)

        # Labels
        self.frame_label = PyFlameLabel('Frame')

        # Slider
        self.frame_slider = PyFlameSlider(self.frame, 1, 9999, False)
        self.frame_slider.textChanged.connect(get_frame_number)

        # Buttons
        self.ok_btn = PyFlameButton('Ok', okay_button, button_color='blue')
        self.cancel_btn = PyFlameButton('Cancel', cancel_button)

        # Shortcuts
        self.shortcut_enter = QtGui.QShortcut(
                QtGui.QKeySequence('Enter'), self.ok_btn, okay_button)
        self.shortcut_escape = QtGui.QShortcut(
                QtGui.QKeySequence('Escape'), self.cancel_btn, cancel_button)
        self.shortcut_return = QtGui.QShortcut(
                QtGui.QKeySequence('Return'), self.ok_btn, okay_button)

        # Layout
        self.grid = QtWidgets.QGridLayout()
        self.grid.setVerticalSpacing(10)
        self.grid.setHorizontalSpacing(10)

        self.grid.addWidget(self.frame_label, 0, 0)
        self.grid.addWidget(self.frame_slider, 0, 1)

        self.hbox = QtWidgets.QHBoxLayout()
        self.hbox.addStretch(1)
        self.hbox.addWidget(self.cancel_btn)
        self.hbox.addWidget(self.ok_btn)

        self.vbox = QtWidgets.QVBoxLayout()
        self.vbox.setContentsMargins(20, 20, 20, 20)
        self.vbox.addLayout(self.grid)
        self.vbox.addSpacing(20)
        self.vbox.addLayout(self.hbox)

        self.window.setLayout(self.vbox)

        # Center Window
        resolution = QtGui.QGuiApplication.primaryScreen().screenGeometry()

        self.window.move(resolution.center().x() - self.window_size['x'] / 2,
                         resolution.center().y() - self.window_size['y'] / 2)

        self.window.show()

        return self.window


def scope_clip(selection):
    """Filter for timeline objects."""
    valid_objects = (
            flame.PyClip,
            flame.PySequence)

    return all(isinstance(item, valid_objects) for item in selection)


def get_media_panel_custom_ui_actions():
    """Python hook to add item to Media Panel or Desktop Reels right click menu."""
    return [{'name': 'Navigate...',
             'actions': [{'name': 'Go to Frame Number',
                          'isVisible': scope_clip,
                          'execute': GoToFrameNumber,
                          'minimumVersion': '2025.0.0.0',
                        }]
            }]
