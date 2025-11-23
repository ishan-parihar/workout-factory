import sys
from rich.layout import Layout
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn
from rich.text import Text
from rich.console import Console
from rich.align import Align
import questionary

class InputHandler:
    def __init__(self):
        self.console = Console()

    def _safe_input(self, prompt: str) -> str:
        """
        Wrapper around console.input that handles Ctrl+C / EOF gracefully.
        """
        try:
            return self.console.input(prompt)
        except (KeyboardInterrupt, EOFError):
            self._handle_cancel()

    def _handle_cancel(self):
        self.console.print("\n\nInput cancelled. Exiting...")
        sys.exit(0)

    def clear(self):
        self.console.clear()

    def header(self, text):
        self.console.print(Panel(Align.center(f"[bold magenta]{text}[/]"), expand=True))

    def prompt_int(self, question, min_val, max_val):
        while True:
            try:
                answer = self._safe_input(f"{question} ").strip()
                val = int(answer)
                if min_val <= val <= max_val:
                    return val
                else:
                    print(f"Please enter a value between {min_val} and {max_val}.")
            except ValueError:
                print("Invalid input. Please enter a number.")

    def prompt_list(self, question, options):
        try:
            selection = questionary.select(
                message=question,
                choices=list(options),
                qmark="⚙",
                pointer="➤",
                instruction="Use ↑/↓ to navigate, Enter to confirm"
            ).unsafe_ask()
        except (KeyboardInterrupt, EOFError):
            self._handle_cancel()

        if selection is None:
            self._handle_cancel()

        return selection

    def prompt_checkbox(self, question, options):
        try:
            selections = questionary.checkbox(
                message=question,
                choices=list(options),
                qmark="⚙",
                pointer="➤",
                instruction="Use ↑/↓ to navigate, Space to toggle, Enter to finish"
            ).unsafe_ask()
        except (KeyboardInterrupt, EOFError):
            self._handle_cancel()

        if selections is None:
            return []

        return selections

class Dashboard:
    def __init__(self):
        # Configure console to avoid CPR warnings
        self.console = Console(legacy_windows=False)
        self.layout = Layout()
        self.setup_layout()
        
        # State
        self.caption_text = "System Initialized."
        self.progress = Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeRemainingColumn(),
            expand=True
        )
        self.task_id = self.progress.add_task("Workout", total=100)
        
        # Cache footer caption panel to avoid recreating it every update
        self.footer_caption_panel = Panel(Text("Trainer: System Initialized.", style="italic grey70"), title="AUDIO FEED", border_style="white", expand=True)

    def setup_layout(self):
        self.layout.split(
            Layout(name="header", size=3),
            Layout(name="main", ratio=1),
            Layout(name="footer", size=7)
        )
        self.layout["main"].split_row(
            Layout(name="current_ex", ratio=2),
            Layout(name="sidebar", ratio=1)
        )

    def update(self, focus, readiness, current_ex, next_ex, note, guide, time_left, total_time, status, is_paused=False):
        # Header
        pause_indicator = " | [bold yellow on red] ⏸ PAUSED [/]" if is_paused else ""
        self.layout["header"].update(
            Panel(
                Align.center(f"[bold magenta]IRON TEMPLE[/] | Focus: [bold cyan]{focus}[/] | Readiness: [bold green]{readiness:.1f}[/] | Status: {status}{pause_indicator}"),
                style="white on black",
                expand=True
            )
        )

        # Current Exercise
        main_content = f"\n[bold yellow underline]CURRENT EXERCISE[/]\n\n[bold white scale=2]{current_ex}[/]\n\n[italic cyan]{note}[/]\n\n[dim white]{guide}[/]"
        self.layout["current_ex"].update(
            Panel(
                Align.center(main_content, vertical="middle"),
                title="ACTUATOR",
                border_style="green",
                expand=True
            )
        )

        # Sidebar (Next Up)
        sidebar_content = f"\n[bold underline]NEXT UP[/]\n\n[white]{next_ex}[/]"
        self.layout["sidebar"].update(
            Panel(
                Align.center(sidebar_content),
                title="QUEUE",
                border_style="blue",
                expand=True
            )
        )

        # Footer (Progress + Caption)
        # Update Progress Bar
        self.progress.update(self.task_id, completed=(total_time - time_left), total=total_time, description=status)
        
        # Recreate footer caption panel with updated text (simpler than trying to mutate)
        footer_caption_panel = Panel(Text(f"Trainer: {self.caption_text}", style="italic grey70"), title="AUDIO FEED", border_style="white", expand=True)
        
        footer_content = Layout()
        footer_content.split_column(
            Layout(self.progress, size=2),
            Layout(footer_caption_panel, size=3)
        )
        self.layout["footer"].update(footer_content)

    def set_caption(self, text):
        self.caption_text = text

    def get_renderable(self):
        return self.layout
