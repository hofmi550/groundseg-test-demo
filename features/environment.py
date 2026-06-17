"""behave environment hooks.

Kept intentionally light: the allure formatter is configured in ``behave.ini``,
so no per-scenario wiring is needed here. This hook just guarantees a clean
acknowledgement slot before each scenario.
"""


def before_scenario(context, scenario):
    context.ack = None
