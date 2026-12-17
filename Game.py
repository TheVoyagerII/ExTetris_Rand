import copy
import math
from Pieces import Pieces
BASE_GAME_TICK_DELAY = 1000

class Game:
    def __init__(self, root, window):
        self.root = root
        self.window = window
        self.root.bind("<Key>", self.on_key)
        self.game_over = False
        self.paused = False
        self.tickID = None
        self.on_state_change = None
        self.game_diff = 0 # 0 is all base-tetrominos, 10 is all custom-hexominos
        self.tick_delay = BASE_GAME_TICK_DELAY

        self.next_piece = None
        self.next_size = None

        self.new_game()

    def state_change_check_func(self):
        if self.on_state_change != None:
            self.on_state_change()

    @staticmethod
    def speed_to_delay(speed):
        return round(BASE_GAME_TICK_DELAY/speed)

    def set_speed(self, speed):
        delay = Game.speed_to_delay(float(speed))
        self.tick_delay = delay
        if not self.paused and not self.game_over:
            if(self.tickID != None):
                self.root.after_cancel(self.tickID)
            self.tickID=self.root.after(self.tick_delay,self.tick)
        

    def new_game(self):
        if(self.tickID != None):
            self.root.after_cancel(self.tickID)
        self.game_diff = 0
        self.next_piece, self.next_size = Pieces.piece_maker(self.game_diff)
        self.piece_promotor()
        self.ref_row = 0
        self.ref_col = self.window.play_area.cols//2 - self.piece_size//2
        self.memory = [[0]*self.window.play_area.cols for _ in range(self.window.play_area.rows)]
        self.game_over = False
        self.paused = False
        self.score = 0
        self.rows_busted_in_a_row = 0
        self.multiplier = 100

        self.window.score_display(0)
        self.window.multiplier_display(1)
        self.window.difficulty_display(0)
        self.window.play_area.clear("deletable")
        self.window.play_area.clear("temporary")
        self.window.piece_preview_window.clear("temporary")

        self.tickID=self.root.after(self.tick_delay,self.tick)
        self.state_change_check_func()

    def pause(self):
        if self.game_over or self.paused:
            return
        self.root.after_cancel(self.tickID)
        self.paused = True
        self.state_change_check_func()

    def play(self):
        if self.game_over or not self.paused:
            return
        self.paused = False
        self.tickID = self.root.after(self.tick_delay,self.tick)
        self.state_change_check_func()

    def is_Legal(self, piece):
        for cell in piece:
            if(cell[0] < 0 or cell[0] >=self.window.play_area.rows or cell[1] >= self.window.play_area.cols or cell[1] < 0 or self.memory[cell[0]][cell[1]]):
                return False
        return True

    def ref_to_abs(self, d_r, d_c):
        nr = self.ref_row + d_r
        nc = self.ref_col + d_c
        return (nr,nc)

    def try_move(self, d_row, d_col):
        nr,nc = self.ref_to_abs(d_row, d_col)
        new_piece = []
        for coord in self.piece:
            new_piece.append((coord[0] + nr, coord[1]+nc))
        if(self.is_Legal(new_piece)):
            self.ref_row = nr
            self.ref_col = nc
            self.redraw()
            return True
        return False

    def rotate_cw(self):
        new_piece = []
        for i in range(len(self.piece)):
            new_piece.append((self.piece[i][1], self.piece_size-1- self.piece[i][0]))
        absolute_loc = []
        for cell in new_piece:
            absolute_loc.append(self.ref_to_abs(cell[0],cell[1]))
        if(self.is_Legal(absolute_loc)):
            self.piece = copy.deepcopy(tuple(new_piece))
            self.redraw()

    def rotate_ccw(self):
        new_piece = []
        for i in range(len(self.piece)):
            new_piece.append((self.piece_size -1 -self.piece[i][1], self.piece[i][0]))
        absolute_loc = []
        for cell in new_piece:
            absolute_loc.append(self.ref_to_abs(cell[0],cell[1]))
        if(self.is_Legal(absolute_loc)):
            self.piece = copy.deepcopy(tuple(new_piece))
            self.redraw()
        

    def on_key(self, event):
        if not self.game_over and not self.paused:
            match event.keysym:
                case "Right":
                    self.try_move(0,1)
                case "Left":
                    self.try_move(0,-1)
                case "Down":
                    self.try_move(1,0)
                case "g":
                    self.rotate_ccw()
                case "h":
                    self.rotate_cw()
                case _:
                    pass

    def tick(self):
        if(not self.try_move(1,0)): # Bottom hit, lock the piece
            for cell in self.piece:
                self.memory[self.ref_row+cell[0]][self.ref_col+cell[1]] = 1
            self.piece_promotor()
            self.ref_col = self.window.play_area.cols//2 - self.piece_size//2
            self.ref_row = 0
            if(self.row_buster()):
                self.rows_busted_in_a_row+=1
            else:
                self.rows_busted_in_a_row=0
                self.multiplier = 100
                self.window.multiplier_display(self.multiplier//100)
            if self.rows_busted_in_a_row >= 3:
                self.multiplier = 100*(self.rows_busted_in_a_row-1)
                self.window.multiplier_display(self.multiplier//100)
            self.game_diff = math.floor(math.sqrt(self.score/1000))
            self.game_diff = min(self.game_diff, 10)
            self.window.difficulty_display(self.game_diff)
            absolute_loc = []
            for cell in self.piece:
                absolute_loc.append(self.ref_to_abs(cell[0],cell[1]))
            if(not self.is_Legal(absolute_loc)):
                self.game_over = True
                self.window.game_over_screen()
                self.state_change_check_func()
                return
            self.redraw()
        self.tickID = self.root.after(self.tick_delay,self.tick)

    def redraw(self):
        self.window.play_area.clear("deletable")
        self.window.play_area.draw_piece(self.ref_row, self.ref_col, self.piece)
        for i in range(self.window.play_area.rows):
            for j in range(self.window.play_area.cols):
                if(self.memory[i][j]):
                    self.window.play_area.draw_cell(i,j)

    def row_buster(self):
        row_count = 0
        for i in range(self.window.play_area.rows-1, -1, -1):
            if(min(self.memory[i]) == 1): #should check if all items are 1
                row_count+=1
                for j in range(self.window.play_area.cols):
                    self.memory[i][j] = 0
            else:
                self.memory[i+row_count] = copy.deepcopy(self.memory[i])
        for i in range(0, row_count, 1):
            self.memory[i] = copy.deepcopy([0]* self.window.play_area.cols)
        self.score_updater(row_count, self.multiplier)
        if row_count > 0:
            return True
        else:
            return False

    def score_updater(self, count, multiplier):
        if count > 0:
            self.score += ((count * (count+1))//2) * multiplier
            self.window.score_display(self.score)

    def piece_promotor(self):
        self.piece, self.piece_size = self.next_piece, self.next_size
        self.next_piece, self.next_size = Pieces.piece_maker(self.game_diff)
        self.window.show_next(self.next_piece)