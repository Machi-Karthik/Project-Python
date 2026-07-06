"""Tic Tac Toe — a Kivy app packaged for Android with Buildozer.

Modes: single player vs AI (easy / medium / unbeatable) or two players on
one device. Run on desktop with `python main.py` (requires `pip install kivy`).
"""

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import ListProperty, NumericProperty, StringProperty
from kivy.uix.button import Button
from kivy.uix.screenmanager import FadeTransition, Screen, ScreenManager
from kivy.utils import get_color_from_hex as hex_color

import game_logic

# Palette
BG = "#0F172A"          # page background (dark slate)
BOARD = "#1E293B"       # board / card surface
CELL = "#334155"        # empty cell
CELL_WIN = "#14532D"    # winning cell highlight
X_COLOR = "#38BDF8"     # sky blue
O_COLOR = "#FB923C"     # orange
TEXT = "#E2E8F0"
ACCENT = "#0EA5E9"

Window.clearcolor = hex_color(BG)

KV = """
<FlatButton@Button>:
    bg_color: 0.055, 0.647, 0.914, 1
    background_normal: ""
    background_down: ""
    background_color: 0, 0, 0, 0
    color: 1, 1, 1, 1
    font_size: "20sp"
    bold: True
    canvas.before:
        Color:
            rgba: self.bg_color if not self.state == "down" else [c * 0.8 for c in self.bg_color[:3]] + [self.bg_color[3]]
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(14)]

<MenuScreen>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(28)
        spacing: dp(16)
        Widget:
            size_hint_y: 0.12
        Label:
            text: "Tic Tac Toe"
            font_size: "44sp"
            bold: True
            color: app.text_color
            size_hint_y: None
            height: dp(70)
        Label:
            text: "Choose a game mode"
            font_size: "17sp"
            color: app.text_color[:3] + [0.6]
            size_hint_y: None
            height: dp(30)
        Widget:
            size_hint_y: 0.06
        FlatButton:
            bg_color: app.accent_color
            text: "1 Player  ·  Easy"
            size_hint_y: None
            height: dp(60)
            on_release: root.start_game("easy")
        FlatButton:
            bg_color: app.accent_color
            text: "1 Player  ·  Medium"
            size_hint_y: None
            height: dp(60)
            on_release: root.start_game("medium")
        FlatButton:
            bg_color: app.accent_color
            text: "1 Player  ·  Unbeatable"
            size_hint_y: None
            height: dp(60)
            on_release: root.start_game("hard")
        FlatButton:
            bg_color: app.o_color_rgba
            text: "2 Players"
            size_hint_y: None
            height: dp(60)
            on_release: root.start_game("2p")
        Widget:

<GameScreen>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(16)
        spacing: dp(12)
        BoxLayout:
            size_hint_y: None
            height: dp(48)
            FlatButton:
                bg_color: app.board_color
                text: "<  Menu"
                font_size: "16sp"
                size_hint_x: None
                width: dp(100)
                on_release: root.go_menu()
            Widget:
            Label:
                text: root.mode_label
                font_size: "15sp"
                color: app.text_color[:3] + [0.6]
                size_hint_x: None
                width: dp(160)
                halign: "right"
                text_size: self.size
                valign: "middle"
        BoxLayout:
            size_hint_y: None
            height: dp(64)
            spacing: dp(10)
            Label:
                text: "X\\n" + str(root.score_x)
                font_size: "18sp"
                bold: True
                color: app.x_color_rgba
                halign: "center"
            Label:
                text: "Draws\\n" + str(root.score_draw)
                font_size: "18sp"
                color: app.text_color[:3] + [0.7]
                halign: "center"
            Label:
                text: "O\\n" + str(root.score_o)
                font_size: "18sp"
                bold: True
                color: app.o_color_rgba
                halign: "center"
        Label:
            id: status
            text: root.status_text
            font_size: "22sp"
            bold: True
            color: app.text_color
            size_hint_y: None
            height: dp(44)
        AnchorLayout:
            GridLayout:
                id: board_grid
                cols: 3
                spacing: dp(10)
                size_hint: None, None
                width: min(self.parent.width, self.parent.height, dp(420))
                height: self.width
                canvas.before:
                    Color:
                        rgba: app.board_color
                    RoundedRectangle:
                        pos: self.x - dp(10), self.y - dp(10)
                        size: self.width + dp(20), self.height + dp(20)
                        radius: [dp(18)]
        FlatButton:
            bg_color: app.accent_color
            text: "New Round"
            size_hint_y: None
            height: dp(56)
            on_release: root.new_round()
"""


class CellButton(Button):
    index = NumericProperty(0)
    bg_rgba = ListProperty(hex_color(CELL))

    def __init__(self, **kwargs):
        super().__init__(
            background_normal="",
            background_down="",
            background_color=(0, 0, 0, 0),
            font_size="52sp",
            bold=True,
            **kwargs,
        )
        with self.canvas.before:
            from kivy.graphics import Color, RoundedRectangle

            self._color = Color(rgba=self.bg_rgba)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[12])
        self.bind(pos=self._sync_rect, size=self._sync_rect, bg_rgba=self._sync_color)

    def _sync_rect(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def _sync_color(self, *_):
        self._color.rgba = self.bg_rgba


class MenuScreen(Screen):
    def start_game(self, mode):
        game = self.manager.get_screen("game")
        game.setup(mode)
        self.manager.current = "game"


class GameScreen(Screen):
    status_text = StringProperty("")
    mode_label = StringProperty("")
    score_x = NumericProperty(0)
    score_o = NumericProperty(0)
    score_draw = NumericProperty(0)

    def __init__(self, **kwargs):
        # set before super().__init__ — it dispatches on_kv_post, which
        # populates self.cells
        self.mode = "hard"
        self.board = game_logic.new_board()
        self.current = "X"
        self.game_over = False
        self.cells = []
        self._ai_event = None
        super().__init__(**kwargs)

    def on_kv_post(self, *_):
        grid = self.ids.board_grid
        for i in range(9):
            cell = CellButton(index=i)
            cell.bind(on_release=self.on_cell)
            grid.add_widget(cell)
            self.cells.append(cell)

    def setup(self, mode):
        self.mode = mode
        labels = {
            "easy": "vs AI · Easy",
            "medium": "vs AI · Medium",
            "hard": "vs AI · Unbeatable",
            "2p": "2 Players",
        }
        self.mode_label = labels[mode]
        self.score_x = self.score_o = self.score_draw = 0
        self.new_round(first="X")

    def new_round(self, *_, first=None):
        if self._ai_event is not None:
            self._ai_event.cancel()
            self._ai_event = None
        self.board = game_logic.new_board()
        # Alternate who starts each round; X starts the first one.
        if first is None:
            first = "O" if self.current == "X" else "X"
        self.current = first
        self.game_over = False
        for cell in self.cells:
            cell.text = ""
            cell.bg_rgba = hex_color(CELL)
        self._update_status()
        if self.mode != "2p" and self.current == "O":
            self._schedule_ai()

    def go_menu(self):
        if self._ai_event is not None:
            self._ai_event.cancel()
            self._ai_event = None
        self.manager.current = "menu"

    def on_cell(self, cell):
        if self.game_over or self.board[cell.index]:
            return
        if self.mode != "2p" and self.current == "O":
            return  # AI's turn — ignore taps
        self._place(cell.index)
        if not self.game_over and self.mode != "2p":
            self._schedule_ai()

    def _schedule_ai(self):
        self._ai_event = Clock.schedule_once(self._ai_play, 0.45)

    def _ai_play(self, *_):
        self._ai_event = None
        if self.game_over:
            return
        move = game_logic.ai_move(self.board, "O", self.mode)
        if move is not None:
            self._place(move)

    def _place(self, index):
        mark = self.current
        self.board[index] = mark
        cell = self.cells[index]
        cell.text = mark
        cell.color = hex_color(X_COLOR if mark == "X" else O_COLOR)
        result, line = game_logic.winner(self.board)
        if result is None:
            self.current = "O" if mark == "X" else "X"
            self._update_status()
            return
        self.game_over = True
        if result == "draw":
            self.score_draw += 1
            self.status_text = "It's a draw!"
        else:
            if result == "X":
                self.score_x += 1
            else:
                self.score_o += 1
            for i in line:
                self.cells[i].bg_rgba = hex_color(CELL_WIN)
            if self.mode == "2p":
                self.status_text = f"{result} wins!"
            else:
                self.status_text = "You win!" if result == "X" else "AI wins!"

    def _update_status(self):
        if self.mode == "2p":
            self.status_text = f"{self.current}'s turn"
        else:
            self.status_text = "Your turn (X)" if self.current == "X" else "AI is thinking…"


class TicTacToeApp(App):
    title = "Tic Tac Toe"
    text_color = ListProperty(hex_color(TEXT))
    accent_color = ListProperty(hex_color(ACCENT))
    board_color = ListProperty(hex_color(BOARD))
    x_color_rgba = ListProperty(hex_color(X_COLOR))
    o_color_rgba = ListProperty(hex_color(O_COLOR))

    def build(self):
        Builder.load_string(KV)
        sm = ScreenManager(transition=FadeTransition(duration=0.15))
        sm.add_widget(MenuScreen(name="menu"))
        sm.add_widget(GameScreen(name="game"))
        Window.bind(on_keyboard=self._on_keyboard)
        self._sm = sm
        return sm

    def _on_keyboard(self, _window, key, *_args):
        # Android back button (27 = ESC on desktop for parity)
        if key in (27, 1001):
            if self._sm.current == "game":
                self._sm.get_screen("game").go_menu()
                return True
        return False


if __name__ == "__main__":
    TicTacToeApp().run()
