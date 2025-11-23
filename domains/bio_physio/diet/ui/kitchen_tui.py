from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich.progress import Progress, BarColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich import print as rprint
import time

class KitchenTUI:
    def __init__(self):
        self.console = Console()

    def render_hud(self, context: str, targets: dict, consumed: dict, inventory_summary: list, advice: str):
        self.console.clear()
        
        # Main Layout
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3)
        )
        layout["body"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="center", ratio=2),
            Layout(name="right", ratio=1)
        )

        # Header
        layout["header"].update(Panel("[bold green]Nutri-Flow[/bold green] [italic]Bio-Adaptive Kitchen[/italic]", style="green"))

        # Left: Inventory Highlights
        inv_table = Table(show_header=False, box=None, padding=(0, 1))
        inv_table.add_column("Item", style="cyan")
        inv_table.add_column("Qty", style="yellow")
        
        if not inventory_summary:
            inv_table.add_row("[dim]Empty Fridge[/dim]", "")
        else:
            for item in inventory_summary[:5]: # Top 5
                inv_table.add_row(item["name"], str(item["quantity"]))
        
        layout["left"].update(Panel(inv_table, title="🧊 The Fridge", border_style="cyan"))

        # Center: Targets
        target_table = Table(show_header=False, box=None, padding=(0, 1), expand=True)
        target_table.add_column("Metric", style="white")
        target_table.add_column("Progress", ratio=3)
        target_table.add_column("Value", justify="right")

        metrics = [("calories", "blue"), ("protein", "green"), ("carbs", "yellow"), ("fats", "magenta")]
        
        for m, color in metrics:
            t = targets.get(m, 1)
            c = consumed.get(m, 0)
            pct = min(100, (c / t) * 100)
            
            # Custom Bar
            bar_len = 20
            filled = int((pct / 100) * bar_len)
            bar = f"[{color}]{'█' * filled}[/][dim]{'░' * (bar_len - filled)}[/]"
            
            target_table.add_row(m.capitalize(), bar, f"{c}/{t}")

        layout["center"].update(Panel(target_table, title="🎯 Bio-Targets", border_style="green"))

        # Right: Context
        ctx_text = f"\n[bold]{context}[/bold]\n\n[italic]{advice}[/italic]"
        layout["right"].update(Panel(ctx_text, title="🧠 Context", border_style="magenta"))

        # Footer
        layout["footer"].update(Panel("[dim]Press Arrow Keys to Navigate Menu[/dim]", style="dim"))

        self.console.print(layout)

    def display_meal_plan(self, plan: dict):
        table = Table(title="Suggested Menu")
        table.add_column("Meal", style="cyan")
        table.add_column("Dish", style="green")
        table.add_column("Type", style="yellow")
        table.add_column("Calories", style="magenta")
        table.add_column("Match %", style="blue")
        table.add_column("Source", style="dim")

        for meal, details in plan["meals"].items():
            table.add_row(
                meal,
                details["dish"],
                details["type"],
                str(details["calories"]),
                f"{details['match_percent']}%",
                details["source"]
            )
        self.console.print(table)

    def start_cooking_mode(self, recipe: dict):
        self.console.clear()
        self.console.print(Panel(f"[bold green]Cooking Mode: {recipe['name']}[/bold green]", border_style="green"))
        
        # Ingredients Check
        self.console.print("[bold]Ingredients:[/bold]")
        for ing in recipe["ingredients"]:
            qty = ing.get("g") or ing.get("ml") or ing.get("count")
            unit = "g" if "g" in ing else "ml" if "ml" in ing else "x"
            self.console.print(f"- {ing['item']}: {qty}{unit}")
        
        if not Confirm.ask("\nReady to start cooking?"):
            return

        # Steps
        steps = recipe["instructions"]
        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        ) as progress:
            task = progress.add_task(f"[cyan]Cooking {recipe['name']}...", total=len(steps))
            
            for i, step in enumerate(steps, 1):
                self.console.print(f"\n[bold yellow]Step {i}:[/bold yellow] {step}")
                Prompt.ask("Press Enter when done...")
                progress.advance(task)
                
        self.console.print(f"\n[bold green]Bon Appétit! {recipe['name']} is ready![/bold green]")
        time.sleep(2)
