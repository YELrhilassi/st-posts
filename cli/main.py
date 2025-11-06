import click
from cli.commands.generate import generate
from cli.commands.delete import delete
from cli.commands.search import search
from cli.commands.stats import stats
from cli.commands.check import check


@click.group()
def cli():
    """A CLI tool for managing st-posts content."""
    pass


cli.add_command(generate)
cli.add_command(delete)
cli.add_command(search)
cli.add_command(stats)
cli.add_command(check)

if __name__ == "__main__":
    cli()
