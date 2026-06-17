Feature: Telecommand validation in the Ground Segment
  As a Ground Segment operator
  I want telecommands validated against the command dictionary and spacecraft mode
  So that only safe, well-formed commands are uplinked to the spacecraft

  Background:
    Given a telecommand service

  Scenario: A known command is accepted in a permitted mode
    Given the spacecraft is in NOMINAL mode
    When I submit the telecommand "PING"
    Then the command is acknowledged
    And the acknowledgement code is "ACK"

  Scenario: An unknown command is rejected
    Given the spacecraft is in NOMINAL mode
    When I submit the telecommand "OPEN_AIRLOCK"
    Then the command is rejected
    And the reason mentions "unknown command"

  Scenario: A command is rejected when the spacecraft mode does not permit it
    Given the spacecraft is in SAFE mode
    When I submit the telecommand "RESET_PAYLOAD"
    Then the command is rejected
    And the reason mentions "not permitted in mode SAFE"

  Scenario Outline: Thruster level is range-checked against the command dictionary
    Given the spacecraft is in MANEUVER mode
    When I submit the telecommand "SET_THRUSTER_LEVEL" with level <level>
    Then the command is <outcome>

    Examples:
      | level | outcome      |
      | 0     | acknowledged |
      | 50    | acknowledged |
      | 100   | acknowledged |
      | 150   | rejected     |
      | -10   | rejected     |
