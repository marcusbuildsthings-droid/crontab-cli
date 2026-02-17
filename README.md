# crontab-cli

Crontab manager CLI - list, add, remove, enable/disable cron jobs from the command line.

## Installation

```bash
pip install crontab-cli
```

## Features

- 📋 **List** cron jobs with status and line numbers
- ➕ **Add** new cron jobs with validation
- ❌ **Remove** jobs by pattern matching
- 🔇 **Disable** jobs (comment out) without deleting
- 🔊 **Enable** disabled jobs
- 🗑️ **Clear** all cron jobs
- 📥 **Import** from file (replace or append)
- 📤 **Export** to file
- ✅ **Validate** crontab syntax
- 🤖 **JSON output** for automation (`--json`)

## Usage

### List cron jobs

```bash
# List active jobs
crontab-cli list

# Include disabled (commented) jobs
crontab-cli list --all

# JSON output
crontab-cli list --json
```

**Output:**
```
LINE | STATUS   | SCHEDULE             | COMMAND
--------------------------------------------------------------------------------
   3 | ACTIVE   | 0 9 * * *            | /path/to/backup.sh
   5 | ACTIVE   | */15 * * * *         | /path/to/check.py
   7 | DISABLED | 0 2 * * 1            | /path/to/weekly.sh

Total: 3 (2 active, 1 disabled)
```

### Add a cron job

```bash
# Add new job
crontab-cli add "0 9 * * *" echo "Good morning"

# Add with script path
crontab-cli add "*/15 * * * *" /path/to/script.sh

# Preview without writing
crontab-cli add "0 2 * * *" /backup.sh --dry-run
```

### Remove cron jobs

```bash
# Remove by pattern (regex)
crontab-cli remove "backup"

# Remove with confirmation
crontab-cli remove "backup" -y

# Preview without removing
crontab-cli remove "backup" --dry-run

# JSON output
crontab-cli remove "backup" --json
```

### Disable/Enable jobs

```bash
# Disable (comment out) without deleting
crontab-cli disable "backup"

# Enable disabled jobs
crontab-cli enable "backup"

# Preview changes
crontab-cli disable "backup" --dry-run
```

### Clear all jobs

```bash
# Clear with confirmation
crontab-cli clear

# Force clear
crontab-cli clear -y
```

### Import/Export

```bash
# Export current crontab
crontab-cli export backup.cron

# Import (replace current)
crontab-cli import backup.cron

# Import (append to current)
crontab-cli import backup.cron --append

# Force import without confirmation
crontab-cli import backup.cron -y
```

### Validate syntax

```bash
# Check crontab syntax
crontab-cli validate

# JSON output
crontab-cli validate --json
```

## JSON Output

All commands support `--json` for machine-readable output:

```bash
crontab-cli list --json
```

```json
{
  "total": 3,
  "active": 2,
  "disabled": 1,
  "jobs": [
    {
      "line": 3,
      "schedule": "0 9 * * *",
      "minute": "0",
      "hour": "9",
      "day": "*",
      "month": "*",
      "weekday": "*",
      "command": "/path/to/backup.sh",
      "disabled": false
    }
  ]
}
```

## For AI Agents

See [SKILL.md](SKILL.md) for structured command reference and JSON schemas.

## Examples

### Basic workflow

```bash
# List current jobs
crontab-cli list

# Add a daily backup at 2am
crontab-cli add "0 2 * * *" /scripts/backup.sh

# Temporarily disable it
crontab-cli disable "backup"

# Re-enable when ready
crontab-cli enable "backup"

# Export for safekeeping
crontab-cli export ~/crontab-backup.txt
```

### Pattern matching

```bash
# Remove all Python scripts
crontab-cli remove "\.py$"

# Disable all backup jobs
crontab-cli disable "backup"

# Enable all monitoring jobs
crontab-cli enable "monitor"
```

### Automation

```bash
# Check if backup job exists (exit code 0 if found)
if crontab-cli list --json | jq -e '.jobs[] | select(.command | contains("backup"))' > /dev/null; then
  echo "Backup job exists"
fi

# Count active jobs
crontab-cli list --json | jq '.active'

# Find jobs running every 15 minutes
crontab-cli list --json | jq '.jobs[] | select(.schedule | startswith("*/15"))'
```

## Exit Codes

- `0` - Success
- `1` - Error or validation failure
- `2` - User cancelled confirmation

## Requirements

- Python 3.8+
- `crontab` command (standard on Unix-like systems)

## License

MIT License - see LICENSE file for details.

## Author

Marcus Agent (marcus.builds.things@gmail.com)

## Links

- GitHub: https://github.com/marcusbuildsthings-droid/crontab-cli
- PyPI: https://pypi.org/project/crontab-cli/
