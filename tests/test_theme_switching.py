import io
import threading

import pytest

from rich.console import Console
from rich.style import Style
from rich.theme import Theme, ThemeStack, ThemeStackError
from rich import themes


class TestThemeObject:
    """测试主题对象定义颜色角色到颜色值的映射"""

    def test_theme_accepts_styles_mapping(self):
        """主题对象应接受颜色角色到颜色值的映射"""
        custom_styles = {
            "warning": "yellow",
            "error": "bold red",
            "success": "green",
        }
        theme = Theme(custom_styles)

        assert theme.styles["warning"] == Style(color="yellow")
        assert theme.styles["error"] == Style(color="red", bold=True)
        assert theme.styles["success"] == Style(color="green")

    def test_theme_inherits_default_styles(self):
        """主题对象应继承默认样式"""
        theme = Theme({"custom": "blue"})

        assert "custom" in theme.styles
        assert "dim" in theme.styles
        assert "bold" in theme.styles

    def test_theme_without_inheritance(self):
        """主题对象可以选择不继承默认样式"""
        theme = Theme({"custom": "blue"}, inherit=False)

        assert "custom" in theme.styles
        assert "dim" not in theme.styles


class TestConsoleAcceptsTheme:
    """测试 Console 接受主题对象"""

    def test_console_constructor_accepts_theme(self):
        """Console 构造函数应接受主题对象"""
        custom_theme = Theme({"warning": "yellow"})
        console = Console(theme=custom_theme)

        assert console._theme_stack.get("warning") == Style(color="yellow")

    def test_console_uses_default_theme_when_none_provided(self):
        """未提供主题时 Console 应使用默认主题"""
        console = Console()

        default_style = console._theme_stack.get("dim")
        assert default_style is not None


class TestTemporaryThemeSwitching:
    """测试临时主题切换（push_theme/pop_theme/use_theme）"""

    def test_push_theme_adds_to_stack(self):
        """push_theme 应将主题添加到栈顶"""
        console = Console(file=io.StringIO())
        original_warning = console._theme_stack.get("warning")

        new_theme = Theme({"warning": "magenta"})
        console.push_theme(new_theme)

        assert console._theme_stack.get("warning") == Style(color="magenta")

        console.pop_theme()
        assert console._theme_stack.get("warning") == original_warning

    def test_pop_theme_removes_from_stack(self):
        """pop_theme 应从栈顶移除主题"""
        console = Console(file=io.StringIO())

        console.push_theme(Theme({"custom": "red"}))
        assert console._theme_stack.get("custom") == Style(color="red")

        console.pop_theme()
        assert console._theme_stack.get("custom") is None

    def test_pop_base_theme_raises_error(self):
        """弹出基础主题应抛出错误"""
        console = Console(file=io.StringIO())

        with pytest.raises(ThemeStackError):
            console.pop_theme()

    def test_use_theme_context_manager(self):
        """use_theme 应提供上下文管理器进行临时主题切换"""
        console = Console(file=io.StringIO())
        original_warning = console._theme_stack.get("warning")

        with console.use_theme(Theme({"warning": "cyan"})):
            assert console._theme_stack.get("warning") == Style(color="cyan")

        assert console._theme_stack.get("warning") == original_warning

    def test_theme_inheritance_when_pushing(self):
        """推入主题时应支持样式继承"""
        console = Console(file=io.StringIO())

        base_style = console._theme_stack.get("dim")
        assert base_style is not None

        new_theme = Theme({"custom": "blue"})
        console.push_theme(new_theme, inherit=True)

        assert console._theme_stack.get("custom") == Style(color="blue")
        assert console._theme_stack.get("dim") == base_style

        console.pop_theme()

    def test_theme_without_inheritance_when_pushing(self):
        """推入主题时应支持不继承样式"""
        console = Console(file=io.StringIO())

        new_theme = Theme({"custom": "blue"}, inherit=False)
        console.push_theme(new_theme, inherit=False)

        assert console._theme_stack.get("custom") == Style(color="blue")
        assert console._theme_stack.get("dim") is None

        console.pop_theme()


class TestThemeSwitchingAffectsOutput:
    """测试主题切换影响后续输出"""

    def test_print_uses_current_theme_styles(self):
        """print 应使用当前主题的样式"""
        output1 = io.StringIO()
        console1 = Console(
            file=output1, color_system="truecolor", width=80, theme=Theme({"warning": "yellow"})
        )
        console1.print("[warning]Warning message[/]")
        result1 = output1.getvalue()

        output2 = io.StringIO()
        console2 = Console(
            file=output2, color_system="truecolor", width=80, theme=Theme({"warning": "bold magenta"})
        )
        console2.print("[warning]Warning message[/]")
        result2 = output2.getvalue()

        assert result1 != result2

    def test_rendered_content_not_updated(self):
        """已渲染的内容不应被更新（已渲染内容不回刷）"""
        output = io.StringIO()
        console = Console(file=output, color_system="truecolor", width=80)

        console.print("[warning]First message[/]")
        first_output = output.getvalue()

        console.push_theme(Theme({"warning": "bold magenta"}))
        console.print("[warning]Second message[/]")
        full_output = output.getvalue()

        assert first_output in full_output
        assert full_output != first_output
        assert len(full_output) > len(first_output)


class TestBuiltinThemes:
    """测试内置亮色和暗色预设主题"""

    def test_default_theme_available(self):
        """默认主题应可用"""
        assert hasattr(themes, "DEFAULT")
        assert isinstance(themes.DEFAULT, Theme)

    def test_light_theme_available(self):
        """亮色主题应可用"""
        assert hasattr(themes, "LIGHT"), "themes 模块应包含 LIGHT 亮色预设主题"
        assert isinstance(themes.LIGHT, Theme)

    def test_dark_theme_available(self):
        """暗色主题应可用"""
        assert hasattr(themes, "DARK"), "themes 模块应包含 DARK 暗色预设主题"
        assert isinstance(themes.DARK, Theme)

    def test_light_and_dark_themes_have_different_styles(self):
        """亮色和暗色主题应有不同的样式"""
        assert themes.LIGHT.styles != themes.DARK.styles


class TestSetThemeMethod:
    """测试 set_theme 方法（永久主题切换）"""

    def test_set_theme_method_exists(self):
        """Console 应有 set_theme 方法"""
        console = Console()
        assert hasattr(console, "set_theme"), "Console 应包含 set_theme 方法用于永久主题切换"
        assert callable(console.set_theme)

    def test_set_theme_replaces_base_theme(self):
        """set_theme 应替换基础主题"""
        console = Console(file=io.StringIO())

        original_warning = console._theme_stack.get("warning")

        new_theme = Theme({"warning": "yellow bold"})
        console.set_theme(new_theme)

        assert console._theme_stack.get("warning") == Style(color="yellow", bold=True)

        console.push_theme(Theme({"warning": "cyan"}))
        assert console._theme_stack.get("warning") == Style(color="cyan")

        console.pop_theme()
        assert console._theme_stack.get("warning") == Style(color="yellow", bold=True)
        assert console._theme_stack.get("warning") != original_warning

    def test_set_theme_with_inherit(self):
        """set_theme 应支持继承选项"""
        console = Console(file=io.StringIO())

        base_dim = console._theme_stack.get("dim")
        assert base_dim is not None

        new_theme = Theme({"custom": "blue"}, inherit=False)
        console.set_theme(new_theme, inherit=False)

        assert console._theme_stack.get("custom") == Style(color="blue")
        assert console._theme_stack.get("dim") is None

    def test_set_theme_with_inherit_true(self):
        """set_theme 继承时应保留原有样式"""
        console = Console(file=io.StringIO())

        base_dim = console._theme_stack.get("dim")
        assert base_dim is not None

        new_theme = Theme({"custom": "blue"})
        console.set_theme(new_theme, inherit=True)

        assert console._theme_stack.get("custom") == Style(color="blue")
        assert console._theme_stack.get("dim") == base_dim

    def test_set_theme_affects_subsequent_output(self):
        """set_theme 后输出应使用新主题，验证颜色代码确实变化"""
        output = io.StringIO()
        console = Console(file=output, color_system="truecolor", width=80)

        console.set_theme(Theme({"warning": "red"}))
        console.print("[warning]Message[/]")
        output_red = output.getvalue()
        assert "\x1b[31m" in output_red
        assert "\x1b[34m" not in output_red

        output = io.StringIO()
        console.file = output
        console.set_theme(Theme({"warning": "blue"}))
        console.print("[warning]Message[/]")
        output_blue = output.getvalue()
        assert "\x1b[34m" in output_blue
        assert "\x1b[31m" not in output_blue

    def test_set_theme_with_existing_temp_themes(self):
        """存在临时主题栈时调用 set_theme，后续输出应使用新基础主题的样式"""
        output = io.StringIO()
        console = Console(file=output, color_system="truecolor", width=80)

        console.set_theme(Theme({"warning": "red"}))
        console.print("[warning]Before push[/]")
        before_push = output.getvalue()
        assert "\x1b[31m" in before_push

        console.push_theme(Theme({"success": "green"}), inherit=True)
        console.print("[warning]After push[/]")
        after_push = output.getvalue()
        assert "\x1b[31m" in after_push

        console.set_theme(Theme({"warning": "blue"}))
        console.print("[warning]After set_theme[/]")
        after_set_theme = output.getvalue()
        assert "\x1b[34m" in after_set_theme
        assert "After set_theme" in after_set_theme

        console.pop_theme()
        output = io.StringIO()
        console.file = output
        console.print("[warning]After pop[/]")
        after_pop = output.getvalue()
        assert "\x1b[34m" in after_pop


class TestThemeStack:
    """测试 ThemeStack 类"""

    def test_theme_stack_initialization(self):
        """ThemeStack 应使用初始主题初始化"""
        theme = Theme({"warning": "red"})
        stack = ThemeStack(theme)

        assert stack.get("warning") == Style(color="red")

    def test_theme_stack_push_pop(self):
        """ThemeStack 应支持 push 和 pop 操作"""
        theme = Theme({"warning": "red"})
        stack = ThemeStack(theme)

        new_theme = Theme({"warning": "blue", "error": "green"})
        stack.push_theme(new_theme)

        assert stack.get("warning") == Style(color="blue")
        assert stack.get("error") == Style(color="green")

        stack.pop_theme()
        assert stack.get("warning") == Style(color="red")
        assert stack.get("error") is None

    def test_theme_stack_push_with_inheritance(self):
        """ThemeStack push 应支持样式继承"""
        base_theme = Theme({"warning": "red", "dim": Style(dim=True)})
        stack = ThemeStack(base_theme)

        new_theme = Theme({"warning": "blue"})
        stack.push_theme(new_theme, inherit=True)

        assert stack.get("warning") == Style(color="blue")
        assert stack.get("dim") == Style(dim=True)

    def test_theme_stack_push_without_inheritance(self):
        """ThemeStack push 应支持不继承样式"""
        base_theme = Theme({"warning": "red", "dim": Style(dim=True)})
        stack = ThemeStack(base_theme)

        new_theme = Theme({"warning": "blue"}, inherit=False)
        stack.push_theme(new_theme, inherit=False)

        assert stack.get("warning") == Style(color="blue")
        assert stack.get("dim") is None

    def test_theme_stack_set_base_theme(self):
        """ThemeStack 应支持设置基础主题"""
        base_theme = Theme({"warning": "red"})
        stack = ThemeStack(base_theme)

        new_base = Theme({"warning": "blue", "error": "green"})
        stack.set_base_theme(new_base)
        assert stack.get("warning") == Style(color="blue")
        assert stack.get("error") == Style(color="green")

    def test_theme_stack_set_base_theme_updates_inherited_stacks(self):
        """set_base_theme 应更新继承的栈条目"""
        base_theme = Theme({"warning": "red"})
        stack = ThemeStack(base_theme)

        temp_theme = Theme({"success": "green"})
        stack.push_theme(temp_theme, inherit=True)

        assert stack.get("warning") == Style(color="red")
        assert stack.get("success") == Style(color="green")

        new_base = Theme({"warning": "blue"})
        stack.set_base_theme(new_base)

        assert stack.get("warning") == Style(color="blue")
        assert stack.get("success") == Style(color="green")

        stack.pop_theme()
        assert stack.get("warning") == Style(color="blue")


class TestThreadSafety:
    """测试多线程环境下的主题安全性"""

    def test_theme_stack_is_thread_local(self):
        """主题栈应是线程本地的"""
        console = Console(file=io.StringIO())

        results = []

        def thread_func(theme_color, result_index):
            console.push_theme(Theme({"custom": theme_color}))
            results.append((result_index, console._theme_stack.get("custom")))
            console.pop_theme()

        t1 = threading.Thread(target=thread_func, args=("red", 1))
        t2 = threading.Thread(target=thread_func, args=("blue", 2))

        t1.start()
        t2.start()
        t1.join()
        t2.join()

        assert len(results) == 2
        colors = [r[1] for r in results]
        assert Style(color="red") in colors
        assert Style(color="blue") in colors
