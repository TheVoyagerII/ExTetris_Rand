import tkinter as tk
from tkinter import messagebox
from GameWindow import GameWindow
from Game import Game
from Pieces import Pieces

def main():
    root = tk.Tk()
    root.title("ExTetris")
    window = GameWindow(root)
    game = Game(root, window)   # binds keys and schedules the first tick itself

    def play_toggler():
        if game.paused:
            game.play()
        else:
            game.pause()

    def game_restarter():
        was_paused = game.paused
        if not game.paused:
            game.pause()
        if not game.game_over:
            choice = messagebox.askyesno(title="New Game confirmation",message="Start a new game? This will erase current game's data.",default="no")
            if choice:
                game.new_game()
            elif not was_paused:
                game.play()
            else:
                game.pause()
        else:
            game.new_game()

    def button_refresher():
        if game.paused:
            toggle_button.config(text="Play")
        else:
            toggle_button.config(text="Pause")

    def speed_changer(value):
        game.set_speed(value)

    def move_set_displayer():
        was_paused = game.paused
        if not game.paused:
            game.pause()
        window.show_moves()
        if not was_paused:
            game.play()

    def piece_creator_func():
        was_paused = game.paused
        if not game.paused:
            game.pause()
        piece = window.make_piece_generator_window()
        if not was_paused:
            game.play()

    restart_button = window.make_button("New Game", game_restarter)
    toggle_button = window.make_button("Pause", play_toggler)
    window.speed_slider.config(command=speed_changer)
    move_button = window.make_button("Move Set",move_set_displayer)
    create_piece_button = window.make_button("Create Piece", piece_creator_func)
    window.speed_slider.set(1)


    game.on_state_change = button_refresher
    button_refresher()

    root.mainloop()

if __name__ == "__main__":
    main()