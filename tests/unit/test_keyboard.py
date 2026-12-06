from unittest import TestCase

from vncdotool.client import VNCDoToolClient
from vncdotool.keyboard import EN_US, LAYOUTS
from vncdotool.keys import KEYMAP, Key


class TestEnUs(TestCase):

    def test_is_listed_by_name(self) -> None:
        assert LAYOUTS['en-us'] is EN_US

    def test_every_printable_ascii_character_has_a_key(self) -> None:
        for code in range(0x20, 0x7F):
            with self.subTest(char=chr(code)):
                assert EN_US.stroke(code) is not None

    def test_exactly_capitals_and_force_caps_symbols_need_shift(self) -> None:
        """force-caps' list is the shifted symbols of a US keyboard."""
        shifted = {chr(code) for code in range(0x20, 0x7F) if EN_US.stroke(code).shift}
        expected = set(VNCDoToolClient.SPECIAL_KEYS_US) | {chr(c) for c in range(ord('A'), ord('Z') + 1)}
        assert shifted == expected

    def test_a_shifted_character_shares_its_key_with_the_unshifted_one(self) -> None:
        for low, high in zip("1234567890-=[];'`\\,./", "!@#$%^&*()_+{}:\"~|<>?"):
            with self.subTest(pair=low + high):
                assert EN_US.stroke(ord(low)).keycode == EN_US.stroke(ord(high)).keycode

    def test_no_two_unshifted_keysyms_share_a_key(self) -> None:
        seen: dict[int, int] = {}
        for keysym, stroke in EN_US.strokes.items():
            if stroke.shift:
                continue
            with self.subTest(keysym=hex(keysym)):
                assert stroke.keycode not in seen, hex(seen.get(stroke.keycode, 0))
                seen[stroke.keycode] = keysym

    def test_rfbproto_examples(self) -> None:
        assert EN_US.stroke(ord('a')).keycode == 0x1E
        assert EN_US.stroke(Key.Right).keycode == 0xCD
        assert EN_US.stroke(Key.Sys_Req).keycode == 0x54
        assert EN_US.stroke(Key.Pause).keycode == 0xC6

    def test_named_keys_without_a_pc_key_are_left_to_plain_keyevents(self) -> None:
        unmapped = {name for name, keysym in KEYMAP.items() if EN_US.stroke(keysym) is None}
        assert unmapped == {
            'f13', 'f14', 'f15', 'f16', 'f17', 'f18', 'f19', 'f20',
            'lmeta', 'meta', 'rmeta', 'lhyper', 'hyper', 'rhyper',
        }
