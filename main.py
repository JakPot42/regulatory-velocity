"""Regulatory Velocity Tracker CLI."""
from __future__ import annotations

import os
import sys

import click

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import DEMO_MODE, DOMAINS
from federal_register_client import fetch_all_domains, fetch_domain_counts
from velocity_engine import all_velocities, compute_velocity
from brief import generate_brief
from dashboard import (
    console,
    print_banner,
    print_compare,
    print_alerts,
    print_velocity,
    print_brief,
    print_json_export,
)

_DOMAIN_CHOICES = sorted(DOMAINS.keys())


@click.group()
def cli() -> None:
    """
    Regulatory Velocity Tracker: measures how fast defense regulations are changing.

    \b
    Tracks publication rate vs. historical baseline for:
      DFARS  Defense Federal Acquisition Regulation Supplement
      CMMC   Cybersecurity Maturity Model Certification
      ITAR   International Traffic in Arms Regulations
      BIS    Bureau of Industry and Security Export Controls
      SEAD   Security / Personnel Security Directives

    \b
    Data source: Federal Register API (free, public, no auth required)
    Algorithm  : z-score deviation from rolling baseline (same as P16 BioMon)

    Set DEMO_MODE=False and provide ANTHROPIC_API_KEY for live mode.
    """


@cli.command()
@click.argument("domain", type=click.Choice(_DOMAIN_CHOICES, case_sensitive=False))
@click.option(
    "--months", "-m",
    default=24,
    show_default=True,
    help="Number of months of history to display.",
)
def velocity(domain: str, months: int) -> None:
    """Show monthly publication velocity time series for DOMAIN."""
    print_banner()
    labels, counts = fetch_domain_counts(domain.upper(), months_back=months)
    vel = compute_velocity(domain.upper(), labels, counts)
    print_velocity(vel)
    if DEMO_MODE:
        console.print("[dim]DEMO_MODE=True -- set DEMO_MODE=False for live Federal Register data.[/dim]")


@cli.command()
def compare() -> None:
    """Compare velocity across all domains side by side."""
    print_banner()
    domain_counts = fetch_all_domains()
    velocities = all_velocities(domain_counts)
    print_compare(velocities)
    if DEMO_MODE:
        console.print("[dim]DEMO_MODE=True -- set DEMO_MODE=False for live Federal Register data.[/dim]")


@cli.command()
def alerts() -> None:
    """Show only domains at SURGE or ELEVATED velocity level."""
    print_banner()
    domain_counts = fetch_all_domains()
    velocities = all_velocities(domain_counts)
    print_alerts(velocities)
    if DEMO_MODE:
        console.print("[dim]DEMO_MODE=True -- set DEMO_MODE=False for live Federal Register data.[/dim]")


@cli.command()
@click.argument(
    "domain",
    type=click.Choice(_DOMAIN_CHOICES + ["ALL"], case_sensitive=False),
    default="ALL",
    required=False,
)
def brief(domain: str) -> None:
    """
    Generate a Claude regulatory climate brief.

    \b
    Examples:
      brief         -- system-wide brief across all domains
      brief BIS     -- BIS-specific brief
      brief CMMC    -- CMMC-specific brief
    """
    print_banner()
    domain_counts = fetch_all_domains()
    velocities = all_velocities(domain_counts)
    target = None if domain.upper() == "ALL" else domain.upper()

    if target:
        console.print(
            f"[dim]Generating brief for {target} "
            f"(level={velocities[target].alert_level}, "
            f"z={velocities[target].z_score:+.2f})...[/dim]"
        )
    else:
        console.print("[dim]Generating system-wide regulatory climate brief...[/dim]")

    text = generate_brief(velocities, target)
    print_brief(target, text)


@cli.command()
def export() -> None:
    """Export all domain velocity data as JSON."""
    domain_counts = fetch_all_domains()
    velocities = all_velocities(domain_counts)
    print_json_export(velocities)


@cli.command()
def demo() -> None:
    """
    Run all Regulatory Velocity Tracker demos against seeded data.
    No API keys required.
    """
    print_banner()
    domain_counts = fetch_all_domains(demo_mode=True)
    velocities = all_velocities(domain_counts)

    console.rule("[bold]Demo 1: All-Domain Velocity Comparison[/bold]")
    print_compare(velocities)

    console.rule("[bold]Demo 2: BIS Export Controls -- Monthly Time Series (SURGE)[/bold]")
    print_velocity(velocities["BIS"])

    console.rule("[bold]Demo 3: CMMC -- Monthly Time Series (SURGE)[/bold]")
    print_velocity(velocities["CMMC"])

    console.rule("[bold]Demo 4: DFARS -- Monthly Time Series (ELEVATED)[/bold]")
    print_velocity(velocities["DFARS"])

    console.rule("[bold]Demo 5: SEAD -- Monthly Time Series (QUIET)[/bold]")
    print_velocity(velocities["SEAD"])

    console.rule("[bold]Demo 6: Active Alerts[/bold]")
    print_alerts(velocities)

    console.rule("[bold]Demo 7: BIS Domain Brief[/bold]")
    bis_brief = generate_brief(velocities, "BIS", demo_mode=True)
    print_brief("BIS", bis_brief)

    console.rule("[bold]Demo 8: System-Wide Regulatory Climate Brief[/bold]")
    system_brief = generate_brief(velocities, None, demo_mode=True)
    print_brief(None, system_brief)

    console.print(
        "[dim]All demo output uses seeded data. Set DEMO_MODE=False for live Federal Register data.[/dim]"
    )


if __name__ == "__main__":
    cli()
