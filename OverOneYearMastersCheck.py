#!/usr/bin/env python3
"""List recurring Microsoft Graph event master records created over one year ago."""

import json
import os
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen


REQUIRED_ENVIRONMENT_VARIABLES = (
    "GRAPH_TENANT_ID",
    "GRAPH_CLIENT_ID",
    "GRAPH_CLIENT_SECRET",
    "GRAPH_USER_ID",
)


def environment_settings(environment=os.environ):
    """Return the required Graph settings or raise a helpful error."""
    missing = [name for name in REQUIRED_ENVIRONMENT_VARIABLES if not environment.get(name)]
    if missing:
        raise RuntimeError(
            "Missing required environment variable(s): " + ", ".join(missing)
        )
    return {name: environment[name] for name in REQUIRED_ENVIRONMENT_VARIABLES}


def request_json(url, *, data=None, headers=None):
    request = Request(url, data=data, headers=headers or {})
    with urlopen(request) as response:
        return json.load(response)


def access_token(tenant_id, client_id, client_secret):
    """Get an application access token using the client credentials flow."""
    token_url = (
        "https://login.microsoftonline.com/"
        f"{quote(tenant_id, safe='')}/oauth2/v2.0/token"
    )
    body = urlencode(
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "client_credentials",
            "scope": "https://graph.microsoft.com/.default",
        }
    ).encode()
    response = request_json(
        token_url,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        return response["access_token"]
    except KeyError as error:
        raise RuntimeError("The token response did not contain an access token.") from error


def events_url(user_id):
    """Build the Graph events endpoint without expanding recurrence occurrences."""
    query = urlencode(
        {
            "$select": "id,subject,type,createdDateTime,lastModifiedDateTime",
            "$top": "100",
        }
    )
    return (
        "https://graph.microsoft.com/v1.0/users/"
        f"{quote(user_id, safe='')}/events?{query}"
    )


def graph_events(user_id, token):
    """Yield all event records, following Graph pagination."""
    url = events_url(user_id)
    headers = {"Authorization": "Bearer " + token}
    while url:
        response = request_json(url, headers=headers)
        yield from response.get("value", [])
        url = response.get("@odata.nextLink")


def parse_graph_datetime(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def old_series_masters(events, cutoff):
    """Yield recurring series masters that were created before ``cutoff``."""
    for event in events:
        created = event.get("createdDateTime")
        if event.get("type") == "seriesMaster" and created:
            if parse_graph_datetime(created) < cutoff:
                yield event


def main():
    settings = environment_settings()
    token = access_token(
        settings["GRAPH_TENANT_ID"],
        settings["GRAPH_CLIENT_ID"],
        settings["GRAPH_CLIENT_SECRET"],
    )
    cutoff = datetime.now(timezone.utc) - timedelta(days=365)
    masters = old_series_masters(
        graph_events(settings["GRAPH_USER_ID"], token), cutoff
    )
    for event in masters:
        print(
            f'{event["id"]}\t{event.get("subject", "")}\t'
            f'{event["createdDateTime"]}'
        )


if __name__ == "__main__":
    main()
