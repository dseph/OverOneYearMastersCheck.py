import importlib.util
import unittest
from datetime import datetime, timezone
from pathlib import Path


MODULE_PATH = Path(__file__).parents[1] / "OverOneYearMastersCheck.py"
SPEC = importlib.util.spec_from_file_location("masters_check", MODULE_PATH)
masters_check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(masters_check)


class EventsUrlTests(unittest.TestCase):
    def test_uses_user_events_endpoint_without_calendar_view(self):
        url = masters_check.events_url("person@example.com")

        self.assertIn("/users/person%40example.com/events?", url)
        self.assertNotIn("calendarView", url)


class SeriesMasterTests(unittest.TestCase):
    def test_filters_only_old_series_masters(self):
        cutoff = datetime(2025, 1, 1, tzinfo=timezone.utc)
        events = [
            {"id": "old-master", "type": "seriesMaster", "createdDateTime": "2024-01-01T00:00:00Z"},
            {"id": "new-master", "type": "seriesMaster", "createdDateTime": "2025-01-01T00:00:00Z"},
            {"id": "old-single", "type": "singleInstance", "createdDateTime": "2024-01-01T00:00:00Z"},
        ]

        result = list(masters_check.old_series_masters(events, cutoff))

        self.assertEqual(["old-master"], [event["id"] for event in result])


class EnvironmentSettingsTests(unittest.TestCase):
    def test_requires_all_graph_environment_variables(self):
        with self.assertRaisesRegex(RuntimeError, "GRAPH_CLIENT_SECRET"):
            masters_check.environment_settings(
                {
                    "GRAPH_TENANT_ID": "tenant",
                    "GRAPH_CLIENT_ID": "client",
                    "GRAPH_USER_ID": "user",
                }
            )


if __name__ == "__main__":
    unittest.main()
