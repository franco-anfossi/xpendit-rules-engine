"""Exchange rate provision.

Defines the ``RateProvider`` Protocol (the seam between pure logic and I/O) and a
``MockRateProvider`` used by Part 1 tests. The real Open Exchange Rates client (Part 2)
will implement the same Protocol; the mock stays as the test double.

TODO(part-1): implement RateProvider Protocol + MockRateProvider.
"""
