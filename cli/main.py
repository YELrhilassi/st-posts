import os
import sys
import click

# Add the project root to the Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from cli.commands.validate import validate
from cli.commands.generate import generate
from cli.commands.delete import delete
from cli.commands.search import search
from cli.commands.stats import stats
from cli.commands.check import check
from cli.commands.generate_zod import generate_zod


@click.group()
def cli():
    """A CLI tool for managing st-posts content."""
    pass


cli.add_command(validate)
cli.add_command(generate)
cli.add_command(delete)
cli.add_command(search)
cli.add_command(stats)
cli.add_command(check)
cli.add_command(generate_zod)

if __name__ == "__main__":
    cli()