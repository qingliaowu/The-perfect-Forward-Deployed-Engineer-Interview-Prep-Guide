"""Unit tests for python_foundations_drills."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import pytest

from python_foundations_drills import (
    UsageEvent,
    active_users,
    adoption_summary,
    demo,
    group_events_by_customer,
    load_json,
    normalize_customer_name,
    parse_iso_datetime,
    parse_usage_events,
    top_features,
)


def make_event(
    customer: str = "Acme Corp",
    user_id: str = "u-001",
    feature: str = "dashboard",
    minute: int = 0,
) -> UsageEvent:
    return UsageEvent(
        customer=customer,
        user_id=user_id,
        feature=feature,
        timestamp=datetime(2026, 6, 28, 10, minute, tzinfo=timezone.utc),
    )


class TestParseIsoDatetime:
    def test_zulu_suffix_is_utc(self) -> None:
        assert parse_iso_datetime("2026-06-28T10:00:00Z") == datetime(
            2026, 6, 28, 10, 0, tzinfo=timezone.utc
        )

    def test_naive_timestamp_is_assumed_utc(self) -> None:
        assert parse_iso_datetime("2026-06-28T10:00:00") == datetime(
            2026, 6, 28, 10, 0, tzinfo=timezone.utc
        )

    def test_offset_timestamp_is_converted_to_utc(self) -> None:
        parsed = parse_iso_datetime("2026-06-28T12:00:00+02:00")

        assert parsed == datetime(2026, 6, 28, 10, 0, tzinfo=timezone.utc)
        assert parsed.tzinfo == timezone.utc

    def test_invalid_timestamp_raises(self) -> None:
        with pytest.raises(ValueError):
            parse_iso_datetime("not-a-timestamp")


class TestNormalizeCustomerName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            (" acme corp ", "Acme Corp"),
            ("ACME   CORP", "Acme Corp"),
            ("northwind", "Northwind"),
            ("", ""),
            ("   ", ""),
        ],
    )
    def test_normalization(self, value: str, expected: str) -> None:
        assert normalize_customer_name(value) == expected


class TestParseUsageEvents:
    def test_normalizes_customer_and_feature(self) -> None:
        events = parse_usage_events(
            [
                {
                    "customer": "  acme   corp ",
                    "user_id": " u-001 ",
                    "feature": " Dashboard ",
                    "timestamp": "2026-06-28T10:00:00Z",
                }
            ]
        )

        assert events == [
            UsageEvent(
                customer="Acme Corp",
                user_id="u-001",
                feature="dashboard",
                timestamp=datetime(2026, 6, 28, 10, 0, tzinfo=timezone.utc),
            )
        ]

    def test_empty_input(self) -> None:
        assert parse_usage_events([]) == []

    def test_missing_field_reports_index(self) -> None:
        raw = [
            {
                "customer": "Acme Corp",
                "user_id": "u-001",
                "feature": "dashboard",
                "timestamp": "2026-06-28T10:00:00Z",
            },
            {"customer": "Acme Corp", "user_id": "u-002", "feature": "export"},
        ]

        with pytest.raises(ValueError) as excinfo:
            parse_usage_events(raw)

        assert "event 1 is missing required field" in str(excinfo.value)
        assert "timestamp" in str(excinfo.value)

    def test_blank_required_field_is_rejected(self) -> None:
        raw = [
            {
                "customer": "   ",
                "user_id": "u-001",
                "feature": "dashboard",
                "timestamp": "2026-06-28T10:00:00Z",
            }
        ]

        with pytest.raises(ValueError, match="event 0 has an empty required field"):
            parse_usage_events(raw)


class TestAggregations:
    def test_group_events_by_customer(self) -> None:
        events = [
            make_event(customer="Acme Corp"),
            make_event(customer="Northwind", minute=5),
            make_event(customer="Acme Corp", minute=10),
        ]

        grouped = group_events_by_customer(events)

        assert type(grouped) is dict
        assert list(grouped) == ["Acme Corp", "Northwind"]
        assert len(grouped["Acme Corp"]) == 2
        assert len(grouped["Northwind"]) == 1

    def test_top_features_orders_by_count_and_honors_limit(self) -> None:
        events = [
            make_event(feature="dashboard"),
            make_event(feature="dashboard", minute=1),
            make_event(feature="export", minute=2),
            make_event(feature="export", minute=3),
            make_event(feature="alerts", minute=4),
        ]

        assert top_features(events)[:2] == [("dashboard", 2), ("export", 2)]
        assert top_features(events, limit=1) == [("dashboard", 2)]
        assert len(top_features(events)) == 3

    def test_active_users_is_deduplicated(self) -> None:
        events = [
            make_event(user_id="u-001"),
            make_event(user_id="u-001", minute=1),
            make_event(user_id="u-002", minute=2),
        ]

        assert active_users(events) == {"u-001", "u-002"}

    def test_adoption_summary_is_sorted_per_customer(self) -> None:
        events = [
            make_event(customer="Northwind", user_id="u-003"),
            make_event(customer="Acme Corp", user_id="u-001", minute=1),
            make_event(customer="Acme Corp", user_id="u-002", feature="export", minute=2),
            make_event(customer="Acme Corp", user_id="u-001", minute=3),
        ]

        summary = adoption_summary(events)

        assert list(summary) == ["Acme Corp", "Northwind"]
        assert summary["Acme Corp"] == {
            "event_count": 3,
            "active_users": 2,
            "top_features": [("dashboard", 2), ("export", 1)],
        }
        assert summary["Northwind"]["active_users"] == 1

    def test_adoption_summary_of_empty_events(self) -> None:
        assert adoption_summary([]) == {}


class TestLoadJson:
    def test_reads_json_payload(self, tmp_path) -> None:
        path = tmp_path / "events.json"
        path.write_text(json.dumps([{"customer": "Acme Corp"}]), encoding="utf-8")

        assert load_json(path) == [{"customer": "Acme Corp"}]

    def test_invalid_json_raises(self, tmp_path) -> None:
        path = tmp_path / "events.json"
        path.write_text("{not json", encoding="utf-8")

        with pytest.raises(json.JSONDecodeError):
            load_json(path)


class TestDemo:
    def test_prints_summary_for_normalized_customers(self, capsys) -> None:
        demo()

        summary = json.loads(capsys.readouterr().out)
        assert list(summary) == ["Acme Corp", "Northwind"]
        assert summary["Acme Corp"] == {
            "event_count": 3,
            "active_users": 2,
            "top_features": [["dashboard", 2], ["export", 1]],
        }
