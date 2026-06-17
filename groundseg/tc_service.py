"""A minimal mock of a Ground Segment telecommand (TC) validation service.

This stands in for the kind of mission-operations component a Ground Segment
test suite has to validate. It receives telecommands, checks them against a
command dictionary and the current spacecraft mode, and returns an
acknowledgement (ACK) or negative acknowledgement (NACK).

It is intentionally simple and dependency-free so that it can act as a
deterministic system under test behind the BDD scenarios and unit tests.
Requires Python 3.10+ (uses ``X | None`` type hints).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class SpacecraftMode(Enum):
    SAFE = "SAFE"
    NOMINAL = "NOMINAL"
    MANEUVER = "MANEUVER"


@dataclass(frozen=True)
class CommandSpec:
    """Definition of a single telecommand in the command dictionary."""

    name: str
    allowed_modes: tuple[SpacecraftMode, ...]
    param_name: str | None = None
    param_min: float | None = None
    param_max: float | None = None


@dataclass
class Acknowledgement:
    """Result returned for every submitted telecommand."""

    accepted: bool
    code: str  # "ACK" or "NACK"
    reason: str = ""


# A small command dictionary. In a real ground segment this would be derived
# from the spacecraft database (e.g. an SCOS-2000 / MIB-style definition).
COMMAND_DICTIONARY: dict[str, CommandSpec] = {
    "PING": CommandSpec(
        name="PING",
        allowed_modes=(
            SpacecraftMode.SAFE,
            SpacecraftMode.NOMINAL,
            SpacecraftMode.MANEUVER,
        ),
    ),
    "SET_THRUSTER_LEVEL": CommandSpec(
        name="SET_THRUSTER_LEVEL",
        allowed_modes=(SpacecraftMode.NOMINAL, SpacecraftMode.MANEUVER),
        param_name="level",
        param_min=0.0,
        param_max=100.0,
    ),
    "RESET_PAYLOAD": CommandSpec(
        name="RESET_PAYLOAD",
        allowed_modes=(SpacecraftMode.NOMINAL,),
    ),
}


class TelecommandService:
    """Validates and dispatches telecommands against the command dictionary."""

    def __init__(
        self,
        mode: SpacecraftMode = SpacecraftMode.NOMINAL,
        dictionary: dict[str, CommandSpec] | None = None,
    ) -> None:
        self.mode = mode
        self.dictionary = dictionary if dictionary is not None else COMMAND_DICTIONARY
        self.dispatched: list[str] = []

    def set_mode(self, mode: SpacecraftMode) -> None:
        self.mode = mode

    def submit(self, name: str, params: dict | None = None) -> Acknowledgement:
        """Validate a telecommand and, if valid, record it as dispatched."""
        params = params or {}

        spec = self.dictionary.get(name)
        if spec is None:
            return Acknowledgement(False, "NACK", f"unknown command '{name}'")

        if self.mode not in spec.allowed_modes:
            return Acknowledgement(
                False,
                "NACK",
                f"command '{name}' not permitted in mode {self.mode.value}",
            )

        if spec.param_name is not None:
            if spec.param_name not in params:
                return Acknowledgement(
                    False, "NACK", f"missing parameter '{spec.param_name}'"
                )
            value = params[spec.param_name]
            assert spec.param_min is not None and spec.param_max is not None
            if not (spec.param_min <= value <= spec.param_max):
                return Acknowledgement(
                    False,
                    "NACK",
                    f"parameter '{spec.param_name}'={value} out of range "
                    f"[{spec.param_min}, {spec.param_max}]",
                )

        self.dispatched.append(name)
        return Acknowledgement(True, "ACK", f"'{name}' accepted")
