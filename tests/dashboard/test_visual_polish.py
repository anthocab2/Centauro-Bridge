"""Presentation-only contract: motion must not interfere with reduced-motion users."""

from centauro_atlas_bridge.dashboard.appearance import STYLES


def test_enter_transition_is_short_and_accessible():
    assert "@keyframes cb-enter" in STYLES
    assert "340ms" in STYLES
    assert "prefers-reduced-motion: reduce" in STYLES
    assert "animation: none" in STYLES
    assert ":focus-visible" in STYLES


def test_styles_do_not_claim_connection_status():
    assert "0.0.0.0/0" not in STYLES
    assert "TLS" not in STYLES
