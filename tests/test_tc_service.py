"""Unit tests for the TelecommandService.

These sit underneath the behave scenarios: behave covers operator-facing
behaviour, while these exercise the service directly. Both layers feed the
same Allure report.
"""

import pytest

from groundseg.tc_service import SpacecraftMode, TelecommandService


def test_known_command_accepted_in_nominal():
    svc = TelecommandService(SpacecraftMode.NOMINAL)
    ack = svc.submit("PING")
    assert ack.accepted
    assert ack.code == "ACK"


def test_unknown_command_rejected():
    svc = TelecommandService(SpacecraftMode.NOMINAL)
    ack = svc.submit("OPEN_AIRLOCK")
    assert not ack.accepted
    assert "unknown command" in ack.reason


def test_mode_restricted_command_rejected():
    svc = TelecommandService(SpacecraftMode.SAFE)
    ack = svc.submit("RESET_PAYLOAD")
    assert not ack.accepted
    assert "not permitted" in ack.reason


def test_missing_parameter_rejected():
    svc = TelecommandService(SpacecraftMode.NOMINAL)
    ack = svc.submit("SET_THRUSTER_LEVEL")
    assert not ack.accepted
    assert "missing parameter" in ack.reason


@pytest.mark.parametrize(
    "level,accepted",
    [(0, True), (50, True), (100, True), (150, False), (-10, False)],
)
def test_thruster_level_range(level, accepted):
    svc = TelecommandService(SpacecraftMode.MANEUVER)
    ack = svc.submit("SET_THRUSTER_LEVEL", {"level": level})
    assert ack.accepted is accepted


def test_dispatched_log_records_accepted_only():
    svc = TelecommandService(SpacecraftMode.NOMINAL)
    svc.submit("PING")          # accepted
    svc.submit("OPEN_AIRLOCK")  # rejected
    assert svc.dispatched == ["PING"]
