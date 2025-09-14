"""AI OS Agent CLI - Natural language to OS actions."""

import os
import sys
import json
import logging
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
import typer
from rich import print
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax
import yaml

from .planner.planner import create_planner
from .exec.executor import execute_plan
from .exec.guards import SafetyGuards
from .state import store
from .exec import files

# Load environment variables
load_dotenv()

# Initialize Typer app
app = typer.Typer(
    name="agent",
    help="AI OS Agent - Transform natural language commands into safe OS actions",
    add_completion=False
)

# Initialize console for rich output
console = Console()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def check_apply_permission() -> bool:
    """Check if agent has permission to apply actions."""
    return os.getenv("ALLOW_AGENT") == "1"


def load_config() -> dict:
    """Load configuration from settings.yaml."""
    try:
        config_path = Path(__file__).parent.parent / "config" / "settings.yaml"
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except Exception as e:
        logger.warning(f"Failed to load config: {e}")
        return {
            "planner": {"model": "gpt-4-mini", "temperature": 0.2},
            "executor": {"step_delay_ms": 250}
        }


@app.command()
def plan(
    command: str = typer.Argument(..., help="Natural language command to plan"),
    json_output: bool = typer.Option(False, "--json", help="Output plan as JSON"),
    model: Optional[str] = typer.Option(None, "--model", help="Override default model")
):
    """Generate an action plan from a natural language command."""
    try:
        # Load config
        config = load_config()
        planner_config = config.get("planner", {})
        
        # Override model if specified
        if model:
            planner_config["model"] = model
        
        # Create planner
        planner = create_planner(planner_config)
        
        # Generate plan
        console.print(f"🤔 Planning: [bold cyan]{command}[/bold cyan]")
        success, plan, error = planner.make_plan(command)
        
        if not success or not plan:
            console.print(f"[red]❌ Failed to generate plan: {error}[/red]")
            raise typer.Exit(1)
        
        # Validate plan
        guards = SafetyGuards()
        validation = guards.validate_plan(plan)
        
        if json_output:
            # Output as JSON
            output = {
                "command": command,
                "plan": plan.model_dump(),
                "validation": {
                    "valid": validation.valid,
                    "errors": validation.errors,
                    "warnings": validation.warnings
                }
            }
            console.print_json(data=output)
        else:
            # Pretty print the plan
            console.print(f"\n✨ Generated Plan: [bold green]{plan.get_summary()}[/bold green]")
            
            # Show steps
            console.print("\n📋 Steps:")
            for i, desc in enumerate(plan.get_step_descriptions(), 1):
                console.print(f"   {desc}")
            
            # Show validation results
            if validation.warnings:
                console.print("\n⚠️  Warnings:")
                for warning in validation.warnings:
                    console.print(f"   [yellow]{warning}[/yellow]")
            
            if not validation.valid:
                console.print("\n❌ Validation Errors:")
                for error in validation.errors:
                    console.print(f"   [red]{error}[/red]")
                raise typer.Exit(1)
            
            # Show the raw plan JSON
            console.print("\n📄 Plan JSON:")
            plan_json = json.dumps(plan.model_dump(), indent=2)
            syntax = Syntax(plan_json, "json", theme="monokai", line_numbers=False)
            console.print(syntax)
            
            console.print(f"\n[dim]To execute: [bold]agent run \"{command}\" --apply[/bold][/dim]")
            
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        raise typer.Exit(1)


@app.command()
def run(
    command: str = typer.Argument(..., help="Natural language command to execute"),
    apply: bool = typer.Option(False, "--apply", help="Actually execute the actions (requires ALLOW_AGENT=1)"),
    model: Optional[str] = typer.Option(None, "--model", help="Override default model"),
    no_validate: bool = typer.Option(False, "--no-validate", help="Skip validation (dangerous!)"),
):
    """Plan and execute a natural language command."""
    try:
        # Check permissions for apply mode
        if apply and not check_apply_permission():
            console.print("[red]❌ Permission denied: Set ALLOW_AGENT=1 to execute actions[/red]")
            console.print("[dim]Example: ALLOW_AGENT=1 agent run \"...\" --apply[/dim]")
            raise typer.Exit(1)
        
        # Load config
        config = load_config()
        planner_config = config.get("planner", {})
        executor_config = config.get("executor", {})
        
        # Override model if specified
        if model:
            planner_config["model"] = model
        
        # Create planner
        planner = create_planner(planner_config)
        
        # Generate plan
        console.print(f"🤔 Planning: [bold cyan]{command}[/bold cyan]")
        success, plan, error = planner.make_plan(command)
        
        if not success or not plan:
            console.print(f"[red]❌ Failed to generate plan: {error}[/red]")
            raise typer.Exit(1)
        
        console.print(f"✨ Generated Plan: [bold green]{plan.get_summary()}[/bold green]\n")
        
        # Execute plan
        mode = "apply" if apply else "dry"
        result = execute_plan(plan, mode=mode, config=executor_config)
        
        # Display results
        if result.warnings:
            for warning in result.warnings:
                console.print(f"[yellow]{warning}[/yellow]")
            console.print()
        
        # Show step results
        for step_result in result.step_results:
            step_num = step_result["step"]
            action = step_result["action"]
            success = step_result["success"]
            message = step_result["message"]
            
            if success:
                console.print(f"[green]✓[/green] Step {step_num} ({action}): {message}")
            else:
                console.print(f"[red]✗[/red] Step {step_num} ({action}): {message}")
        
        # Summary
        console.print(f"\n{result.get_summary()}")
        
        if result.errors:
            console.print("\n[red]Errors:[/red]")
            for error in result.errors:
                console.print(f"  [red]{error}[/red]")
        
        if not apply:
            console.print(f"\n[dim]This was a dry run. To execute: [bold]ALLOW_AGENT=1 agent run \"{command}\" --apply[/bold][/dim]")
        
        # Exit with error if execution failed
        if not result.success:
            raise typer.Exit(1)
            
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        raise typer.Exit(1)


@app.command()
def undo(
    all: bool = typer.Option(False, "--all", help="Show all undo operations"),
    apply: bool = typer.Option(False, "--apply", help="Actually perform the undo")
):
    """Undo the last file operation."""
    try:
        state_store = store.get_state_store()
        
        if all:
            # Show all undo operations
            operations = state_store.get_undo_operations(limit=20)
            
            if not operations:
                console.print("[yellow]No undo operations found[/yellow]")
                return
            
            table = Table(title="Undo History")
            table.add_column("Time", style="cyan")
            table.add_column("Operation", style="magenta")
            table.add_column("Details", style="green")
            
            for op in operations:
                timestamp = op.get("timestamp", "Unknown")
                operation = op.get("operation", "Unknown")
                
                if operation == "rename":
                    details = f"{op.get('target', '?')} → {op.get('source', '?')}"
                elif operation == "move":
                    details = f"{op.get('source', '?')} → {op.get('target', '?')}"
                else:
                    details = str(op)
                
                table.add_row(timestamp, operation, details)
            
            console.print(table)
            
        else:
            # Get last undo operation
            undo_op = state_store.pop_last_undo() if apply else state_store.get_undo_operations(limit=1)[0] if state_store.get_undo_operations(limit=1) else None
            
            if not undo_op:
                console.print("[yellow]No operations to undo[/yellow]")
                return
            
            operation = undo_op.get("operation", "Unknown")
            
            if apply:
                # Actually perform the undo
                if not check_apply_permission():
                    console.print("[red]❌ Permission denied: Set ALLOW_AGENT=1 to perform undo[/red]")
                    raise typer.Exit(1)
                
                success, message = files.undo_file_operation(undo_op)
                
                if success:
                    console.print(f"[green]✅ {message}[/green]")
                else:
                    console.print(f"[red]❌ {message}[/red]")
                    # Put the operation back since it failed
                    state_store.append_undo(undo_op)
                    raise typer.Exit(1)
            else:
                # Show what would be undone
                if operation == "rename":
                    console.print(f"Would undo rename: {undo_op.get('source', '?')} → {undo_op.get('target', '?')}")
                elif operation == "move":
                    console.print(f"Would undo move: {undo_op.get('source', '?')} → {undo_op.get('target', '?')}")
                else:
                    console.print(f"Would undo {operation}: {undo_op}")
                
                console.print(f"\n[dim]To perform undo: [bold]ALLOW_AGENT=1 agent undo --apply[/bold][/dim]")
                
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        raise typer.Exit(1)


@app.command()
def sandbox(
    json_output: bool = typer.Option(False, "--json", help="Output as JSON")
):
    """Show current sandbox configuration and restrictions."""
    try:
        guards = SafetyGuards()
        sandbox_info = guards.get_sandbox_info()
        
        if json_output:
            console.print_json(data=sandbox_info)
        else:
            # Pretty print sandbox info
            panel = Panel.fit(
                "[bold cyan]AI OS Agent Sandbox Configuration[/bold cyan]\n\n"
                "This agent operates within strict safety boundaries to protect your system.",
                border_style="cyan"
            )
            console.print(panel)
            
            # Allowed apps
            console.print("\n🚀 [bold]Allowed Applications:[/bold]")
            for app in sorted(sandbox_info["allowed_apps"]):
                console.print(f"   ✓ {app}")
            
            # Allowed paths
            console.print("\n📁 [bold]Allowed Paths:[/bold]")
            for path in sandbox_info["allowed_paths"]:
                expanded = os.path.expanduser(path)
                console.print(f"   ✓ {path} → {expanded}")
            
            # Denied paths
            console.print("\n🚫 [bold]Forbidden Paths:[/bold]")
            for path in sandbox_info["denied_paths"]:
                console.print(f"   ✗ {path}")
            
            # Denied keys
            console.print("\n⌨️  [bold]Forbidden Key Combinations:[/bold]")
            for key in sorted(sandbox_info["denied_keys"]):
                console.print(f"   ✗ {key}")
            
            # Limits
            console.print(f"\n📊 [bold]Limits:[/bold]")
            console.print(f"   • Max steps per plan: {sandbox_info['max_steps']}")
            
            console.print("\n[dim]These restrictions help ensure safe operation.[/dim]")
            
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        raise typer.Exit(1)


@app.command()
def state(
    clear: bool = typer.Option(False, "--clear", help="Clear the state")
):
    """Show or clear the agent's state."""
    try:
        state_store = store.get_state_store()
        
        if clear:
            if not check_apply_permission():
                console.print("[red]❌ Permission denied: Set ALLOW_AGENT=1 to clear state[/red]")
                raise typer.Exit(1)
            
            state_store.clear_state()
            console.print("[green]✅ State cleared[/green]")
        else:
            # Show current state
            state_summary = state_store.get_state_summary()
            
            table = Table(title="Agent State")
            table.add_column("Key", style="cyan")
            table.add_column("Value", style="green")
            
            for key, value in state_summary.items():
                if value is not None:
                    table.add_row(key.replace("_", " ").title(), str(value))
            
            console.print(table)
            
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        raise typer.Exit(1)


@app.command()
def feedback(
    command: str = typer.Argument(..., help="Complex task to execute with visual feedback"),
    apply: bool = typer.Option(False, "--apply", help="Actually execute the actions (requires ALLOW_AGENT=1)"),
    model: Optional[str] = typer.Option(None, "--model", help="Override default model"),
    max_iterations: int = typer.Option(20, "--max-iterations", help="Maximum feedback iterations"),
):
    """Execute a complex task using visual feedback loop."""
    try:
        # Check permissions for apply mode
        if apply and not check_apply_permission():
            console.print("[red]❌ Permission denied: Set ALLOW_AGENT=1 to execute actions[/red]")
            console.print("[dim]Example: ALLOW_AGENT=1 agent feedback \"...\" --apply[/dim]")
            raise typer.Exit(1)
        
        # Load config
        config = load_config()
        planner_config = config.get("planner", {})
        
        # Override model if specified
        if model:
            planner_config["model"] = model
        
        # Create planner and get client
        planner = create_planner(planner_config)
        anthropic_client = getattr(planner, 'anthropic_client', None)
        
        # Import and use feedback loop
        from .exec.feedback_loop import VisualFeedbackAgent
        
        console.print(f"🔄 Starting feedback task: [bold cyan]{command}[/bold cyan]")
        console.print(f"[dim]Max iterations: {max_iterations}[/dim]")
        
        if not apply:
            console.print("[yellow]⚠️  Dry run mode: Add --apply to actually execute actions[/yellow]")
            return
        
        # Create feedback agent
        agent = VisualFeedbackAgent(anthropic_client=anthropic_client)
        agent.max_iterations = max_iterations
        
        # Execute with feedback
        success = agent.execute_task_with_feedback(command)
        
        if success:
            console.print("[green]✅ Task completed successfully![/green]")
            console.print(f"[dim]Completed in {agent.current_iteration} iterations[/dim]")
        else:
            console.print("[red]❌ Task failed or timed out[/red]")
            console.print(f"[dim]Stopped after {agent.current_iteration} iterations[/dim]")
            raise typer.Exit(1)
    
    except Exception as e:
        console.print(f"[red]❌ Error: {str(e)}[/red]")
        raise typer.Exit(1)


@app.command()
def version():
    """Show version information."""
    from . import __version__
    console.print(f"AI OS Agent v{__version__}")
    console.print("Built for HackMIT 2025 🚀")


if __name__ == "__main__":
    app()
