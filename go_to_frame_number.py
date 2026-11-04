"""
Script Name: Go to Frame Number
Written by: Kieran Hanrahan

Script Version: 3.0.1
Flame Version: 2025

URL: http://github.com/khanrahan/go-to-frame-number

Creation Date: 10.26.22
Update Date: 04.10.25

Description:

    Takes one or more selected clips and/or sequences and moves the
    positioner to a specific frame number.

Menus:

    Right-click selected clips and/or sequences on the Desktop Reels -->
    Navigate... --> Go to Frame Number

    Right-click selected clips and/or sequences in the Media Panel -->
    Navigate... --> Go to Frame Number

To Install:

    For all users, copy this file to:
    /opt/Autodesk/shared/python/

    For a specific user on Linux, copy this file to:
    /home/<user_name>/flame/python/

    For a specific user on Mac, copy this file to:
    /Users/<user_name>/Library/Preferences/Autodesk/flame/python/
"""  # noqa: D205, D212, D415

from __future__ import annotations

from typing import Any

import flame
from PySide6 import QtWidgets

from go_to_frame_number_window_main import WindowMain

TITLE = 'Go to Frame Number'
VERSION_INFO = (3, 0, 1)
VERSION = '.'.join([str(num) for num in VERSION_INFO])
TITLE_VERSION = f'{TITLE} v{VERSION}'

MESSAGE_PREFIX = '[PYTHON]'
FRAME_MIN = 1
FRAME_MAX = 9999
FRAME_START = 1


class GoToFrameNumber:
    """For moving the positioner to a frame number on a selection of timelines.

    Attributes:
        frame: The destination frame number for the positioners stored as an
            integer.
        selection: Passed along by the Flame app.
        window_size: A dictionary of the starting X & Y dimension of the
            window.
    """

    def __init__(self, selection: tuple[object, ...]) -> None:
        """Start it up!

        Args:
            selection: A tuple of the selected Flame PyClip or PySequence
                objects.
        """
        self.selection = selection

        self.frame = FRAME_START

        self._message(TITLE_VERSION)
        self._message(f'Script called from {__file__}')

        self.window_size = {'x': 360, 'y': 130}

        # Windows
        self._windows = {
            'parent': self._get_flame_parent(),
            'main': None,
        }
        self._windows['main'] = WindowMain(
            TITLE_VERSION, FRAME_START, FRAME_MIN, FRAME_MAX,
            self._windows['parent'])

        # Window Signals
        self._windows['main'].signal_ok.connect(self._on_ok_clicked)
        self._windows['main'].signal_cancel.connect(self._on_cancel_clicked)

        self._windows['main'].show()

    @staticmethod
    def _message(string: str) -> None:
        """Print message to shell window and append global MESSAGE_PREFIX."""
        print(' '.join([MESSAGE_PREFIX, string]))

    @staticmethod
    def _get_flame_parent() -> QtWidgets.QWidget | None:
        """Get the Flame main window QtWidget for use as parent window.

        Returns:
            The Flame main window if found, otherwise None. QtWidgets can
            accept None as a parent, so returning None is safe.
        """
        for widget in QtWidgets.QApplication.topLevelWidgets():
            if widget.objectName() == 'CF Main Window':
                return widget
        GoToFrameNumber._message('Could not find Flame main window!')
        return None

    def _on_ok_clicked(self) -> None:
        """Handle Ok button press."""
        self.frame = self._windows['main'].frame
        self._go_to_frame()
        self._windows['main'].close()
        self._message('Done!')

    def _on_cancel_clicked(self) -> None:
        """Handle Cancel button press."""
        self._windows['main'].close()
        self._message('Cancelled!')

    def _go_to_frame(self) -> None:
        """Loop through the selections and move position to frame on each."""
        for clip in self.selection:
            clip.current_time = self.frame
            self._message(f'{clip.name.get_value()} positioner moved to '
                          f'frame {self.frame}')


def scope_selection_media_panel(selection: tuple[object, ...]) -> bool:
    """Filter for timeline objects.

    Args:
        selection: Tuple of selected Flame objects to validate.

    Returns:
        True if all items are PyClip or PySequence objects.
    """
    valid_objects = (
            flame.PyClip,
            flame.PySequence)

    return all(isinstance(item, valid_objects) for item in selection)


def get_media_panel_custom_ui_actions() -> list[dict[str, Any]]:
    """Add right click menu item to Media Panel or Desktop Reels."""
    menu_name = 'Navigate...'
    action = {
        'name': 'Go to Frame Number',
        'isVisible': scope_selection_media_panel,
        'execute': GoToFrameNumber,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': menu_name, 'actions': [action]}
    return [menu]
