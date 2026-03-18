import itertools
from datetime import timedelta

from pyparsing import (Word, ZeroOrMore, alphanums, Or, nums, WordEnd, Combine, Literal)

period_type_map = {
    'nanoseconds': ['ns', 'nano', 'nanos', 'nanosecond', 'nanoseconds'],
    'microseconds': ['us', 'micro', 'micros', 'microsecond', 'microseconds'],
    'milliseconds': ['ms', 'milli', 'millis', 'millisecond', 'milliseconds'],
    'seconds': ['s', 'second', 'seconds'],
    'minutes': ['m', 'minute', 'minutes'],
    'hours': ['h', 'hour', 'hours'],
    'weeks': ['w', 'week', 'weeks'],
    'days': ['d', 'day', 'days'],
}

optional_period_type_map = {
    'months': ['mo', 'month', 'months'],  # 'm' from hocon spec removed. conflicts with minutes syntax.
    'years': ['y', 'year', 'years']
}

try:
    from dateutil.relativedelta import relativedelta as period_impl

    if period_impl is not None:
        period_type_map.update(optional_period_type_map)
except ImportError:
    period_impl = timedelta


def convert_period(tokens):
    period_value = int(tokens.value)
    period_identifier = tokens.unit

    period_unit = next((single_unit for single_unit, values
                        in period_type_map.items()
                        if period_identifier in values))

    return period(period_value, period_unit)


def period(period_value, period_unit):
    if period_unit == 'nanoseconds':
        period_unit = 'microseconds'
        period_value = int(period_value / 1000)

    arguments = dict(zip((period_unit,), (period_value,)))

    if period_unit == 'milliseconds':
        return timedelta(**arguments)

    return period_impl(**arguments)


def get_period_expr():
    """TODO: Implement this function"""
    # Collect all unit strings from both maps
    all_units = []
    for units in period_type_map.values():
        all_units.extend(units)
    for units in optional_period_type_map.values():
        all_units.extend(units)
    
    # Create the parser expression
    # Format: <number><unit> or <number> <unit>
    # The number is an integer, followed by the unit string
    
    # Match a number (integer)
    number_expr = Word(nums)
    
    # Match any of the unit strings (case-insensitive via parseAction or by using different approach)
    # We need to match whole words only to avoid partial matches
    unit_expr = Or([Literal(u) for u in all_units])
    
    # Combine number and unit, with results named 'value' and 'unit'
    # Using Combine to make it a single token, but we need to preserve the parts
    # Actually, let's use a different approach - use a results class or set_results_name
    
    # Create expression that matches number followed by unit
    # and set results names
    period_expr = number_expr.setResultsName('value') + unit_expr.setResultsName('unit')
    
    # Add parse action to convert to integer
    period_expr.setParseAction(lambda tokens: tokens)
    
    return period_expr


def parse_period(content):
    return get_period_expr().parseString(content, parseAll=True)[0]
