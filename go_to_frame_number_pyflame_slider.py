"""PyFlame Slider Widget Module.

Script Version: 3.1.0
URL: http://www.github.com/khanrahan/
Creation Date: 11.04.26
Update Date: 12.14.26

Description:
    This module provides the PyFlameSlider widget class for creating
    Flame-themed drag sliders with a built-in calculator.

Credits:
    All the credit goes to Mike Vaglienty and his incredible PyFlame Library
    that he has very generously shared with us. You can find more information
    about the library and its usage at http://logik-portal.com/#pyflame/
"""

import contextlib
import operator
import re
from collections.abc import Callable
from functools import partial
from typing import NamedTuple

from PySide6 import QtCore, QtGui, QtWidgets

from go_to_frame_number_pyflame_colors import PyFlameColors

# Errors raised by evaluating what the user typed into the calculator
_CALC_ERRORS = (
    NameError,
    OverflowError,
    RecursionError,
    SyntaxError,
    TypeError,
    ValueError,
    ZeroDivisionError,
)

# The calculator line may start with one of these, to apply it to the slider
_OPERATORS = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.truediv,
}


def _check_no_power(expression: str) -> None:
    """Check that a calculator expression does not use the power operator.

    Args:
        expression: The expression to check.

    Raises:
        ValueError: If the expression contains '**'.
    """
    if '**' in expression:
        raise ValueError('the power operator is not allowed')


def _evaluate(expression: str) -> int | float:
    """Evaluate a calculator expression.

    The calculator only lets digits and arithmetic operators be typed, which
    is why eval is used. Leading zeros are removed from each number first,
    since Python rejects a number such as 007. The result is still checked to
    be a number as a safeguard.

    Args:
        expression: The expression to evaluate.

    Returns:
        The number the expression evaluates to.

    Raises:
        TypeError: If the expression does not evaluate to a number.
        ValueError: If the expression uses the power operator.
        OverflowError: If the number is too big to be a float.
        SyntaxError: If the expression is not valid.
        ZeroDivisionError: If the expression divides by zero.
    """
    _check_no_power(expression)

    expression = re.sub(r'(?<![\d.])0+(?=\d)', '', expression)
    result = eval(expression)

    if not isinstance(result, (int, float)):
        raise TypeError(
            f'expression must give a number, got {type(result).__name__}')

    # Integers too big for a float would fail later, so fail here
    float(result)

    return result


def _line_edit_stylesheet(
        color: str,
        background: str,
        selection_color: str,
        selection_background: str
) -> str:
    """Build a PyFlameSlider stylesheet.

    Every state of the slider is built here so that they all share the same
    font size and keep the disabled and tooltip rules.

    Args:
        color: Text color.
        background: Background color.
        selection_color: Selected text color.
        selection_background: Selected text background color.

    Returns:
        The stylesheet as a string.
    """
    return f"""
        QLineEdit {{
            color: {color};
            background-color: {background};
            selection-color: {selection_color};
            selection-background-color: {selection_background};
            border: none;
            padding-left: 5px;
            font: 14px 'Discreet'}}
        QLineEdit:hover {{
            border: 1px solid {PyFlameColors.BORDER_HOVER}}}
        QLineEdit:disabled {{
            color: {PyFlameColors.TEXT_SECONDARY};
            background-color: {PyFlameColors.BG_WIDGET_LIGHT}}}
        QToolTip {{
            color: {PyFlameColors.TEXT_TOOLTIP};
            background-color: {PyFlameColors.BG_MEDIUM};
            border: 10px solid {PyFlameColors.BG_MEDIUM}}}"""


class _SliderBar(QtWidgets.QSlider):
    """Thin read-only bar drawn along the bottom of a PyFlameSlider.

    The bar mirrors the value of the slider it belongs to and cannot be
    interacted with.
    """

    _HEIGHT = 4
    _STYLESHEET = f"""
        QSlider {{
            color: {PyFlameColors.BG_WIDGET_LIGHT};
            background-color: {PyFlameColors.SLIDER_BAR_BG}}}
        QSlider::groove {{
            color: {PyFlameColors.SLIDER_BAR_BG};
            background-color: {PyFlameColors.SLIDER_BAR_BG}}}
        QSlider::handle:horizontal {{
            background-color: {PyFlameColors.SLIDER_BAR_HANDLE};
            width: 3px}}
        QSlider::disabled {{
            color: {PyFlameColors.TEXT_SECONDARY};
            background-color: {PyFlameColors.BG_WIDGET_LIGHT}}}"""

    def __init__(
            self,
            start_value: int,
            min_value: int,
            max_value: int,
            slider_width: int
    ) -> None:
        """Initialize the _SliderBar instance.

        Args:
            start_value: Initial position of the bar.
            min_value: Minimum position of the bar.
            max_value: Maximum position of the bar.
            slider_width: Width of the bar in pixels.
        """
        super().__init__()

        self.setMaximumHeight(self._HEIGHT)
        self.setMinimumWidth(slider_width)
        self.setMaximumWidth(slider_width)
        self.setMinimum(min_value)
        self.setMaximum(max_value)
        self.setValue(start_value)
        self.setOrientation(QtCore.Qt.Horizontal)
        self.setStyleSheet(self._STYLESHEET)
        self.setDisabled(True)
        self.raise_()


class _CalculatorButton(QtWidgets.QPushButton):
    """Push button used on the keypad of the slider calculator."""

    _STYLESHEET = f"""
        QPushButton {{
            color: {PyFlameColors.TEXT_PRIMARY};
            background-color: {PyFlameColors.BG_DARK};
            border: none;
            font: 14px 'Discreet'}}
        QPushButton:hover {{
            border: 1px solid {PyFlameColors.BORDER_HOVER}}}
        QPushButton:pressed {{
            color: {PyFlameColors.TEXT_HOVER};
            background-color: {PyFlameColors.BG_PRESSED};
            border: none}}
        QPushButton:disabled {{
            color: {PyFlameColors.TEXT_DISABLED};
            background-color: {PyFlameColors.BG_DARK};
            border: none}}"""

    def __init__(
            self,
            button_name: str,
            width: int,
            height: int,
            parent: QtWidgets.QWidget,
            connect: Callable[..., None] | None = None
    ) -> None:
        """Initialize the _CalculatorButton instance.

        Args:
            button_name: Text to display on the button.
            width: Fixed width of the button in pixels.
            height: Fixed height of the button in pixels.
            parent: Widget that owns the button.
            connect: Callback to execute when the button is clicked. If None
                the button is not connected to anything.
        """
        super().__init__()

        self.setText(button_name)
        self.setParent(parent)
        self.setMinimumSize(width, height)
        self.setMaximumSize(width, height)
        self.setFocusPolicy(QtCore.Qt.NoFocus)
        if connect is not None:
            self.clicked.connect(connect)
        self.setStyleSheet(self._STYLESHEET)


class _ButtonSpec(NamedTuple):
    """Position and behaviour of one calculator keypad button.

    Attributes:
        label: Text shown on the button.
        action: Name of a calculator action, or the character to insert into
            the calculator line for any other value.
        row: Grid row of the button.
        column: Grid column of the button.
        width: Fixed width of the button in pixels.
        height: Fixed height of the button in pixels.
        row_span: Number of grid rows the button covers.
        column_span: Number of grid columns the button covers.
    """

    label: str
    action: str
    row: int
    column: int
    width: int = 40
    height: int = 28
    row_span: int = 1
    column_span: int = 1


class _Calculator(QtWidgets.QWidget):
    """Popup calculator that sets the value of a PyFlameSlider.

    The calculator deletes itself when closed and restores the stylesheet of
    the slider that opened it.
    """

    _VERSION = '1.2'
    _WIDTH = 210
    _HEIGHT = 280
    _CURSOR_OFFSET_X = 110
    _CURSOR_OFFSET_Y = 290
    _ALLOWED_CHARACTERS = r'[0-9/*+\-.]+'

    _BUTTONS = (
        _ButtonSpec('', 'null', 2, 0),
        _ButtonSpec('+/-', 'plus_minus', 2, 1),
        _ButtonSpec('Add', 'add', 2, 2),
        _ButtonSpec('Sub', 'sub', 2, 3),
        _ButtonSpec('C', 'clear', 3, 0),
        _ButtonSpec('=', 'equals', 3, 1),
        _ButtonSpec('/', '/', 3, 2),
        _ButtonSpec('*', '*', 3, 3),
        _ButtonSpec('7', '7', 4, 0),
        _ButtonSpec('8', '8', 4, 1),
        _ButtonSpec('9', '9', 4, 2),
        _ButtonSpec('-', '-', 4, 3),
        _ButtonSpec('4', '4', 5, 0),
        _ButtonSpec('5', '5', 5, 1),
        _ButtonSpec('6', '6', 5, 2),
        _ButtonSpec('+', '+', 5, 3),
        _ButtonSpec('1', '1', 6, 0),
        _ButtonSpec('2', '2', 6, 1),
        _ButtonSpec('3', '3', 6, 2),
        _ButtonSpec('Enter', 'enter', 6, 3, height=61, row_span=2),
        _ButtonSpec('0', '0', 7, 0, width=89, column_span=2),
        _ButtonSpec('.', '.', 7, 2),
    )

    _STYLESHEET_WINDOW = f'background-color: {PyFlameColors.BG_DARKER}'
    _STYLESHEET_LABEL = f"""
        color: {PyFlameColors.TEXT_PRIMARY};
        background-color: {PyFlameColors.BG_DARK};
        font: 14px 'Discreet'"""
    _STYLESHEET_LINE_EDIT = f"""
        QLineEdit {{
            color: {PyFlameColors.TEXT_PRIMARY};
            background-color: {PyFlameColors.BG_WIDGET_LIGHT};
            selection-color: {PyFlameColors.SELECTION_TEXT};
            selection-background-color: {PyFlameColors.SELECTION_BG};
            border: none;
            padding-left: 5px;
            font: 14px 'Discreet'}}"""
    _STYLESHEET_PLUS_MINUS = f"""
        color: {PyFlameColors.TEXT_PRIMARY};
        background-color: {PyFlameColors.BG_WIDGET};
        font: 14px 'Discreet'"""

    # Type hints for instance attributes
    _actions: dict[str, Callable[..., None]]
    _clean_line: bool
    _line_edit: QtWidgets.QLineEdit
    _slider: 'PyFlameSlider'

    def __init__(self, slider: 'PyFlameSlider') -> None:
        """Initialize the _Calculator instance.

        Builds the calculator window and shows it just above the cursor.

        Args:
            slider: The slider whose value the calculator sets.
        """
        super().__init__()

        self._slider = slider
        self._clean_line = False
        self._actions = {
            'plus_minus': self._plus_minus,
            'add': partial(self._add_sub, 'add'),
            'sub': partial(self._add_sub, 'sub'),
            'clear': self._clear,
            'equals': self._equals,
            'enter': self._enter,
        }

        self.setMinimumSize(QtCore.QSize(self._WIDTH, self._HEIGHT))
        self.setMaximumSize(QtCore.QSize(self._WIDTH, self._HEIGHT))
        self.setWindowTitle(f'pyFlame Calc {self._VERSION}')
        self.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.Popup)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.destroyed.connect(slider._set_released_style)
        self.move(
            QtGui.QCursor.pos().x() - self._CURSOR_OFFSET_X,
            QtGui.QCursor.pos().y() - self._CURSOR_OFFSET_Y)
        self.setStyleSheet(self._STYLESHEET_WINDOW)

        # Title label
        label = QtWidgets.QLabel('Calculator', self)
        label.setAlignment(QtCore.Qt.AlignCenter)
        label.setMinimumHeight(28)
        label.setStyleSheet(self._STYLESHEET_LABEL)

        # Calculator line
        self._line_edit = QtWidgets.QLineEdit('', self)
        self._line_edit.setMinimumHeight(28)
        self._line_edit.setFocus()
        self._line_edit.returnPressed.connect(self._enter)
        self._line_edit.setStyleSheet(self._STYLESHEET_LINE_EDIT)

        # Limit characters that can be entered into the line
        regex = QtCore.QRegularExpression(self._ALLOWED_CHARACTERS)
        self._line_edit.setValidator(QtGui.QRegularExpressionValidator(regex))

        # Layout
        grid = QtWidgets.QGridLayout()
        grid.setVerticalSpacing(5)
        grid.setHorizontalSpacing(5)
        grid.addWidget(label, 0, 0, 1, 4)
        grid.addWidget(self._line_edit, 1, 0, 1, 4)

        for spec in self._BUTTONS:
            grid.addWidget(
                self._make_button(spec),
                spec.row, spec.column, spec.row_span, spec.column_span)

        self.setLayout(grid)
        self.show()

    def _make_button(self, spec: _ButtonSpec) -> _CalculatorButton:
        """Create a keypad button.

        Args:
            spec: Description of the button to create.

        Returns:
            The new button, parented to the calculator.
        """
        # The blank button is disabled and not connected to anything
        connect = None
        if spec.action != 'null':
            connect = self._actions.get(spec.action) or partial(
                self._button_press, spec.action)

        button = _CalculatorButton(
            spec.label, spec.width, spec.height, self, connect)

        if spec.action == 'null':
            button.setDisabled(True)
        elif spec.action == 'plus_minus':
            button.setStyleSheet(self._STYLESHEET_PLUS_MINUS)

        return button

    def _clear(self) -> None:
        """Empty the calculator line."""
        self._line_edit.setText('')

    def _button_press(self, key: str) -> None:
        """Insert a character into the calculator line.

        If the previous result is still showing, the line is cleared first.

        Args:
            key: Character to insert.
        """
        if self._clean_line:
            self._line_edit.setText('')

        self._line_edit.insert(key)

        self._clean_line = False

    def _plus_minus(self) -> None:
        """Flip the sign of the number in the calculator line."""
        # An expression such as 5+5 has no single sign to flip
        if self._line_edit.text():
            with contextlib.suppress(ValueError):
                self._line_edit.setText(str(float(self._line_edit.text()) * -1))

    def _add_sub(self, key: str) -> None:
        """Add or subtract the calculator line to or from the slider value.

        A line that is not valid is left as it is.

        Args:
            key: Either 'add' or 'sub'.
        """
        if self._line_edit.text() == '':
            self._line_edit.setText('0')

        try:
            calc_num = _evaluate(self._line_edit.text())
        except _CALC_ERRORS:
            return

        self._line_edit.setText(str(calc_num))

        if key == 'add':
            self._slider.set_value(self._slider.value() + calc_num)
        else:
            self._slider.set_value(self._slider.value() - calc_num)

        self._clean_line = True

    def _enter(self) -> None:
        """Apply the calculator line to the slider and close the calculator.

        If the line is not valid the slider is not changed and the calculator
        stays open with the line as it was typed.
        """
        if self._clean_line:
            self.close()
            return

        if self._line_edit.text():
            try:
                # If only single number set slider value to that number
                new_value = float(self._line_edit.text())
            except ValueError:
                # Do math
                try:
                    new_value = self._calculate_entry()
                except _CALC_ERRORS:
                    return

            self._slider.set_value(new_value)

        self._close_calculator()

    def _equals(self) -> None:
        """Evaluate the calculator line and show the result.

        If the line is not valid it is left as it is.
        """
        if self._line_edit.text() == '':
            self._line_edit.setText('0')

        try:
            calc = _evaluate(self._line_edit.text())
        except _CALC_ERRORS:
            return

        self._line_edit.setText(str(calc))

    def _calculate_entry(self) -> float:
        """Evaluate the calculator line, relative to the slider if needed.

        A line starting with an operator is applied to the current slider
        value. The result is also shown in the calculator line, which is left
        as it is if the line is not valid.

        Returns:
            The result of the calculation.

        Raises:
            TypeError: If the line does not evaluate to a number.
            ValueError: If the line uses the power operator.
            OverflowError: If the result is too big to be a float.
            SyntaxError: If the line is not valid.
            ZeroDivisionError: If the line divides by zero.
        """
        calc_line = self._line_edit.text()
        calc_operator = _OPERATORS.get(calc_line[:1])

        if calc_operator:
            calc = calc_operator(
                self._slider.value(), _evaluate(calc_line[1:]))
        else:
            calc = _evaluate(calc_line)

        calc = float(calc)
        self._line_edit.setText(str(calc))

        return calc

    def _close_calculator(self) -> None:
        """Close the calculator and restore the slider stylesheet."""
        self.close()
        self._slider._set_released_style()


class PyFlameSlider(QtWidgets.QLineEdit):
    """Custom PyFlame Slider Widget.

    A custom read-only line edit with Flame-style theming that acts as a drag
    slider. Dragging left or right changes the value, holding Ctrl multiplies
    the change by 10 and holding Shift multiplies it by 0.10. Clicking without
    dragging (releasing within 10 pixels of the press) opens a calculator for
    typing a value or applying math to the current value. A thin bar along
    the bottom of the widget shows where the value sits between the minimum
    and maximum.

    Examples:
        Basic usage:
            >>> slider = PyFlameSlider(0, -20, 20)

        Float values:
            >>> slider = PyFlameSlider(0.5, 0, 1, value_is_float=True)

        With custom width:
            >>> slider = PyFlameSlider(0, -20, 20, slider_width=150)

        Change the range and drag step:
            >>> slider.set_minimum(-100)
            >>> slider.set_maximum(100)
            >>> slider.set_steps(5)
    """

    _DEFAULT_WIDTH = 110
    _MINIMUM_HEIGHT = 28
    _CLICK_TOLERANCE = 10
    _FLOAT_DRAG_DIVISOR = 100
    _CTRL_MULTIPLIER = 10
    _SHIFT_MULTIPLIER = 0.10
    # QSlider only holds ints, so a float slider's bar works in hundredths
    _BAR_SCALE = 100

    _STYLESHEET = _line_edit_stylesheet(
        color=PyFlameColors.TEXT_PRIMARY,
        background=PyFlameColors.BG_WIDGET_LIGHT,
        selection_color=PyFlameColors.SELECTION_TEXT,
        selection_background=PyFlameColors.SELECTION_BG)

    _STYLESHEET_PRESSED = _line_edit_stylesheet(
        color=PyFlameColors.TEXT_SELECTED,
        background=PyFlameColors.BG_LINEEDIT_FOCUS,
        selection_color=PyFlameColors.TEXT_PRIMARY,
        selection_background=PyFlameColors.BG_LINEEDIT_FOCUS)

    _STYLESHEET_RELEASED = _line_edit_stylesheet(
        color=PyFlameColors.TEXT_PRIMARY,
        background=PyFlameColors.BG_WIDGET_LIGHT,
        selection_color=PyFlameColors.TEXT_PRIMARY,
        selection_background=PyFlameColors.BG_WIDGET_LIGHT)

    # Type hints for instance attributes
    _calculator: _Calculator
    _max_value: int | float
    _min_value: int | float
    _pos_at_press: QtCore.QPoint | None
    _slider_bar: _SliderBar
    _steps: int | float
    _value_at_press: int | float | None
    _value_is_float: bool
    _vbox: QtWidgets.QVBoxLayout

    def _check_start_value(self, start_value: int | float) -> None:
        """Validate start_value parameter.

        Args:
            start_value: Initial value to validate.

        Raises:
            TypeError: If start_value is not an int or float.
        """
        if not isinstance(start_value, (int, float)):
            raise TypeError(
                f'start_value must be an int or float, '
                f'got {type(start_value).__name__}')

    def _check_min_value(self, min_value: int | float) -> None:
        """Validate min_value parameter.

        Args:
            min_value: Minimum value to validate.

        Raises:
            TypeError: If min_value is not an int or float.
        """
        if not isinstance(min_value, (int, float)):
            raise TypeError(
                f'min_value must be an int or float, '
                f'got {type(min_value).__name__}')

    def _check_max_value(self, max_value: int | float) -> None:
        """Validate max_value parameter.

        Args:
            max_value: Maximum value to validate.

        Raises:
            TypeError: If max_value is not an int or float.
        """
        if not isinstance(max_value, (int, float)):
            raise TypeError(
                f'max_value must be an int or float, '
                f'got {type(max_value).__name__}')

    def _check_value_range(
            self, min_value: int | float, max_value: int | float) -> None:
        """Validate value range relationship.

        Args:
            min_value: Minimum value to validate.
            max_value: Maximum value to validate.

        Raises:
            ValueError: If min_value > max_value.
        """
        if min_value > max_value:
            raise ValueError(
                f'min_value ({min_value}) must be <= max_value ({max_value})')

    def _check_value_is_float(self, value_is_float: bool) -> None:
        """Validate value_is_float parameter.

        Args:
            value_is_float: Float mode flag to validate.

        Raises:
            TypeError: If value_is_float is not a boolean.
        """
        if not isinstance(value_is_float, bool):
            raise TypeError(
                f'value_is_float must be a boolean, '
                f'got {type(value_is_float).__name__}')

    def _check_slider_width(self, slider_width: int) -> None:
        """Validate slider_width parameter.

        Args:
            slider_width: Widget width to validate.

        Raises:
            TypeError: If slider_width is not an integer.
            ValueError: If slider_width is not positive.
        """
        if not isinstance(slider_width, int):
            raise TypeError(
                f'slider_width must be an integer, '
                f'got {type(slider_width).__name__}')
        if slider_width <= 0:
            raise ValueError(
                f'slider_width must be positive, got {slider_width}')

    def _check_value(self, value: int | float) -> None:
        """Validate value parameter.

        Args:
            value: Value to validate.

        Raises:
            TypeError: If value is not an int or float.
        """
        if not isinstance(value, (int, float)):
            raise TypeError(
                f'value must be an int or float, got {type(value).__name__}')

    def _check_steps(self, steps: int | float) -> None:
        """Validate steps parameter.

        Args:
            steps: Drag step size to validate.

        Raises:
            TypeError: If steps is not an int or float.
        """
        if not isinstance(steps, (int, float)):
            raise TypeError(
                f'steps must be an int or float, got {type(steps).__name__}')

    def __init__(
            self,
            start_value: int | float,
            min_value: int | float,
            max_value: int | float,
            value_is_float: bool = False,
            slider_width: int | None = None
    ) -> None:
        """Initialize the PyFlameSlider instance.

        Validates all parameters, applies default values if not provided, and
        initializes the widget properties with Flame-themed styling. The
        widget is a read-only, non-focusable line edit that changes its value
        when dragged.

        Args:
            start_value: Initial value of the slider. Clamped to the range
                given by min_value and max_value.
            min_value: Minimum value of the slider.
            max_value: Maximum value of the slider. Must be >= min_value.
            value_is_float: If True the slider holds floats shown to two
                decimal places, otherwise it holds integers. Defaults to
                False.
            slider_width: Width of the widget in pixels. If None, defaults to
                110. Must be a positive integer.

        Raises:
            TypeError: If start_value, min_value or max_value are not numbers,
                if value_is_float is not a boolean, or if slider_width is not
                an integer (when provided).
            ValueError: If min_value > max_value, or if slider_width is not
                positive (when provided).
        """
        super().__init__()

        # Use default values if not provided
        if slider_width is None:
            slider_width = PyFlameSlider._DEFAULT_WIDTH

        # Validate parameters
        self._check_start_value(start_value)
        self._check_min_value(min_value)
        self._check_max_value(max_value)
        self._check_value_range(min_value, max_value)
        self._check_value_is_float(value_is_float)
        self._check_slider_width(slider_width)

        # Dimensions
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setMinimumHeight(self._MINIMUM_HEIGHT)
        self.setMinimumWidth(slider_width)
        self.setMaximumWidth(slider_width)

        # Store instance variables
        self._value_is_float = value_is_float
        self._min_value = min_value
        self._max_value = max_value
        self._steps = 1
        self._value_at_press = None
        self._pos_at_press = None

        # Value
        self.set_value(start_value)
        self.setReadOnly(True)

        # Focus policy
        self.setFocusPolicy(QtCore.Qt.NoFocus)

        # Stylesheet
        self.setStyleSheet(self._STYLESHEET)
        self.clearFocus()

        # Bar along the bottom of the widget
        self._slider_bar = _SliderBar(
            self._bar_position(self.value()),
            self._bar_position(min_value),
            self._bar_position(max_value),
            slider_width)
        self.textChanged.connect(self._sync_slider_bar)

        self._vbox = QtWidgets.QVBoxLayout(self)
        self._vbox.addWidget(self._slider_bar)
        self._vbox.setContentsMargins(0, 24, 0, 0)

    def _open_calculator(self) -> None:
        """Open the calculator popup."""
        self._calculator = _Calculator(self)

    def _set_released_style(self) -> None:
        """Apply the stylesheet used after a drag or the calculator."""
        self.setStyleSheet(self._STYLESHEET_RELEASED)

    def _bar_position(self, value: int | float) -> int:
        """Convert a value to a position on the bar.

        The bar is a QSlider, which only holds ints, so in float mode the
        value is scaled up to keep its decimals.

        Args:
            value: The value to convert.

        Returns:
            The position on the bar.
        """
        scale = self._BAR_SCALE if self._value_is_float else 1
        return round(value * scale)

    def _sync_slider_bar(self) -> None:
        """Move the bar to match the current value."""
        self._slider_bar.setValue(self._bar_position(self.value()))

    def _get_steps_multiplier(self, event: QtGui.QMouseEvent) -> int | float:
        """Get the drag multiplier for the modifier keys held.

        Args:
            event: The mouse event being handled.

        Returns:
            10 if Ctrl is held, 0.10 if Shift is held, otherwise 1.
        """
        steps_mult = 1

        if event.modifiers() == QtCore.Qt.ControlModifier:
            steps_mult = self._CTRL_MULTIPLIER
        elif event.modifiers() == QtCore.Qt.ShiftModifier:
            steps_mult = self._SHIFT_MULTIPLIER

        return steps_mult

    def mousePressEvent(self, event: QtGui.QMouseEvent) -> None:
        """Start a drag when the left mouse button is pressed.

        Args:
            event: The mouse event.
        """
        if event.buttons() == QtCore.Qt.LeftButton:
            self._value_at_press = self.value()
            self._pos_at_press = event.position().toPoint()
            self.setCursor(QtGui.QCursor(QtCore.Qt.SizeHorCursor))
            self.setStyleSheet(self._STYLESHEET_PRESSED)

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent) -> None:
        """End a drag, opening the calculator if the mouse barely moved.

        Args:
            event: The mouse event.
        """
        if event.button() == QtCore.Qt.LeftButton:
            # Ignore a release that has no matching press
            if self._pos_at_press is None:
                return

            # Open calculator if button is released within 10 pixels of click
            delta = event.position().toPoint() - self._pos_at_press

            if (abs(delta.x()) < self._CLICK_TOLERANCE
                    and abs(delta.y()) < self._CLICK_TOLERANCE):
                self._open_calculator()
            else:
                self._set_released_style()

            self._value_at_press = None
            self._pos_at_press = None
            self.setCursor(QtGui.QCursor(QtCore.Qt.IBeamCursor))
            return

        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event: QtGui.QMouseEvent) -> None:
        """Change the value as the mouse is dragged.

        Args:
            event: The mouse event.
        """
        if event.buttons() != QtCore.Qt.LeftButton:
            return

        if self._pos_at_press is None:
            return

        steps_mult = self._get_steps_multiplier(event)
        delta = event.position().toPoint().x() - self._pos_at_press.x()

        if self._value_is_float:
            delta /= self._FLOAT_DRAG_DIVISOR  # adjust sensitivity
        delta *= self._steps * steps_mult

        value = self._value_at_press + delta
        self.set_value(value)

        super().mouseMoveEvent(event)

    def set_minimum(self, value: int | float) -> None:
        """Set the minimum value.

        The bar's range follows, and the current value is clamped to the new
        range. The range has to be moved in an order that never inverts it,
        so to move it all above the current maximum, set the maximum first.

        Args:
            value: New minimum value.

        Raises:
            TypeError: If value is not an int or float.
            ValueError: If value is greater than the maximum. Nothing is
                changed.
        """
        self._check_min_value(value)
        self._check_value_range(value, self._max_value)

        self._min_value = value
        self._slider_bar.setMinimum(self._bar_position(value))
        self.set_value(self.value())

    def set_maximum(self, value: int | float) -> None:
        """Set the maximum value.

        The bar's range follows, and the current value is clamped to the new
        range. The range has to be moved in an order that never inverts it,
        so to move it all below the current minimum, set the minimum first.

        Args:
            value: New maximum value.

        Raises:
            TypeError: If value is not an int or float.
            ValueError: If value is less than the minimum. Nothing is
                changed.
        """
        self._check_max_value(value)
        self._check_value_range(self._min_value, value)

        self._max_value = value
        self._slider_bar.setMaximum(self._bar_position(value))
        self.set_value(self.value())

    def set_steps(self, steps: int | float) -> None:
        """Set the value change per pixel dragged.

        In integer mode the steps are never less than 1.

        Args:
            steps: New step size.

        Raises:
            TypeError: If steps is not an int or float.
        """
        self._check_steps(steps)

        if self._value_is_float:
            self._steps = steps
        else:
            self._steps = max(steps, 1)

    def value(self) -> int | float:
        """Get the current value.

        Returns:
            The value as an int, or as a float if the slider is in float mode.
        """
        if self._value_is_float:
            return float(self.text())
        return int(self.text())

    def set_value(self, value: int | float) -> None:
        """Set the current value, clamped to the minimum and maximum.

        In float mode the value is kept to two decimal places.

        Args:
            value: New value.

        Raises:
            TypeError: If value is not an int or float.
        """
        self._check_value(value)

        value = min(max(value, self._min_value), self._max_value)

        if self._value_is_float:
            # Keep float values to two decimal places
            self.setText(f'{float(value):.2f}')
        else:
            self.setText(str(int(value)))
