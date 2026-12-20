"""Main Window Module.

This module provides the WindowMain widget class for the main application
interface.
"""

from __future__ import annotations

from PySide6 import QtCore, QtGui, QtWidgets

from go_to_frame_number_pyflame_button import PyFlameButton
from go_to_frame_number_pyflame_label import PyFlameLabel
from go_to_frame_number_pyflame_slider import PyFlameSlider
from go_to_frame_number_pyflame_window_mixin import WindowMixin


class WindowMain(WindowMixin, QtWidgets.QWidget):
    """Main application window for Go to Frame Number.

    This class provides the primary interface for the application, including:
    - Frame number slider
    - OK/Cancel action buttons

    The window uses Qt signals to communicate user interactions to the
    controller class (GoToFrameNumber), following a view-controller pattern.

    Attributes:
        signal_ok: Emitted when OK button is clicked or Enter/Return is
            pressed.
        signal_cancel: Emitted when Cancel button is clicked or Escape is
            pressed.
    """
    signal_ok = QtCore.Signal()
    signal_cancel = QtCore.Signal()

    def __init__(
            self,
            title_version: str,
            frame_min: int,
            frame_max: int,
            parent_widget: QtWidgets.QWidget | None = None
    ) -> None:
        """Initialize the main window instance.

        Args:
            title_version: Window title string to display.
            frame_min: Lowest frame number the slider allows.
            frame_max: Highest frame number the slider allows.
            parent_widget: Optional parent Qt widget.

        Notes:
            PySide can behave unexpectedly when a parent widget is not
            provided. For example, the WindowMain could get lost behind the
            Flame app window.
        """
        super().__init__(parent=parent_widget)
        self.title_version = title_version
        self._labels = {}
        self._buttons = {}
        self._sliders = {}
        self._shortcuts = {}
        self._layouts = {}
        self._init_window(frame_min, frame_max)

    def _init_labels(self) -> None:
        """Initialize all label widgets used in the window."""
        self._labels['frame'] = PyFlameLabel('Frame')

    def _init_sliders(self, frame_min: int, frame_max: int) -> None:
        """Initialize all slider widgets used in the window.

        Args:
            frame_min: Lowest frame number the slider allows.
            frame_max: Highest frame number the slider allows.
        """
        self._sliders['frame'] = PyFlameSlider(
            frame_min, frame_min, frame_max)

    def _init_buttons(self) -> None:
        """Initialize all button widgets used in the window."""
        self._buttons['ok'] = PyFlameButton('Ok', button_color='blue')
        self._buttons['ok'].clicked.connect(self._emit_ok)
        self._buttons['cancel'] = PyFlameButton('Cancel')
        self._buttons['cancel'].clicked.connect(self._emit_cancel)

    def _emit_ok(self) -> None:
        """Emit signal_ok without the checked state clicked passes."""
        self.signal_ok.emit()

    def _emit_cancel(self) -> None:
        """Emit signal_cancel without the checked state clicked passes."""
        self.signal_cancel.emit()

    def _init_shortcuts(self) -> None:
        """Initialize all keyboard shortcuts used in the window."""
        self._shortcuts['enter'] = QtGui.QShortcut(
            QtGui.QKeySequence('Enter'), self._buttons['ok'],
            self.signal_ok.emit)
        self._shortcuts['return'] = QtGui.QShortcut(
            QtGui.QKeySequence('Return'), self._buttons['ok'],
            self.signal_ok.emit)
        self._shortcuts['escape'] = QtGui.QShortcut(
            QtGui.QKeySequence('Escape'), self._buttons['cancel'],
            self.signal_cancel.emit)

    def _init_layouts(self) -> None:
        """Initialize and configure all layout managers for the window."""
        self._layouts['grid'] = QtWidgets.QGridLayout()
        self._layouts['grid'].setVerticalSpacing(10)
        self._layouts['grid'].setHorizontalSpacing(10)
        self._layouts['grid'].addWidget(self._labels['frame'], 0, 0)
        self._layouts['grid'].addWidget(self._sliders['frame'], 0, 1)

        self._layouts['hbox'] = QtWidgets.QHBoxLayout()
        self._layouts['hbox'].addStretch(1)
        self._layouts['hbox'].addWidget(self._buttons['cancel'])
        self._layouts['hbox'].addWidget(self._buttons['ok'])

        self._layouts['vbox'] = QtWidgets.QVBoxLayout()
        self._layouts['vbox'].setContentsMargins(20, 20, 20, 20)
        self._layouts['vbox'].addLayout(self._layouts['grid'])
        self._layouts['vbox'].addSpacing(20)
        self._layouts['vbox'].addLayout(self._layouts['hbox'])

    def _init_window(self, frame_min: int, frame_max: int) -> None:
        """Build and configure the complete window interface.

        Sets window properties (size, style, title, flags), initializes all
        widgets (labels, sliders, buttons), arranges them in layouts, sets
        the main layout, and centers the window on screen.

        Args:
            frame_min: Lowest frame number the slider allows.
            frame_max: Highest frame number the slider allows.
        """
        self.setMinimumSize(360, 130)
        self.setStyleSheet('background-color: #272727')
        self.setWindowTitle(self.title_version)

        # Mac needs this to close the window
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        # Keeps on top of Flame but not other windows
        self.setWindowFlags(QtCore.Qt.Tool)

        # Widgets
        self._init_labels()
        self._init_sliders(frame_min, frame_max)
        self._init_buttons()
        self._init_shortcuts()

        # Layouts
        self._init_layouts()
        self.setLayout(self._layouts['vbox'])

        # Center window
        self._center_window()

    @property
    def frame(self) -> int:
        """The frame number on the slider. Can be set.

        Returns:
            The frame number currently shown on the slider.
        """
        return self._sliders['frame'].value()

    @frame.setter
    def frame(self, frame: int) -> None:
        self._sliders['frame'].set_value(frame)
