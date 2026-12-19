"""Hermes plugin entry point."""

def register(ctx):
    from .provider import JustBashProvider
    ctx.register_terminal_environment_provider(JustBashProvider())
