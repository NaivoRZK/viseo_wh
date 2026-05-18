import pytest
from viseo_wh.domain import Pin


class TestPin:
    def test_valid_pin(self):
        pin = Pin(value="1234")
        assert pin.value == "1234"

    def test_valid_six_digit_pin(self):
        pin = Pin(value="123456")
        assert pin.value == "123456"

    def test_pin_with_letters_raises_value_error(self):
        with pytest.raises(ValueError, match="uniquement des chiffres"):
            Pin(value="123a")

    def test_empty_pin_raises_value_error(self):
        with pytest.raises(ValueError, match="est vide"):
            Pin(value="")

    def test_whitespace_only_pin_raises_value_error(self):
        with pytest.raises(ValueError, match="est vide"):
            Pin(value="   ")

    def test_pin_too_short_raises_value_error(self):
        with pytest.raises(ValueError, match="au moins 4 chiffres"):
            Pin(value="123")

    def test_pin_is_immutable(self):
        pin = Pin(value="5678")
        with pytest.raises(AttributeError):
            pin.value = "9999"

    def test_pin_with_special_characters_raises_error(self):
        with pytest.raises(ValueError, match="uniquement des chiffres"):
            Pin(value="12@4")

    def test_pin_with_spaces_raises_error(self):
        with pytest.raises(ValueError, match="uniquement des chiffres"):
            Pin(value="12 34")
