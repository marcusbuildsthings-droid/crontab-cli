# crontab-cli - AI Agent Skill

**Package:** `crontab-cli` (PyPI)  
**Purpose:** Manage cron jobs from command line - list, add, remove, enable/disable

## Quick Command Reference

| Command | Purpose | JSON Output |
|---------|---------|-------------|
| `crontab-cli list` | List active cron jobs | ✅ `--json` |
| `crontab-cli list --all` | Include disabled jobs | ✅ `--json` |
| `crontab-cli add "0 9 * * *" cmd` | Add new cron job | ✅ `--json` |
| `crontab-cli remove "pattern"` | Remove jobs by regex | ✅ `--json` |
| `crontab-cli disable "pattern"` | Disable jobs (comment out) | ✅ `--json` |
| `crontab-cli enable "pattern"` | Enable disabled jobs | ✅ `--json` |
| `crontab-cli clear` | Clear all jobs | ✅ `--json` |
| `crontab-cli import file.cron` | Import from file | ✅ `--json` |
| `crontab-cli export file.cron` | Export to file | ✅ `--json` |
| `crontab-cli validate` | Validate syntax | ✅ `--json` |

## Installation

```bash
pip install crontab-cli
```

**Check if installed:**
```bash
which crontab-cli && echo "installed" || echo "not installed"
```

## Common Tasks

### List all cron jobs

```bash
crontab-cli list --json
```

**JSON Schema:**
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
      "command": "/path/to/script.sh",
      "disabled": false
    }
  ]
}
```

### Add a cron job

```bash
# Basic add
crontab-cli add "0 2 * * *" /scripts/backup.sh --json

# With preview
crontab-cli add "*/15 * * * *" /monitor.py --dry-run --json
```

**Success response:**
```json
{
  "action": "add",
  "success": true,
  "line": "0 2 * * * /scripts/backup.sh"
}
```

### Remove jobs by pattern

```bash
# Remove matching jobs (with confirmation prompt)
crontab-cli remove "backup" --json

# Force remove without confirmation
crontab-cli remove "backup" -y --json

# Preview without removing
crontab-cli remove "backup" --dry-run --json
```

**Response:**
```json
{
  "action": "remove",
  "dry_run": false,
  "removed": 2,
  "matches": [
    {"line": 3, "content": "0 2 * * * /scripts/backup.sh"},
    {"line": 7, "content": "0 3 * * * /scripts/backup-db.sh"}
  ]
}
```

### Disable/Enable jobs

```bash
# Disable (comment out) jobs matching pattern
crontab-cli disable "backup" --json

# Enable disabled jobs
crontab-cli enable "backup" --json
```

**Response:**
```json
{
  "action": "disable",
  "dry_run": false,
  "disabled": 1,
  "matches": [
    {"line": 3, "content": "0 2 * * * /scripts/backup.sh"}
  ]
}
```

### Clear all jobs

```bash
# Clear with confirmation
crontab-cli clear -y --json
```

**Response:**
```json
{
  "action": "clear",
  "removed": 5
}
```

### Import/Export

```bash
# Export current crontab
crontab-cli export /tmp/crontab-backup.txt --json

# Import (replace current)
crontab-cli import /tmp/crontab-backup.txt -y --json

# Import (append to current)
crontab-cli import /tmp/new-jobs.txt --append -y --json
```

**Export response:**
```json
{
  "action": "export",
  "file": "/tmp/crontab-backup.txt",
  "lines": 5
}
```

**Import response:**
```json
{
  "action": "import",
  "mode": "replace",
  "lines": 5,
  "total": 5
}
```

### Validate crontab syntax

```bash
crontab-cli validate --json
```

**Valid response:**
```json
{
  "valid": true,
  "total_lines": 10,
  "valid_jobs": 5,
  "errors": [],
  "warnings": []
}
```

**Invalid response:**
```json
{
  "valid": false,
  "total_lines": 10,
  "valid_jobs": 4,
  "errors": [
    {
      "line": 7,
      "content": "invalid cron line",
      "error": "Invalid cron syntax"
    }
  ],
  "warnings": []
}
```

## Cron Schedule Format

Cron schedule has 5 fields:
```
minute hour day month weekday command
```

**Examples:**
- `0 9 * * *` - Every day at 9:00 AM
- `*/15 * * * *` - Every 15 minutes
- `0 2 * * 1` - Every Monday at 2:00 AM
- `30 3 1 * *` - First day of month at 3:30 AM
- `0 */4 * * *` - Every 4 hours

**Field values:**
- minute: 0-59
- hour: 0-23
- day: 1-31
- month: 1-12
- weekday: 0-7 (0 and 7 are Sunday)

**Special characters:**
- `*` - any value
- `,` - list (e.g., `1,15,30`)
- `-` - range (e.g., `9-17`)
- `/` - step (e.g., `*/15`)

## Pattern Matching

The `remove`, `disable`, and `enable` commands use regex patterns to match commands.

**Examples:**
```bash
# Match exact string
crontab-cli remove "backup.sh"

# Match prefix
crontab-cli remove "^/scripts/"

# Match suffix
crontab-cli remove "\.py$"

# Match any backup job
crontab-cli disable "backup"

# Match multiple patterns (OR)
crontab-cli remove "backup|archive"
```

## Exit Codes

- `0` - Success
- `1` - Error or validation failure
- `2` - User cancelled confirmation (interactive mode)

## Error Handling

All commands return proper exit codes and JSON errors:

```json
{
  "action": "add",
  "error": "Invalid schedule: expected 5 fields, got 3"
}
```

Common errors:
- Invalid schedule format (not 5 fields)
- Invalid regex pattern
- Failed to read/write crontab
- Confirmation required (when `-y` not used in JSON mode)

## Automation Examples

### Check if job exists

```bash
if crontab-cli list --json | jq -e '.jobs[] | select(.command | contains("backup"))' > /dev/null; then
  echo "Backup job exists"
else
  echo "No backup job found"
fi
```

### Add job if not exists

```bash
if ! crontab-cli list --json | jq -e '.jobs[] | select(.command | contains("backup"))' > /dev/null; then
  crontab-cli add "0 2 * * *" /scripts/backup.sh
fi
```

### Count active jobs

```bash
active_count=$(crontab-cli list --json | jq '.active')
echo "Active jobs: $active_count"
```

### Find jobs by schedule

```bash
# Find jobs running every 15 minutes
crontab-cli list --json | jq '.jobs[] | select(.schedule | startswith("*/15"))'
```

### Temporarily disable all backup jobs

```bash
# Disable
crontab-cli disable "backup" -y

# Re-enable later
crontab-cli enable "backup" -y
```

## Integration with Other Tools

### With jq for filtering

```bash
# Get all commands as array
crontab-cli list --json | jq -r '.jobs[].command'

# Get disabled jobs only
crontab-cli list --all --json | jq '.jobs[] | select(.disabled == true)'

# Get jobs running at specific hour
crontab-cli list --json | jq '.jobs[] | select(.hour == "2")'
```

### With cron schedule parser

```bash
# List jobs, parse schedule with cronspeak
crontab-cli list --json | jq -r '.jobs[].schedule' | while read schedule; do
  echo "$schedule -> $(cronspeak explain "$schedule")"
done
```

## Prerequisites

- Python 3.8+
- `crontab` command (standard on Unix-like systems)
- For automation: `jq` recommended for JSON parsing

## Security Considerations

- This tool directly modifies system crontab
- Always use `--dry-run` first for destructive operations
- Pattern matching uses regex - test patterns carefully
- Export backups before bulk modifications

## Best Practices

1. **Always backup first:** `crontab-cli export ~/crontab-backup-$(date +%Y%m%d).txt`
2. **Use dry-run:** Test with `--dry-run` before actual changes
3. **Validate after changes:** `crontab-cli validate`
4. **Use patterns carefully:** Test regex patterns with small matches first
5. **Keep JSON logs:** Save JSON output for audit trails

## Links

- **GitHub:** https://github.com/marcusbuildsthings-droid/crontab-cli
- **PyPI:** https://pypi.org/project/crontab-cli/
