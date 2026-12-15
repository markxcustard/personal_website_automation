"""Hero banner."""

import pytest

from page_objects.home_page import HomePage

# The article lives inside each item, so "an API Testing Specialist" is
# possible. With "I'm a" fixed in the markup it read "I'm a API ...".
EXPECTED_ROLES = [
    "an SDET",
    "a QA & Automation Lead",
    "a Test Automation Engineer",
    "an API Testing Specialist",
    "a Full-Stack Engineer",
]


@pytest.mark.smoke
def test_hero_heading(site):
    site.go_to_section("hero")
    assert site.hero_heading() == "Mark Custard"


def test_hero_cycles_through_every_role(site):
    assert site.hero_typed_items() == EXPECTED_ROLES


def test_typed_element_renders_a_role(site):
    """Typed.js clears and retypes the span continuously, so assert that it is
    rendering one of the roles rather than equal to any single one."""
    site.go_to_section("hero")
    typed = site.reveal_one(HomePage.HERO_TYPED)
    site.wait_until(
        lambda: len(site.text_of(typed)) > 0,
        message="Typed.js never rendered a role into the hero",
    )
    assert site.text_of(typed) in " ".join(EXPECTED_ROLES)


def test_every_role_is_correctly_articled(site):
    """Each item supplies its own article, so a vowel-initial role reads
    "an" rather than "a"."""
    for role in site.hero_typed_items():
        assert role.startswith("a ") or role.startswith("an "), role
    assert "an API Testing Specialist" in site.hero_typed_items()


def test_the_rendered_line_has_no_double_space(site):
    """Regression guard: main.js split the items on ',' without trimming, so
    every role after the first rendered as "I'm a  Test Automation Engineer"
    with two spaces, and the accent underline began on the space."""
    site.go_to_section("hero")
    site.reveal_one(HomePage.HERO_TYPED)

    captured = {}

    def a_complete_role_is_showing():
        snapshot = site.hero_snapshot()
        if snapshot["role"] in EXPECTED_ROLES:
            captured.update(snapshot)
            return True
        return False

    site.wait_until(
        a_complete_role_is_showing,
        timeout=30,
        message="Typed.js never settled on a complete role",
    )

    assert "  " not in captured["line"], repr(captured["line"])
    assert captured["line"].startswith(f"I'm {captured['role']}")


def test_the_hero_types_forward_through_the_ampersand(home):
    """Regression guard for two defects that made the hero look broken.

    The markup left the first role sitting in the span as a no-JS fallback, so
    Typed.js treated it as already typed and backspaced the whole phrase before
    anything was typed — a visitor saw the text deleting itself on arrival.

    Then, in its default ``contentType: 'html'`` mode, Typed.js reads '&' as
    the start of an HTML entity and skips to the next ';'. "a QA & Automation
    Lead" has no ';', so everything after "a QA " arrived in a single frame
    rather than being typed.

    So this asserts the span is seen part-way through the first role at
    several distinct lengths *beyond* the ampersand.
    """
    # Whichever role carries the ampersand — it sits second in the rotation so
    # the sample window reaches it without waiting out the whole cycle.
    role = next((r for r in EXPECTED_ROLES if "&" in r), None)
    assert role, "this guard depends on one role containing '&'"
    stalled_at = role.index("&")

    seen = home.sample_typed_text(seconds=16.0)

    partials = [
        text
        for text in seen
        if role.startswith(text) and stalled_at < len(text) < len(role)
    ]
    assert len(partials) >= 3, (
        f"expected {role!r} to be typed past the '&' in steps; saw {seen}"
    )
