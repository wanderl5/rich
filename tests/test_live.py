"""Tests for live module."""

import io
from io import StringIO
from textwrap import dedent
from typing import List

import pytest

from rich.console import Console
from rich.live import Live
from rich.table import Table


def create_capture_console(
    width: int = 80,
    height: int = 24,
    force_terminal: bool = True,
    legacy_windows: bool = False,
    color_system: str = None,
) -> Console:
    """Create a console that captures output."""
    return Console(
        file=io.StringIO(),
        width=width,
        height=height,
        force_terminal=force_terminal,
        legacy_windows=legacy_windows,
        color_system=color_system,
        record=True,
    )


def test_live() -> None:
    """Test basic live functionality."""
    console = create_capture_console(width=80)
    console.begin_capture()
    with Live("hello", console=console, auto_refresh=False) as live:
        live.update("world", refresh=True)
    result = console.end_capture()
    assert "world" in result
    assert "\r" in result


def test_live_nested() -> None:
    """Test nested live displays."""
    console = create_capture_console(width=80)
    console.begin_capture()
    with Live("outer", console=console, auto_refresh=False) as outer:
        with Live("inner", console=console, auto_refresh=False) as inner:
            inner.update("inner2", refresh=True)
        outer.update("outer2", refresh=True)
    result = console.end_capture()
    assert "inner2" in result
    assert "outer2" in result


def test_live_update() -> None:
    """Test live update."""
    console = create_capture_console(width=80)
    console.begin_capture()
    with Live("foo", console=console, auto_refresh=False) as live:
        live.update("bar")
        live.refresh()
    result = console.end_capture()
    assert "bar" in result


def test_live_transient() -> None:
    """Test transient live display."""
    console = create_capture_console(width=80)
    console.begin_capture()
    with Live("hello", console=console, auto_refresh=False, transient=True):
        pass
    result = console.end_capture()
    assert "hello" not in result or "\x1b[2K" in result


def test_live_vertical_overflow() -> None:
    """Test live vertical overflow handling."""
    console = create_capture_console(width=80, height=5)
    console.begin_capture()
    lines = "\n".join([f"line {n}" for n in range(10)])
    with Live(lines, console=console, auto_refresh=False) as live:
        live.refresh()
    result = console.end_capture()
    assert "line" in result


def test_live_get_renderable() -> None:
    """Test live with callable renderable."""
    console = create_capture_console(width=80)
    console.begin_capture()
    renderable_value = "hello"

    def get_renderable():
        return renderable_value

    with Live(get_renderable=get_renderable, console=console, auto_refresh=False) as live:
        live.refresh()
        renderable_value = "world"
        live.refresh()
    result = console.end_capture()
    assert "hello" in result
    assert "world" in result


def test_live_no_refresh() -> None:
    """Test live without refresh."""
    console = create_capture_console(width=80)
    console.begin_capture()
    with Live("hello", console=console, auto_refresh=False) as live:
        live.update("world")
    result = console.end_capture()
    assert "hello" in result


def test_live_update_with_str() -> None:
    """Test live update with string."""
    console = create_capture_console(width=80)
    console.begin_capture()
    with Live(console=console, auto_refresh=False) as live:
        live.update("hello", refresh=True)
    result = console.end_capture()
    assert "hello" in result


def test_live_empty() -> None:
    """Regression test for https://github.com/Textualize/rich/issues/3796

    No NL should be written if there was nothing rendered.
    """

    from rich.console import Group

    console = create_capture_console(width=20, height=5)
    console.begin_capture()
    with Live(Group(), console=console, transient=True):
        pass
    result = console.end_capture()
    print(repr(result))
    assert "\n" not in result
    assert result == "\x1b[?25l\r\x1b[2K\x1b[?25h\r"


def test_live_incremental_refresh_mode() -> None:
    """Test incremental refresh mode doesn't throw errors."""
    output_buffer = StringIO()
    console = Console(
        width=20,
        height=10,
        force_terminal=True,
        legacy_windows=False,
        color_system=None,
        _environ={},
        file=output_buffer,
    )

    with Live(console=console, auto_refresh=False, refresh_mode="incremental") as live:
        display = "Step 0\n"
        live.update(display, refresh=True)
        display += "Step 1\n"
        live.update(display, refresh=True)

    output = output_buffer.getvalue()
    assert "Step 0" in output
    assert "Step 1" in output


def test_live_append_method() -> None:
    """Test the append method for incremental updates."""
    output_buffer = StringIO()
    console = Console(
        width=20,
        height=10,
        force_terminal=True,
        legacy_windows=False,
        color_system=None,
        _environ={},
        file=output_buffer,
    )

    with Live(console=console, auto_refresh=False) as live:
        content = "Line 1\n"
        live.append(content)
        content += "Line 2\n"
        live.append(content)
        content += "Line 3\n"
        live.append(content)

    output = output_buffer.getvalue()
    assert "Line 1" in output
    assert "Line 2" in output
    assert "Line 3" in output


def test_live_reset_method() -> None:
    """Test the reset method for incremental rendering."""
    output_buffer = StringIO()
    console = Console(
        width=20,
        height=10,
        force_terminal=True,
        legacy_windows=False,
        color_system=None,
        _environ={},
        file=output_buffer,
    )

    with Live(console=console, auto_refresh=False) as live:
        content = "Line 1\n"
        live.append(content)
        live.reset()
        content = "Line A\n"
        live.append(content)

    output = output_buffer.getvalue()
    assert "Line 1" in output
    assert "Line A" in output


def test_table_freeze_columns() -> None:
    """Test table column freezing for consistent column widths."""
    console = create_capture_console(width=40, height=10)
    console.begin_capture()

    table = Table()
    table.add_column("Name")
    table.add_column("Value")
    table.add_row("Short", "1")

    table.freeze_columns(console, console.options)

    original_widths = table._cached_widths

    table.add_row("Short2", "2")

    assert table._cached_widths == original_widths
    console.print(table)

    output = console.end_capture()
    assert "Short" in output
    assert "2" in output


def test_table_incremental_update() -> None:
    """Test table with incremental updates in Live mode."""
    console = create_capture_console(width=40, height=10)
    console.begin_capture()

    table = Table()
    table.add_column("ID")
    table.add_column("Name")
    table.add_row("1", "Item 1")

    with Live(table, console=console, auto_refresh=False) as live:
        live.refresh()
        table.add_row("2", "Item 2")
        live.refresh()
        table.add_row("3", "Item 3")
        live.refresh()

    output = console.end_capture()
    assert "Item 1" in output
    assert "Item 2" in output
    assert "Item 3" in output


def test_invalid_refresh_mode() -> None:
    """Test that invalid refresh mode raises assertion error."""
    console = create_capture_console()
    try:
        Live(console=console, refresh_mode="invalid")
        assert False, "Expected assertion error"
    except AssertionError as e:
        assert 'refresh_mode must be "full" or "incremental"' in str(e)


def test_live_incremental_with_styles() -> None:
    """Test that incremental rendering preserves styles."""
    from rich.text import Text
    
    output_buffer = StringIO()
    console = Console(
        width=40,
        height=20,
        force_terminal=True,
        legacy_windows=False,
        color_system="truecolor",
        _environ={},
        file=output_buffer,
    )

    table = Table()
    table.add_column("Name")
    table.add_column("Status")
    table.add_row("Item 1", Text("OK", style="green"))

    with Live(table, console=console, auto_refresh=False, refresh_mode="incremental") as live:
        live.refresh()
        table.add_row("Item 2", Text("ERROR", style="red"))
        live.refresh()

    output = output_buffer.getvalue()
    
    assert "\x1b[32m" in output, "Green style not preserved"
    assert "\x1b[31m" in output, "Red style not preserved"


def test_live_incremental_stop_no_full_rerender() -> None:
    """Test that stop() does not do a full rerender in incremental mode."""
    output_buffer = StringIO()
    console = Console(
        width=40,
        height=20,
        force_terminal=True,
        legacy_windows=False,
        color_system=None,
        _environ={},
        file=output_buffer,
    )

    content = "Line 1\n"

    with Live(content, console=console, auto_refresh=False, refresh_mode="incremental") as live:
        live.refresh()
        content += "Line 2\n"
        live.update(content, refresh=True)

    output = output_buffer.getvalue()
    
    assert output.count("Line 1") == 1, f"'Line 1' was re-rendered on stop: {output.count('Line 1')} times"
    assert output.count("Line 2") == 1, f"'Line 2' was re-rendered on stop: {output.count('Line 2')} times"


def test_table_with_live_incremental() -> None:
    """Test table with Live incremental mode and frozen columns."""
    output_buffer = StringIO()
    console = Console(
        width=40,
        height=20,
        force_terminal=True,
        legacy_windows=False,
        color_system=None,
        _environ={},
        file=output_buffer,
    )

    table = Table()
    table.add_column("ID")
    table.add_column("Name")
    table.add_row("1", "First")
    
    table.freeze_columns(console, console.options)

    with Live(table, console=console, auto_refresh=False, refresh_mode="incremental") as live:
        live.refresh()
        table.add_row("2", "Sec")
        live.refresh()
        table.add_row("3", "Third")
        live.refresh()

    output = output_buffer.getvalue()
    
    assert "First" in output
    assert "Sec" in output
    assert "Third" in output


def test_live_incremental_basic() -> None:
    """Test basic incremental rendering with text."""
    output_buffer = StringIO()
    console = Console(
        width=40,
        height=20,
        force_terminal=True,
        legacy_windows=False,
        color_system=None,
        _environ={},
        file=output_buffer,
    )

    with Live("", console=console, auto_refresh=False, refresh_mode="incremental") as live:
        live.update("First line\n", refresh=True)
        live.update("First line\nSecond line\n", refresh=True)
        live.update("First line\nSecond line\nThird line\n", refresh=True)

    output = output_buffer.getvalue()
    
    assert "First line" in output
    assert "Second line" in output
    assert "Third line" in output
