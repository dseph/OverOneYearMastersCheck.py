# OverOneYearMastersCheck.py

Lists recurring Microsoft Graph event master records created more than one year ago.

## Requirements

- Microsoft Graph application permission: `Calendars.Read` (admin consent).
- Python 3 with no third-party packages required.

Set these environment variables before running:

```sh
export GRAPH_TENANT_ID=...
export GRAPH_CLIENT_ID=...
export GRAPH_CLIENT_SECRET=...
export GRAPH_USER_ID=...
python OverOneYearMastersCheck.py
```

The script uses the application client-credentials flow and queries
`/users/{id}/events`. It intentionally does not use `calendarView`, so recurring
occurrences are not expanded; only the series master records are evaluated.
