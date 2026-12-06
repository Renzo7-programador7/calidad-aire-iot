import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "dashboard"))

from calidad import nivel


def test_aire_bueno():
    assert "Bueno" in nivel(10)


def test_aire_moderado():
    assert "Moderado" in nivel(40)


def test_aire_alto():
    assert "Alto" in nivel(60)


def test_aire_muy_alto():
    assert "Muy alto" in nivel(120)
