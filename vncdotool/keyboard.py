"""Keyboard layouts: the key, and the modifiers, that type a keysym.

A QEMU Extended Key Event carries an XT keycode, and QEMU passes that
keycode to the guest without looking at the keysym, so the client has to
know which physical key produces a character on the guest's layout and
whether Shift must be held for it.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from .keys import Key


@dataclass(frozen=True)
class Stroke:
    """An XT keycode, encoded as rfbproto's QEMU Extended Key Event wants it:
    a 0xe0-prefixed scancode has the high bit of its second byte set."""

    keycode: int
    shift: bool = False


SHIFT = Stroke(0x2A)


@dataclass(frozen=True)
class Layout:
    name: str
    strokes: Mapping[int, Stroke]

    def stroke(self, keysym: int) -> Stroke | None:
        return self.strokes.get(keysym)


def _en_us() -> Mapping[int, Stroke]:
    strokes: dict[int, Stroke] = {}

    def row(keycode: int, plain: str, shifted: str) -> None:
        for offset, (low, high) in enumerate(zip(plain, shifted)):
            strokes[ord(low)] = Stroke(keycode + offset)
            strokes[ord(high)] = Stroke(keycode + offset, shift=True)

    row(0x02, "1234567890-=", "!@#$%^&*()_+")
    row(0x10, "qwertyuiop[]", "QWERTYUIOP{}")
    row(0x1E, "asdfghjkl;'`", 'ASDFGHJKL:"~')
    row(0x2B, "\\zxcvbnm,./", "|ZXCVBNM<>?")
    strokes[ord(" ")] = Stroke(0x39)

    for keysym, keycode in (
        (Key.Escape, 0x01),
        (Key.BackSpace, 0x0E),
        (Key.Tab, 0x0F),
        (Key.Return, 0x1C),
        (Key.ControlLeft, 0x1D),
        (Key.ShiftLeft, 0x2A),
        (Key.ShiftRight, 0x36),
        (Key.AltLeft, 0x38),
        (Key.Caps_Lock, 0x3A),
        (Key.F1, 0x3B),
        (Key.F2, 0x3C),
        (Key.F3, 0x3D),
        (Key.F4, 0x3E),
        (Key.F5, 0x3F),
        (Key.F6, 0x40),
        (Key.F7, 0x41),
        (Key.F8, 0x42),
        (Key.F9, 0x43),
        (Key.F10, 0x44),
        (Key.Num_Lock, 0x45),
        (Key.Scroll_Lock, 0x46),
        (Key.KP_7, 0x47),
        (Key.KP_8, 0x48),
        (Key.KP_9, 0x49),
        (Key.KP_4, 0x4B),
        (Key.KP_5, 0x4C),
        (Key.KP_6, 0x4D),
        (Key.KP_1, 0x4F),
        (Key.KP_2, 0x50),
        (Key.KP_3, 0x51),
        (Key.KP_0, 0x52),
        # rfbproto: Print/SysRq SHOULD be sent as 0x54, Pause/Break MUST be
        # sent as 0xc6, whatever modifiers are held.
        (Key.Sys_Req, 0x54),
        (Key.F11, 0x57),
        (Key.F12, 0x58),
        (Key.KP_Enter, 0x9C),
        (Key.ControlRight, 0x9D),
        (Key.AltRight, 0xB8),
        (Key.Pause, 0xC6),
        (Key.Home, 0xC7),
        (Key.Up, 0xC8),
        (Key.PageUp, 0xC9),
        (Key.Left, 0xCB),
        (Key.Right, 0xCD),
        (Key.End, 0xCF),
        (Key.Down, 0xD0),
        (Key.PageDown, 0xD1),
        (Key.Insert, 0xD2),
        (Key.Delete, 0xD3),
        (Key.Super_L, 0xDB),
        (Key.Super_R, 0xDC),
    ):
        strokes[keysym] = Stroke(keycode)
    return MappingProxyType(strokes)


EN_US = Layout("en-us", _en_us())

LAYOUTS: Mapping[str, Layout] = MappingProxyType({EN_US.name: EN_US})
