import io
from rich.console import Console
from rich.live import Live
from rich.table import Table


def test_live_incremental_no_duplicate_on_print() -> None:
    """Test that console.print() in Live incremental mode does not duplicate old content."""
    
    output_buffer = io.StringIO()
    console = Console(
        width=40,
        height=20,
        force_terminal=True,
        legacy_windows=False,
        color_system=None,
        _environ={},
        file=output_buffer,
    )

    with Live("Line 1\n", console=console, auto_refresh=False, refresh_mode="incremental") as live:
        live.refresh()
        console.print("LOG")
        live.update("Line 1\nLine 2\n", refresh=True)

    output = output_buffer.getvalue()
    
    assert output.count("Line 1") == 1, f"'Line 1' was duplicated: {output.count('Line 1')} times"
    assert "Line 2" in output
    assert "LOG" in output


def test_live_append_preserves_styles() -> None:
    """Test that append() preserves styles."""
    from rich.text import Text
    
    output_buffer = io.StringIO()
    console = Console(
        width=40,
        height=20,
        force_terminal=True,
        legacy_windows=False,
        color_system="truecolor",
        _environ={},
        file=output_buffer,
    )

    with Live("", console=console, auto_refresh=False, refresh_mode="incremental") as live:
        live.append(Text("OK", style="green"))
        live.append(Text("ERROR", style="red"))

    output = output_buffer.getvalue()
    
    assert "\x1b[32m" in output, "Green style not preserved"
    assert "\x1b[31m" in output, "Red style not preserved"
    assert "OK" in output
    assert "ERROR" in output


def test_table_incremental_no_duplicate_rows() -> None:
    """Test that table rows are not duplicated in incremental mode."""
    
    output_buffer = io.StringIO()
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

    with Live(table, console=console, auto_refresh=False) as live:
        live.refresh()
        table.add_row("2", "Sec")
        live.refresh()
        table.add_row("3", "Third")
        live.refresh()

    output = output_buffer.getvalue()
    
    assert output.count("First") == 1, f"'First' was duplicated: {output.count('First')} times"
    assert output.count("Sec") == 1, f"'Sec' was duplicated: {output.count('Sec')} times"
    assert output.count("Third") == 1, f"'Third' was duplicated: {output.count('Third')} times"


def test_table_incremental_bottom_border_position() -> None:
    """Test that bottom border appears after all rows in incremental mode."""
    
    output_buffer = io.StringIO()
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

    with Live(table, console=console, auto_refresh=False) as live:
        live.refresh()
        table.add_row("2", "Sec")
        live.refresh()

    output = output_buffer.getvalue()
    
    lines = output.split('\n')
    
    first_idx = -1
    second_idx = -1
    bottom_border_idx = -1
    
    for i, line in enumerate(lines):
        if 'First' in line and first_idx == -1:
            first_idx = i
        if 'Sec' in line and second_idx == -1:
            second_idx = i
        if '└' in line and bottom_border_idx == -1:
            bottom_border_idx = i
    
    assert first_idx < second_idx, f"First row should appear before Second row"
    assert second_idx < bottom_border_idx, f"Second row should appear before bottom border, but got first={first_idx}, second={second_idx}, bottom={bottom_border_idx}"


def test_table_incremental_column_width_stable() -> None:
    """Test that column widths remain stable when adding longer rows in incremental mode."""
    
    output_buffer = io.StringIO()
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
    table.add_row("1", "Short")

    with Live(table, console=console, auto_refresh=False) as live:
        live.refresh()
        table.add_row("2", "LongerName")
        live.refresh()

    output = output_buffer.getvalue()
    
    lines = output.split('\n')
    
    first_data_line = None
    second_data_line = None
    
    for line in lines:
        if 'Short' in line:
            first_data_line = line
        if 'Longer' in line or '…' in line:
            second_data_line = line
    
    assert first_data_line is not None, "First data line not found"
    assert second_data_line is not None, "Second data line not found"
    
    assert len(first_data_line) == len(second_data_line), \
        f"Column widths changed: first line length={len(first_data_line)}, second line length={len(second_data_line)}"
    
    assert "…" in output or "Longer" in output, "Long content should be present (possibly truncated)"
