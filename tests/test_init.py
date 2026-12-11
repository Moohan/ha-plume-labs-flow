"""Tests for the Plume Labs Flow 2 integration."""

from custom_components.plume_flow_bt.const import DOMAIN


async def test_domain_const():
    """Test that the domain constant is correct."""
    assert DOMAIN == "plume_flow_bt"
