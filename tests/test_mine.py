"""===== MAHADEV WRITES THIS: one test =====

Idea: raising the confidence must never give MORE boxes.
Hints:
 - Copy the way tests/test_api.py starts the API (the `api` fixture) and posts a sample image.
 - Call /detect twice with two confidence values. What must be true about the two box counts?
 - Can you also check every score against the confidence you asked for?
 - Then break it on purpose: change `>=` to `<=` in detector.py. Your test must fail. Change it back.
"""
import pytest


@pytest.mark.skip(reason="Mahadev writes this test")
def test_higher_confidence_never_gives_more_boxes():
    ...
