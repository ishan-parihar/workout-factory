import questionary
from rich.layout import Layout
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn
from rich.text import Text
from rich.live import Live
from rich.console import Console
from rich.align import Align

class InputHandler:
    def __init__(self):
        self.console = Console()

    def clear(self):
        self.console.clear()

    def header(self, text):
        self.console.print(Panel(Align.center(f"[bold magenta]{text}[/]"), expand=True))

    def prompt_int(self, question, min_val, max_val):
        while True:
            try:
                val = int(questionary.text(question).ask())
                if min_val <= val <= max_val:
                    return val
                else:
                    print(f"Please enter a value between {min_val} and {max_val}.")
            except ValueError:
                print("Invalid input. Please enter a number.")

    def prompt_list(self, question, options):
        return questionary.select(
            question,
            choices=options,
            use_arrow_keys=True,
            style=questionary.Style([
                ('qmark', 'fg:#673ab7 bold'),       # token in front of the question
                ('question', 'bold'),               # question text
                ('answer', 'fg:#f44336 bold'),      # submitted answer text
                ('pointer', 'fg:#673ab7 bold'),     # pointer used in select and checkbox prompts
                ('highlighted', 'fg:#673ab7 bold'), # pointed-at choice in select and checkbox prompts
                ('selected', 'fg:#cc5454'),         # style for a selected choice of a checkbox
                ('separator', 'fg:#cc5454'),        # separator in lists
                ('instruction', ''),                # user instructions for select, rawselect, checkbox
                ('text', ''),                       # plain text
                ('disabled', 'fg:#858585 italic')   # disabled choices for select and checkbox prompts
            ])
        ).ask()

    def prompt_checkbox(self, question, options):
        return questionary.checkbox(
            question,
            choices=options,
            style=questionary.Style([
                ('qmark', 'fg:#673ab7 bold'),
                ('question', 'bold'),
                ('answer', 'fg:#f44336 bold'),
                ('pointer', 'fg:#673ab7 bold'),
                ('highlighted', 'fg:#673ab7 bold'),
                ('selected', 'fg:#cc5454'),
                ('separator', 'fg:#cc5454'),
                ('instruction', ''),
                ('text', ''),
                ('disabled', 'fg:#858585 italic')
            ])
        ).ask()

class Dashboard:
    def __init__(self):
        self.console = Console()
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

    def update(self, focus, readiness, current_ex, next_ex, note, guide, time_left, total_time, status):
        # Header
        self.layout["header"].update(
            Panel(
                Align.center(f"[bold magenta]IRON TEMPLE[/] | Focus: [bold cyan]{focus}[/] | Readiness: [bold green]{readiness:.1f}[/] | Status: {status}"),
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
        
        footer_content = Layout()
        footer_content.split_column(
            Layout(self.progress, size=2),
            Layout(Panel(Text(f"Trainer: {self.caption_text}", style="italic grey70"), title="AUDIO FEED", border_style="white", expand=True), size=3)
        )
        self.layout["footer"].update(footer_content)

    def set_caption(self, text):
        self.caption_text = text

    def get_renderable(self):
        return self.layout
