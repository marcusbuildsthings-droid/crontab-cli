#!/usr/bin/env python3
"""Crontab manager CLI - list, add, remove, enable/disable cron jobs."""

import click
import subprocess
import sys
import json
import re
from typing import List, Dict, Optional, Tuple

@click.group()
@click.version_option()
def cli():
    """Crontab manager - manage cron jobs from the command line."""
    pass

def get_crontab() -> List[str]:
    """Get current crontab as list of lines."""
    try:
        result = subprocess.run(
            ['crontab', '-l'],
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode == 0:
            return result.stdout.splitlines()
        elif 'no crontab' in result.stderr.lower():
            return []
        else:
            raise click.ClickException(f"Failed to read crontab: {result.stderr}")
    except FileNotFoundError:
        raise click.ClickException("crontab command not found")

def set_crontab(lines: List[str]) -> None:
    """Set crontab from list of lines."""
    content = '\n'.join(lines) + '\n'
    try:
        result = subprocess.run(
            ['crontab', '-'],
            input=content,
            text=True,
            capture_output=True,
            check=False
        )
        if result.returncode != 0:
            raise click.ClickException(f"Failed to write crontab: {result.stderr}")
    except FileNotFoundError:
        raise click.ClickException("crontab command not found")

def parse_cron_line(line: str) -> Optional[Dict]:
    """Parse a cron line into components."""
    line = line.strip()
    if not line or line.startswith('#'):
        return None
    
    # Handle disabled (commented) lines
    disabled = False
    if line.startswith('#'):
        disabled = True
        line = line[1:].strip()
    
    # Match cron pattern: minute hour day month weekday command
    parts = line.split(None, 5)
    if len(parts) < 6:
        return None
    
    minute, hour, day, month, weekday = parts[:5]
    command = parts[5]
    
    # Basic validation
    if not all(p.replace('*', '').replace(',', '').replace('-', '').replace('/', '').replace('0', '').replace('1', '').replace('2', '').replace('3', '').replace('4', '').replace('5', '').replace('6', '').replace('7', '').replace('8', '').replace('9', '') == '' for p in [minute, hour, day, month, weekday]):
        # Contains invalid characters for time fields
        return None
    
    return {
        'schedule': f"{minute} {hour} {day} {month} {weekday}",
        'minute': minute,
        'hour': hour,
        'day': day,
        'month': month,
        'weekday': weekday,
        'command': command,
        'disabled': disabled
    }

@cli.command()
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
@click.option('--all', 'show_all', is_flag=True, help='Include disabled entries')
def list(as_json: bool, show_all: bool):
    """List all cron jobs."""
    lines = get_crontab()
    
    jobs = []
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        
        # Comment lines
        if stripped.startswith('#'):
            if show_all:
                # Try to parse as disabled cron
                parsed = parse_cron_line(stripped[1:].strip())
                if parsed:
                    parsed['disabled'] = True
                    parsed['line'] = idx
                    jobs.append(parsed)
                elif not as_json:
                    click.echo(f"{idx:3d} | {click.style('COMMENT', fg='yellow')} | {stripped}")
        # Blank lines
        elif not stripped:
            if show_all and not as_json:
                click.echo(f"{idx:3d} | {click.style('BLANK', fg='black', dim=True)} |")
        # Active cron jobs
        else:
            parsed = parse_cron_line(stripped)
            if parsed:
                parsed['line'] = idx
                jobs.append(parsed)
    
    if as_json:
        output = {
            'total': len(jobs),
            'active': sum(1 for j in jobs if not j.get('disabled', False)),
            'disabled': sum(1 for j in jobs if j.get('disabled', False)),
            'jobs': jobs
        }
        click.echo(json.dumps(output, indent=2))
    else:
        if not jobs:
            click.echo("No cron jobs found.")
            return
        
        # Header
        click.echo(f"{'LINE':4s} | {'STATUS':8s} | {'SCHEDULE':20s} | COMMAND")
        click.echo('-' * 80)
        
        for job in jobs:
            status = 'DISABLED' if job.get('disabled') else 'ACTIVE'
            status_color = 'red' if job.get('disabled') else 'green'
            
            click.echo(
                f"{job['line']:4d} | "
                f"{click.style(status, fg=status_color):8s} | "
                f"{job['schedule']:20s} | "
                f"{job['command'][:50]}"
            )
        
        click.echo()
        click.echo(f"Total: {len(jobs)} ({sum(1 for j in jobs if not j.get('disabled'))} active, {sum(1 for j in jobs if j.get('disabled'))} disabled)")

@cli.command()
@click.argument('schedule')
@click.argument('command', nargs=-1, required=True)
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
@click.option('--dry-run', is_flag=True, help='Show what would be added without writing')
def add(schedule: str, command: Tuple[str], as_json: bool, dry_run: bool):
    """Add a new cron job.
    
    SCHEDULE: Cron schedule (e.g., "0 9 * * *" or use --every shorthand)
    COMMAND: Command to run
    
    Examples:
        crontab-cli add "0 9 * * *" echo "Good morning"
        crontab-cli add "*/15 * * * *" /path/to/script.sh
    """
    command_str = ' '.join(command)
    
    # Validate schedule format (5 fields)
    parts = schedule.split()
    if len(parts) != 5:
        raise click.ClickException(
            f"Invalid schedule: expected 5 fields (minute hour day month weekday), got {len(parts)}"
        )
    
    new_line = f"{schedule} {command_str}"
    
    if dry_run:
        if as_json:
            click.echo(json.dumps({
                'action': 'add',
                'dry_run': True,
                'line': new_line
            }, indent=2))
        else:
            click.echo(f"Would add: {new_line}")
        return
    
    lines = get_crontab()
    lines.append(new_line)
    set_crontab(lines)
    
    if as_json:
        click.echo(json.dumps({
            'action': 'add',
            'success': True,
            'line': new_line
        }, indent=2))
    else:
        click.echo(f"✅ Added: {new_line}")

@cli.command()
@click.argument('pattern')
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
@click.option('--dry-run', is_flag=True, help='Show what would be removed without writing')
@click.option('-y', '--yes', is_flag=True, help='Skip confirmation')
def remove(pattern: str, as_json: bool, dry_run: bool, yes: bool):
    """Remove cron jobs matching pattern.
    
    PATTERN: Regex pattern to match against command
    
    Examples:
        crontab-cli remove "backup"         # Remove jobs with "backup" in command
        crontab-cli remove "^/path/to"      # Remove jobs starting with path
    """
    lines = get_crontab()
    
    try:
        regex = re.compile(pattern)
    except re.error as e:
        raise click.ClickException(f"Invalid regex pattern: {e}")
    
    matching = []
    new_lines = []
    
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            new_lines.append(line)
            continue
        
        parsed = parse_cron_line(stripped)
        if parsed and regex.search(parsed['command']):
            matching.append((idx, line))
        else:
            new_lines.append(line)
    
    if not matching:
        if as_json:
            click.echo(json.dumps({'action': 'remove', 'removed': 0, 'matches': []}, indent=2))
        else:
            click.echo("No matching cron jobs found.")
        return
    
    if as_json:
        output = {
            'action': 'remove',
            'dry_run': dry_run,
            'removed': len(matching),
            'matches': [{'line': idx, 'content': line} for idx, line in matching]
        }
        click.echo(json.dumps(output, indent=2))
        if not dry_run:
            set_crontab(new_lines)
        return
    
    # Human output
    click.echo(f"Found {len(matching)} matching job(s):")
    for idx, line in matching:
        click.echo(f"  {idx:3d} | {line}")
    
    if dry_run:
        click.echo("\n[DRY RUN] Would remove above jobs.")
        return
    
    if not yes:
        if not click.confirm('\nRemove these jobs?'):
            click.echo("Cancelled.")
            return
    
    set_crontab(new_lines)
    click.echo(f"✅ Removed {len(matching)} job(s).")

@cli.command()
@click.argument('pattern')
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
@click.option('--dry-run', is_flag=True, help='Show what would be disabled without writing')
def disable(pattern: str, as_json: bool, dry_run: bool):
    """Disable cron jobs matching pattern (comment them out).
    
    PATTERN: Regex pattern to match against command
    """
    lines = get_crontab()
    
    try:
        regex = re.compile(pattern)
    except re.error as e:
        raise click.ClickException(f"Invalid regex pattern: {e}")
    
    matching = []
    new_lines = []
    
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            new_lines.append(line)
            continue
        
        parsed = parse_cron_line(stripped)
        if parsed and regex.search(parsed['command']):
            matching.append((idx, line))
            new_lines.append(f"# {line}")
        else:
            new_lines.append(line)
    
    if not matching:
        if as_json:
            click.echo(json.dumps({'action': 'disable', 'disabled': 0}, indent=2))
        else:
            click.echo("No matching cron jobs found.")
        return
    
    if as_json:
        output = {
            'action': 'disable',
            'dry_run': dry_run,
            'disabled': len(matching),
            'matches': [{'line': idx, 'content': line} for idx, line in matching]
        }
        click.echo(json.dumps(output, indent=2))
        if not dry_run:
            set_crontab(new_lines)
        return
    
    # Human output
    click.echo(f"Found {len(matching)} matching job(s):")
    for idx, line in matching:
        click.echo(f"  {idx:3d} | {line}")
    
    if dry_run:
        click.echo("\n[DRY RUN] Would disable above jobs.")
        return
    
    set_crontab(new_lines)
    click.echo(f"✅ Disabled {len(matching)} job(s).")

@cli.command()
@click.argument('pattern')
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
@click.option('--dry-run', is_flag=True, help='Show what would be enabled without writing')
def enable(pattern: str, as_json: bool, dry_run: bool):
    """Enable disabled cron jobs matching pattern (uncomment them).
    
    PATTERN: Regex pattern to match against command
    """
    lines = get_crontab()
    
    try:
        regex = re.compile(pattern)
    except re.error as e:
        raise click.ClickException(f"Invalid regex pattern: {e}")
    
    matching = []
    new_lines = []
    
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or not stripped.startswith('#'):
            new_lines.append(line)
            continue
        
        # Try to parse commented line
        uncommented = stripped[1:].strip()
        parsed = parse_cron_line(uncommented)
        
        if parsed and regex.search(parsed['command']):
            matching.append((idx, stripped))
            new_lines.append(uncommented)
        else:
            new_lines.append(line)
    
    if not matching:
        if as_json:
            click.echo(json.dumps({'action': 'enable', 'enabled': 0}, indent=2))
        else:
            click.echo("No matching disabled cron jobs found.")
        return
    
    if as_json:
        output = {
            'action': 'enable',
            'dry_run': dry_run,
            'enabled': len(matching),
            'matches': [{'line': idx, 'content': line} for idx, line in matching]
        }
        click.echo(json.dumps(output, indent=2))
        if not dry_run:
            set_crontab(new_lines)
        return
    
    # Human output
    click.echo(f"Found {len(matching)} matching disabled job(s):")
    for idx, line in matching:
        click.echo(f"  {idx:3d} | {line}")
    
    if dry_run:
        click.echo("\n[DRY RUN] Would enable above jobs.")
        return
    
    set_crontab(new_lines)
    click.echo(f"✅ Enabled {len(matching)} job(s).")

@cli.command()
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
@click.option('-y', '--yes', is_flag=True, help='Skip confirmation')
def clear(as_json: bool, yes: bool):
    """Clear all cron jobs."""
    lines = get_crontab()
    
    if not lines:
        if as_json:
            click.echo(json.dumps({'action': 'clear', 'removed': 0}, indent=2))
        else:
            click.echo("Crontab is already empty.")
        return
    
    if as_json:
        if yes:
            set_crontab([])
            click.echo(json.dumps({'action': 'clear', 'removed': len(lines)}, indent=2))
        else:
            click.echo(json.dumps({
                'action': 'clear',
                'error': 'Confirmation required (use -y flag)'
            }, indent=2))
            sys.exit(1)
        return
    
    click.echo(f"Current crontab has {len(lines)} line(s).")
    
    if not yes:
        if not click.confirm('Clear all cron jobs?'):
            click.echo("Cancelled.")
            return
    
    set_crontab([])
    click.echo("✅ Cleared all cron jobs.")

@cli.command()
@click.argument('file', type=click.Path(exists=True))
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
@click.option('--append', is_flag=True, help='Append to existing crontab instead of replacing')
@click.option('-y', '--yes', is_flag=True, help='Skip confirmation')
def import_file(file: str, as_json: bool, append: bool, yes: bool):
    """Import crontab from file."""
    try:
        with open(file, 'r') as f:
            new_lines = [line.rstrip('\n') for line in f]
    except Exception as e:
        raise click.ClickException(f"Failed to read file: {e}")
    
    if append:
        existing = get_crontab()
        combined = existing + new_lines
    else:
        combined = new_lines
    
    if as_json:
        if yes or not append:
            set_crontab(combined)
            click.echo(json.dumps({
                'action': 'import',
                'mode': 'append' if append else 'replace',
                'lines': len(new_lines),
                'total': len(combined)
            }, indent=2))
        else:
            click.echo(json.dumps({
                'action': 'import',
                'error': 'Confirmation required (use -y flag)'
            }, indent=2))
            sys.exit(1)
        return
    
    click.echo(f"Importing {len(new_lines)} line(s) from {file}")
    if append:
        click.echo(f"Will append to {len(get_crontab())} existing line(s)")
    
    if not yes:
        if not click.confirm('Proceed?'):
            click.echo("Cancelled.")
            return
    
    set_crontab(combined)
    click.echo(f"✅ Imported {len(new_lines)} line(s).")

@cli.command()
@click.argument('file', type=click.Path())
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
def export(file: str, as_json: bool):
    """Export crontab to file."""
    lines = get_crontab()
    
    if not lines:
        if as_json:
            click.echo(json.dumps({'action': 'export', 'error': 'Crontab is empty'}, indent=2))
        else:
            click.echo("Crontab is empty, nothing to export.")
        return
    
    try:
        with open(file, 'w') as f:
            f.write('\n'.join(lines) + '\n')
    except Exception as e:
        raise click.ClickException(f"Failed to write file: {e}")
    
    if as_json:
        click.echo(json.dumps({
            'action': 'export',
            'file': file,
            'lines': len(lines)
        }, indent=2))
    else:
        click.echo(f"✅ Exported {len(lines)} line(s) to {file}")

@cli.command()
@click.option('--json', 'as_json', is_flag=True, help='Output as JSON')
def validate(as_json: bool):
    """Validate current crontab syntax."""
    lines = get_crontab()
    
    errors = []
    warnings = []
    valid_count = 0
    
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        
        # Skip comments and blank lines
        if not stripped or stripped.startswith('#'):
            continue
        
        parsed = parse_cron_line(stripped)
        if parsed:
            valid_count += 1
        else:
            errors.append({
                'line': idx,
                'content': line,
                'error': 'Invalid cron syntax'
            })
    
    if as_json:
        click.echo(json.dumps({
            'valid': len(errors) == 0,
            'total_lines': len(lines),
            'valid_jobs': valid_count,
            'errors': errors,
            'warnings': warnings
        }, indent=2))
    else:
        if errors:
            click.echo(click.style(f"❌ Found {len(errors)} error(s):", fg='red'))
            for err in errors:
                click.echo(f"  Line {err['line']}: {err['error']}")
                click.echo(f"    {err['content']}")
        else:
            click.echo(click.style(f"✅ Crontab is valid ({valid_count} job(s))", fg='green'))

if __name__ == '__main__':
    cli()
