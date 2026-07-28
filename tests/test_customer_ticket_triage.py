"""Unit tests for customer_ticket_triage."""

from __future__ import annotations

import json
import sys

import pytest

from customer_ticket_triage import (
    Severity,
    Ticket,
    TriageResult,
    arr_score,
    demo_tickets,
    keyword_score,
    load_tickets,
    main,
    parse_ticket,
    recommend_action,
    summarize,
    triage,
)


def make_ticket(**overrides: object) -> Ticket:
    defaults: dict[str, object] = {
        "id": "T-1",
        "customer": "Acme Corp",
        "severity": Severity.LOW,
        "subject": "Question",
        "description": "Nothing urgent",
        "tags": (),
        "arr": 0,
    }
    defaults.update(overrides)
    return Ticket(**defaults)  # type: ignore[arg-type]


class TestParseTicket:
    def test_parses_and_normalizes_fields(self) -> None:
        ticket = parse_ticket(
            {
                "id": " T-100 ",
                "customer": " Acme Corp ",
                "severity": "HIGH",
                "subject": " Sync failing ",
                "description": " Records fail to sync ",
                "tags": [" Integration ", "SALESFORCE", "  ", ""],
                "arr": "250000",
            }
        )

        assert ticket == Ticket(
            id="T-100",
            customer="Acme Corp",
            severity=Severity.HIGH,
            subject="Sync failing",
            description="Records fail to sync",
            tags=("integration", "salesforce"),
            arr=250000,
        )

    def test_defaults_tags_and_arr(self) -> None:
        ticket = parse_ticket(
            {
                "id": "T-1",
                "customer": "Globex",
                "severity": "low",
                "subject": "Docs",
                "description": "Where are the docs",
            }
        )

        assert ticket.tags == ()
        assert ticket.arr == 0

    def test_reports_all_missing_fields(self) -> None:
        with pytest.raises(ValueError) as excinfo:
            parse_ticket({"id": "T-1", "customer": "Acme Corp"})

        assert "ticket missing fields: severity, subject, description" in str(excinfo.value)

    def test_rejects_unknown_severity(self) -> None:
        raw = {
            "id": "T-1",
            "customer": "Acme Corp",
            "severity": "urgent",
            "subject": "s",
            "description": "d",
        }

        with pytest.raises(ValueError) as excinfo:
            parse_ticket(raw)

        message = str(excinfo.value)
        assert "invalid severity 'urgent'" in message
        assert "low, medium, high, critical" in message


class TestScoring:
    def test_keyword_score_sums_matches_across_subject_and_description(self) -> None:
        ticket = make_ticket(subject="Sync DOWN", description="Users cannot login")

        assert keyword_score(ticket) == 15 + 25 + 20

    def test_keyword_score_is_zero_without_matches(self) -> None:
        assert keyword_score(make_ticket(subject="Feature request", description="Nice to have")) == 0

    @pytest.mark.parametrize(
        ("arr", "expected"),
        [
            (0, 0),
            (24_999, 0),
            (25_000, 10),
            (99_999, 10),
            (100_000, 20),
            (499_999, 20),
            (500_000, 30),
            (5_000_000, 30),
        ],
    )
    def test_arr_score_bands(self, arr: int, expected: int) -> None:
        assert arr_score(arr) == expected

    @pytest.mark.parametrize(
        ("score", "expected"),
        [
            (0, "acknowledge and monitor for duplicates"),
            (29, "acknowledge and monitor for duplicates"),
            (30, "route to support queue with product-area tag"),
            (59, "route to support queue with product-area tag"),
            (60, "prioritize in current sprint and request reproduction details"),
            (89, "prioritize in current sprint and request reproduction details"),
            (90, "assign senior engineer and schedule same-day customer update"),
            (119, "assign senior engineer and schedule same-day customer update"),
            (120, "page on-call engineer and create customer-facing incident update"),
        ],
    )
    def test_recommend_action_thresholds(self, score: int, expected: str) -> None:
        assert recommend_action(score) == expected


class TestTriage:
    def test_combines_severity_keywords_and_arr(self) -> None:
        ticket = make_ticket(
            severity=Severity.HIGH,
            subject="Outage",
            description="Service is down",
            arr=120_000,
        )

        result = triage(ticket)

        assert result.ticket is ticket
        assert result.score == 60 + 25 + 25 + 20
        assert result.action == recommend_action(result.score)

    def test_vip_and_security_tags_add_points(self) -> None:
        base = make_ticket(severity=Severity.LOW)
        tagged = make_ticket(severity=Severity.LOW, tags=("vip", "security"))

        assert triage(base).score == 10
        assert triage(tagged).score == 10 + 15 + 20

    def test_critical_vip_outage_pages_on_call(self) -> None:
        ticket = parse_ticket(demo_tickets()[0])

        assert triage(ticket).action == "page on-call engineer and create customer-facing incident update"


class TestSummarize:
    def test_groups_by_customer_and_ranks_top_five(self) -> None:
        results = [
            TriageResult(ticket=make_ticket(id=f"T-{index}", customer="Acme Corp"), score=index, action="a")
            for index in range(6)
        ]
        results.append(TriageResult(ticket=make_ticket(id="T-9", customer="Globex"), score=3, action="b"))

        summary = summarize(results)

        assert summary["ticket_count"] == 7
        assert [entry["id"] for entry in summary["highest_priority"]] == ["T-5", "T-4", "T-3", "T-9", "T-2"]
        assert summary["highest_priority"][0] == {
            "id": "T-5",
            "customer": "Acme Corp",
            "score": 5,
            "action": "a",
        }
        assert list(summary["customers"]) == ["Acme Corp", "Globex"]
        assert summary["customers"]["Acme Corp"] == {"ticket_count": 6, "max_score": 5}
        assert summary["customers"]["Globex"] == {"ticket_count": 1, "max_score": 3}


class TestLoadTickets:
    def test_reads_ticket_list(self, tmp_path) -> None:
        path = tmp_path / "tickets.json"
        path.write_text(json.dumps(demo_tickets()), encoding="utf-8")

        assert load_tickets(path) == demo_tickets()

    def test_rejects_non_list_payload(self, tmp_path) -> None:
        path = tmp_path / "tickets.json"
        path.write_text(json.dumps({"id": "T-1"}), encoding="utf-8")

        with pytest.raises(ValueError, match="must be a list of ticket objects"):
            load_tickets(path)


class TestMain:
    def test_demo_prints_summary_json(self, monkeypatch, capsys) -> None:
        monkeypatch.setattr(sys, "argv", ["customer_ticket_triage.py", "--demo"])

        main()

        summary = json.loads(capsys.readouterr().out)
        assert summary["ticket_count"] == 3
        assert set(summary["customers"]) == {"Acme Corp", "Globex", "Northwind"}

    def test_input_file_is_triaged(self, monkeypatch, capsys, tmp_path) -> None:
        path = tmp_path / "tickets.json"
        path.write_text(json.dumps(demo_tickets()[:1]), encoding="utf-8")
        monkeypatch.setattr(
            sys, "argv", ["customer_ticket_triage.py", "--input", str(path)]
        )

        main()

        summary = json.loads(capsys.readouterr().out)
        assert summary["ticket_count"] == 1
        assert summary["highest_priority"][0]["id"] == "T-100"

    def test_requires_demo_or_input(self, monkeypatch) -> None:
        monkeypatch.setattr(sys, "argv", ["customer_ticket_triage.py"])

        with pytest.raises(SystemExit):
            main()
