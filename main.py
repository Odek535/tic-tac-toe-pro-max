import os
import json
import wave
import math
import struct
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner

Window.clearcolor = (0.02, 0.04, 0.03, 1)

LINES = [
    (0,1,2), (3,4,5), (6,7,8),
    (0,3,6), (1,4,7), (2,5,8),
    (0,4,8), (2,4,6)
]

THEMES = {
    "Green": (0.0, 0.75, 0.25, 1),
    "Blue": (0.1, 0.4, 0.9, 1),
    "Purple": (0.55, 0.2, 0.85, 1),
    "Orange": (0.95, 0.45, 0.05, 1)
}


class TicTacToePro(App):

    def build(self):

        self.data_file = os.path.join(
            self.user_data_dir, "scores.json"
        )

        self.load_data()
        self.create_sounds()

        self.theme = "Green"
        self.mode = "Computer"
        self.level = "Hard"

        self.board = [""] * 9
        self.turn = "X"
        self.over = False
        self.active = False

        self.root = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        self.show_home()

        return self.root

    # ---------------- DATA ----------------

    def load_data(self):

        self.data = {
            "x_wins": 0,
            "o_wins": 0,
            "draws": 0,
            "history": []
        }

        try:
            with open(self.data_file, "r") as f:
                saved = json.load(f)

            self.data.update(saved)

        except:
            pass

    def save_data(self):

        try:
            with open(self.data_file, "w") as f:
                json.dump(self.data, f)
        except:
            pass

    # ---------------- SOUND ----------------

    def create_sounds(self):

        self.sounds = {}

        frequencies = {
            "move": 500,
            "win": 850,
            "draw": 300
        }

        for name, frequency in frequencies.items():

            path = os.path.join(
                self.user_data_dir, name + ".wav"
            )

            try:
                rate = 22050
                duration = 0.16 if name == "move" else 0.35

                with wave.open(path, "wb") as wav:

                    wav.setnchannels(1)
                    wav.setsampwidth(2)
                    wav.setframerate(rate)

                    frames = []

                    for i in range(int(rate * duration)):

                        fade = max(
                            0, 1 - i / (rate * duration)
                        )

                        sample = int(
                            10000 * fade *
                            math.sin(
                                2 * math.pi * frequency * i / rate
                            )
                        )

                        frames.append(
                            struct.pack("<h", sample)
                        )

                    wav.writeframes(b"".join(frames))

                self.sounds[name] = SoundLoader.load(path)

            except:
                self.sounds[name] = None

    def sound(self, name):

        try:
            s = self.sounds.get(name)

            if s:
                s.stop()
                s.play()

        except:
            pass

    # ---------------- INTERFACE ----------------

    def clear_screen(self):

        Clock.unschedule(self.countdown)
        Clock.unschedule(self.computer_move)

        self.root.clear_widgets()

    def make_button(self, text, callback, height=55):

        b = Button(
            text=text,
            size_hint_y=None,
            height=height,
            background_normal="",
            background_color=THEMES[self.theme],
            color=(0, 0, 0, 1),
            bold=True,
            font_size=17
        )

        b.bind(on_press=callback)

        return b

    def show_home(self):

        self.clear_screen()

        self.active = False

        title = Label(
            text="[b]TIC-TAC-TOE[/b]\n[color=00FF66]PRO MAX 4.0[/color]",
            markup=True,
            font_size=29,
            size_hint_y=.23
        )

        self.root.add_widget(title)

        self.root.add_widget(Label(
            text="Choose your game settings",
            size_hint_y=.08
        ))

        self.mode_box = Spinner(
            text=self.mode,
            values=("Computer", "2 Players"),
            size_hint_y=None,
            height=50
        )

        self.level_box = Spinner(
            text=self.level,
            values=("Easy", "Medium", "Hard"),
            size_hint_y=None,
            height=50
        )

        self.theme_box = Spinner(
            text=self.theme,
            values=("Green", "Blue", "Purple", "Orange"),
            size_hint_y=None,
            height=50
        )

        self.root.add_widget(self.mode_box)
        self.root.add_widget(self.level_box)
        self.root.add_widget(self.theme_box)

        self.root.add_widget(self.make_button(
            "START GAME", self.start_game
        ))

        self.root.add_widget(self.make_button(
            "LEADERBOARD", self.show_leaderboard
        ))

        self.root.add_widget(Label(
            text=(
                f"X WINS: {self.data['x_wins']}   "
                f"O WINS: {self.data['o_wins']}\n"
                f"DRAWS: {self.data['draws']}"
            ),
            size_hint_y=.15,
            font_size=17
        ))

    # ---------------- GAME ----------------

    def start_game(self, instance):

        self.mode = self.mode_box.text
        self.level = self.level_box.text
        self.theme = self.theme_box.text

        self.board = [""] * 9
        self.turn = "X"
        self.over = False
        self.active = False

        self.clear_screen()

        self.root.add_widget(Label(
            text="[b]TIC-TAC-TOE PRO MAX[/b]",
            markup=True,
            font_size=23,
            size_hint_y=.12
        ))

        self.status = Label(
            text="GET READY!",
            font_size=24,
            size_hint_y=.12
        )

        self.root.add_widget(self.status)

        self.grid = GridLayout(
            cols=3,
            spacing=8,
            size_hint_y=.65
        )

        self.cells = []

        for i in range(9):

            b = Button(
                text="",
                font_size=55,
                bold=True,
                color=(0, 0, 0, 1),
                background_normal="",
                background_color=THEMES[self.theme]
            )

            b.bind(
                on_press=lambda btn, n=i: self.player_move(n)
            )

            self.cells.append(b)
            self.grid.add_widget(b)

        self.root.add_widget(self.grid)

        self.root.add_widget(self.make_button(
            "NEW GAME", self.restart
        ))

        self.root.add_widget(self.make_button(
            "HOME", lambda x: self.show_home()
        ))

        self.count = 3
        Clock.schedule_interval(self.countdown, 0.8)

    def countdown(self, dt):

        if self.count > 0:
            self.status.text = str(self.count)
            self.count -= 1
            return True

        self.status.text = "GO! YOUR TURN (X)"
        self.active = True

        return False

    def restart(self, instance):

        self.start_game(None)

    def player_move(self, i):

        if not self.active or self.over:
            return

        if self.board[i] != "":
            return

        if self.mode == "Computer" and self.turn == "O":
            return

        self.place(i, self.turn)

        if self.over:
            return

        if self.mode == "Computer":

            self.turn = "O"
            self.status.text = "COMPUTER THINKING..."

            Clock.schedule_once(self.computer_move, 0.4)

        else:

            self.turn = "O" if self.turn == "X" else "X"

            self.status.text = self.turn + "'S TURN"

    # ---------------- MOVEMENT ----------------

    def place(self, i, player):

        self.board[i] = player

        cell = self.cells[i]
        cell.text = player

        self.sound("move")

        cell.opacity = 0.3

        Animation(
            opacity=1,
            duration=0.25
        ).start(cell)

        if self.winner(player):
            self.finish(player)

        elif "" not in self.board:

            self.over = True
            self.active = False

            self.data["draws"] += 1
            self.data["history"].append("Draw")

            self.status.text = "IT'S A DRAW!"

            self.sound("draw")
            self.save_data()

    # ---------------- COMPUTER AI ----------------

    def computer_move(self, dt):

        if self.over:
            return

        empty = [
            i for i in range(9)
            if self.board[i] == ""
        ]

        if not empty:
            return

        if self.level == "Easy":
            move = random.choice(empty)

        elif self.level == "Medium":
            move = self.medium_move()

        else:
            move = self.best_move()

        self.place(move, "O")

        if not self.over:
            self.turn = "X"
            self.status.text = "YOUR TURN (X)"

    def medium_move(self):

        move = self.find_move("O")

        if move is None:
            move = self.find_move("X")

        if move is None:
            move = random.choice([
                i for i in range(9)
                if self.board[i] == ""
            ])

        return move

    def find_move(self, player):

        for i in range(9):

            if self.board[i] == "":

                self.board[i] = player
                result = self.winner(player)
                self.board[i] = ""

                if result:
                    return i

        return None

    def best_move(self):

        best = -100
        choice = None

        for i in range(9):

            if self.board[i] == "":

                self.board[i] = "O"

                score = self.minimax(0, False)

                self.board[i] = ""

                if score > best:
                    best = score
                    choice = i

        return choice

    def minimax(self, depth, maximizing):

        if self.winner("O"):
            return 10 - depth

        if self.winner("X"):
            return depth - 10

        if "" not in self.board:
            return 0

        if maximizing:

            best = -100

            for i in range(9):

                if self.board[i] == "":
                    self.board[i] = "O"

                    score = self.minimax(
                        depth + 1, False
                    )

                    self.board[i] = ""

                    best = max(best, score)

            return best

        best = 100

        for i in range(9):

            if self.board[i] == "":
                self.board[i] = "X"

                score = self.minimax(
                    depth + 1, True
                )

                self.board[i] = ""

                best = min(best, score)

        return best

    # ---------------- RESULTS ----------------

    def winner(self, player):

        return any(
            all(self.board[i] == player for i in line)
            for line in LINES
        )

    def finish(self, player):

        self.over = True
        self.active = False

        winning_line = next(
            line for line in LINES
            if all(self.board[i] == player for i in line)
        )

        for i in winning_line:
            self.cells[i].background_color = (
                0.4, 1, 0.4, 1
            )

        if player == "X":
            self.data["x_wins"] += 1

            if self.mode == "Computer":
                self.status.text = "YOU WIN!"
            else:
                self.status.text = "PLAYER X WINS!"

        else:
            self.data["o_wins"] += 1

            if self.mode == "Computer":
                self.status.text = "COMPUTER WINS!"
            else:
                self.status.text = "PLAYER O WINS!"

        self.data["history"].append(
            self.status.text
        )

        self.data["history"] = (
            self.data["history"][-10:]
        )

        self.sound("win")
        self.save_data()

    # ---------------- LEADERBOARD ----------------

    def show_leaderboard(self, instance):

        self.clear_screen()

        self.root.add_widget(Label(
            text="[b]LEADERBOARD[/b]",
            markup=True,
            font_size=28
        ))

        records = (
            f"PLAYER X WINS: {self.data['x_wins']}\n\n"
            f"PLAYER O WINS: {self.data['o_wins']}\n\n"
            f"DRAWS: {self.data['draws']}\n\n"
            "RECENT MATCHES\n"
        )

        for result in reversed(
            self.data["history"]
        ):
            records += "\n" + result

        self.root.add_widget(Label(
            text=records,
            font_size=18
        ))

        self.root.add_widget(self.make_button(
            "BACK HOME",
            lambda x: self.show_home()
        ))


if __name__ == "__main__":
    TicTacToePro().run()
