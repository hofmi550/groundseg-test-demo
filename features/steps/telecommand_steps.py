"""Step definitions binding the Gherkin scenarios to the TelecommandService."""

from behave import given, when, then

from groundseg.tc_service import SpacecraftMode, TelecommandService


@given("a telecommand service")
def step_create_service(context):
    context.service = TelecommandService()
    context.ack = None


@given("the spacecraft is in {mode} mode")
def step_set_mode(context, mode):
    context.service.set_mode(SpacecraftMode[mode])


@when('I submit the telecommand "{name}"')
def step_submit(context, name):
    context.ack = context.service.submit(name)


@when('I submit the telecommand "{name}" with level {level}')
def step_submit_with_level(context, name, level):
    context.ack = context.service.submit(name, {"level": int(level)})


@then("the command is {outcome}")
def step_check_outcome(context, outcome):
    if outcome == "acknowledged":
        assert context.ack.accepted, f"expected ACK, got NACK: {context.ack.reason}"
    elif outcome == "rejected":
        assert not context.ack.accepted, "expected NACK, but command was accepted"
    else:
        raise ValueError(f"unknown expected outcome '{outcome}'")


@then('the acknowledgement code is "{code}"')
def step_check_code(context, code):
    assert context.ack.code == code, f"expected code {code}, got {context.ack.code}"


@then('the reason mentions "{text}"')
def step_check_reason(context, text):
    assert text in context.ack.reason, f"'{text}' not found in '{context.ack.reason}'"
