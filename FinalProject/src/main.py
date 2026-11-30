#! /usr/bin/env python3

"""Seething Sparrows: run this to play (python main.py from FinalProject/src)."""

from __future__ import annotations


from ui.game import Game

if __name__ == "__main__":  # pragma: no cover
    Game().run()  # the Game Singleton opens the window and starts on the main menu
