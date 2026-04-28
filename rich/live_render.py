from typing import Literal, Optional, Tuple

from ._loop import loop_last
from .console import Console, ConsoleOptions, RenderableType, RenderResult
from .control import Control
from .segment import ControlType, Segment
from .style import StyleType
from .text import Text

VerticalOverflowMethod = Literal["crop", "ellipsis", "visible"]


class LiveRender:
    """Creates a renderable that may be updated.

    Args:
        renderable (RenderableType): Any renderable object.
        style (StyleType, optional): An optional style to apply to the renderable. Defaults to "".
    """

    def __init__(
        self,
        renderable: RenderableType,
        style: StyleType = "",
        vertical_overflow: VerticalOverflowMethod = "ellipsis",
    ) -> None:
        self.renderable = renderable
        self.style = style
        self.vertical_overflow = vertical_overflow
        self._shape: Optional[Tuple[int, int]] = None
        self._last_line_count: int = 0
        self._incremental_mode: bool = False
        self._last_table_row_count: int = 0

    @property
    def last_render_height(self) -> int:
        """The number of lines in the last render (may be 0 if nothing was rendered).

        Returns:
            Height in lines
        """
        if self._shape is None:
            return 0
        return self._shape[1]

    def set_renderable(self, renderable: RenderableType) -> None:
        """Set a new renderable.

        Args:
            renderable (RenderableType): Any renderable object, including str.
        """
        self.renderable = renderable

    def set_incremental_mode(self, incremental: bool) -> None:
        """Set incremental mode.
        
        Args:
            incremental: True for incremental mode, False for full mode.
        """
        self._incremental_mode = incremental
        if not incremental:
            self._last_line_count = 0

    def position_cursor(self) -> Control:
        """Get control codes to move cursor to beginning of live render.

        Returns:
            Control: A control instance that may be printed.
        """
        if self._shape is not None:
            _, height = self._shape
            return Control(
                ControlType.CARRIAGE_RETURN,
                (ControlType.ERASE_IN_LINE, 2),
                *(
                    (
                        (ControlType.CURSOR_UP, 1),
                        (ControlType.ERASE_IN_LINE, 2),
                    )
                    * (height - 1)
                )
            )
        return Control()

    def restore_cursor(self) -> Control:
        """Get control codes to clear the render and restore the cursor to its previous position.

        Returns:
            Control: A Control instance that may be printed.
        """
        if self._shape is not None:
            _, height = self._shape
            return Control(
                ControlType.CARRIAGE_RETURN,
                *((ControlType.CURSOR_UP, 1), (ControlType.ERASE_IN_LINE, 2)) * height
            )
        return Control()

    def __rich_console__(
        self, console: Console, options: ConsoleOptions, update_line_count: bool = True
    ) -> RenderResult:
        from .table import Table
        
        renderable = self.renderable
        
        if isinstance(renderable, Table):
            if not getattr(renderable, '_frozen_columns', False):
                renderable.freeze_columns(console, options)
            if self._incremental_mode:
                renderable._incremental_live_mode = True
        
        style = console.get_style(self.style)
        lines = console.render_lines(renderable, options, style=style, pad=False)
        
        if isinstance(renderable, Table) and hasattr(renderable, '_incremental_live_mode'):
            delattr(renderable, '_incremental_live_mode')
        
        shape = Segment.get_shape(lines)

        _, height = shape
        if height > options.size.height:
            if self.vertical_overflow == "crop":
                lines = lines[: options.size.height]
                shape = Segment.get_shape(lines)
            elif self.vertical_overflow == "ellipsis":
                lines = lines[: (options.size.height - 1)]
                overflow_text = Text(
                    "...",
                    overflow="crop",
                    justify="center",
                    end="",
                    style="live.ellipsis",
                )
                lines.append(list(console.render(overflow_text)))
                shape = Segment.get_shape(lines)
        self._shape = shape
        if update_line_count:
            if len(lines) > 1 and not lines[-1]:
                self._last_line_count = shape[1] - 1
            else:
                self._last_line_count = shape[1]
            
            if isinstance(renderable, Table):
                self._last_table_row_count = len(renderable.rows)

        new_line = Segment.line()
        for last, line in loop_last(lines):
            yield from line
            if not last:
                yield new_line

    def render_additional_lines(
        self, console: Console, options: ConsoleOptions
    ) -> RenderResult:
        """Render only the lines that have been added since the last render.
        
        This enables smooth incremental updates like `tail -f`.
        
        Args:
            console: Console instance.
            options: Console options.
            
        Returns:
            Render result containing only the new lines.
        """
        from .table import Table
        
        renderable = self.renderable
        style = console.get_style(self.style)
        
        if isinstance(renderable, Table) and hasattr(renderable, '_cached_widths') and renderable._cached_widths:
            start_row = self._last_table_row_count
            if start_row < len(renderable.rows):
                yield from renderable._render_added_rows(console, options, start_row, renderable._cached_widths)
                self._last_table_row_count = len(renderable.rows)
            return
        
        lines = console.render_lines(renderable, options, style=style, pad=False)
        shape = Segment.get_shape(lines)
        _, height = shape
        
        if self._last_line_count < len(lines):
            if len(lines) > 1 and not lines[-1]:
                new_lines = lines[self._last_line_count : -1]
                self._last_line_count = height - 1
            else:
                new_lines = lines[self._last_line_count :]
                self._last_line_count = height
            
            new_line = Segment.line()
            for last, line in loop_last(new_lines):
                yield from line
                if not last:
                    yield new_line

    def reset_line_count(self) -> None:
        """Reset the line count for incremental rendering."""
        self._last_line_count = 0
