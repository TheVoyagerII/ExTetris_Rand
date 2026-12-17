import tkinter as tk
from Pieces import Pieces
from tkinter import messagebox

class Display(tk.Canvas):
    def __init__(self, parent, rows, cols, pitch, cell, bg):
        self.parent = parent
        self.rows = rows
        self.cols = cols
        self.pitch = pitch
        self.cell = cell
        self.bg = bg
        super().__init__(parent, width=cols*pitch, height=rows*pitch, bg=bg,highlightthickness=0, borderwidth=0)

    def draw_cell(self, row, col, color_arg="white", tag = "deletable"):
        offset = (self.pitch-self.cell)//2
        self.create_rectangle(offset+ col*self.pitch,row*self.pitch, offset+ col*self.pitch + self.cell,row*self.pitch+ self.cell, fill=color_arg, tags=tag)
    
    def draw_piece(self, ref_row, ref_col, piece, color = "white"):
        for cell in piece:
            self.draw_cell(ref_row+cell[0], ref_col+cell[1], color_arg=color)

    def draw_grid(self, rows, cols, pitch, make_rows= False):
        for i in range(1, cols):
            self.create_line(pitch*i, 0, pitch*i, rows*pitch, fill="white", dash=(25,5), width=0.25, tags="undeletable")
        if make_rows:
            for i in range(1, rows):
                self.create_line(0, pitch*i, cols*pitch, pitch*i, fill="white", dash=(25,5), width=0.25, tags="undeletable")
    
    def clear(self, tag):
        self.delete(tag)

class PieceEditor(tk.Toplevel):
    def __init__(self, parent ,pitch, cell,rows=5, cols=5 ):
        super().__init__(parent)
        self.parent = parent
        self.rows = rows
        self.cols = cols
        self.pitch = pitch
        self.cell = cell
        self.title("Create a Piece")
        self.configure(bg="gray10")
        self.resizable(False,False)
        self.cells = [[0]*cols for _ in range(rows)]

        def close(event=None):
            self.destroy()

        self.protocol("WM_DELETE_WINDOW", close)
        self.bind("<Escape>", close)
        self.transient(parent)
        self.result = None

        self.descriptor_frame = tk.Frame(self,bg="black")
        self.editing_window = Display(self.descriptor_frame, rows=rows, cols=cols, pitch=pitch, cell=cell, bg="gray8")
        self.editing_window.draw_grid(rows=rows, cols = cols, pitch=pitch, make_rows=True)
        self.right_panel = tk.Frame(self, bg="black")

        self.editing_window.bind("<Button-1>", self.on_editor_click)

        self.editor_click_comment = tk.Label(self.descriptor_frame, text="Left-Click to Select/Unselect Cell.", bg="gray5", fg="white")
        self.editor_ClearButton_hint = tk.Label(self.right_panel, text="Press Clear to Unselect all Cells.", bg="gray5", fg="white")
        self.editor_SaveButton_hint = tk.Label(self.right_panel, text="Press Save to save current selection.\nMake sure to follow the requirements at the bottom.", bg="gray5", fg="white")
        self.editor_requirements = tk.Label(self.descriptor_frame, text=f"Requirements:\n1. Select at least {Pieces.MIN_CELL_REQUIREMENT} cells.\n2. Make sure each cell is connected.\nThis means that you should be able to walk from any\n cell to any other cell along the edges or diagonals.", bg="gray20",fg="white")

        self.descriptor_frame.pack(side=tk.LEFT, fill=tk.X, padx=5,pady=5)
        self.editor_click_comment.pack(side=tk.TOP, fill=tk.X, padx= 3, pady=5)
        self.editing_window.pack(side=tk.TOP,padx=5, pady=5)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.X, padx=5,pady=5)
        self.clear_button = tk.Button(self.right_panel, text="Clear", command=self.clear_editing_window, takefocus=0)
        self.editor_ClearButton_hint.pack(side=tk.TOP, fill=tk.X, padx= 5, pady=5)
        self.clear_button.pack(side=tk.TOP, fill=tk.X, padx= 5, pady=5)
        self.save_button = tk.Button(self.right_panel, text="Save", command=self.saving_func, takefocus=0)
        self.editor_SaveButton_hint.pack(side=tk.TOP, fill=tk.X, padx= 5, pady=5)
        self.save_button.pack(side=tk.TOP, fill=tk.X, padx= 5, pady=5)
        self.editor_requirements.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)



    def show(self):
        self.wait_visibility()
        self.grab_set()
        self.focus_set()
        self.wait_window()

        return self.result

    def editor_redraw(self):
        self.editing_window.clear("deletable")
        for i in range(self.rows):
            for j in range(self.cols):
                if(self.cells[i][j]):
                    self.editing_window.draw_cell(i,j)


    def saving_func(self):
        try:
            piece = Pieces.grid_to_piece(rows=self.rows, cols = self.cols,grid=self.cells)
        except Exception as e:
            messagebox.showwarning(title="Unable to Save", message=str(e), parent=self)
        else:
            messagebox.showinfo(title ="Success!", message= "Piece Saved Successfully!",parent=self)
            Pieces.add_piece(piece)
            
    def clear_editing_window(self):
        self.cells = [[0]*self.cols for _ in range(self.rows)]
        self.editor_redraw()

    def on_editor_click(self,event):
        r,c = event.y//self.pitch, event.x//self.pitch
        if self.cells[r][c] == 1:
            self.cells[r][c] = 0
        else:
            self.cells[r][c]=1
        self.editor_redraw()


class GameWindow:
    def __init__(self, root, cols=16, rows=20, col_width = 30, cell=25):
        self.root = root
        self.cols = cols
        self.rows = rows
        self.cell = cell
        self.col_width = col_width
        self.play_area = Display(parent=root, rows=rows, cols = cols, pitch = col_width, cell = cell, bg = "black")

        self.play_area.draw_grid(rows, cols, pitch=col_width)
        self.play_area.create_line(col_width*self.cols -1 , 0, col_width*self.cols -1, rows*self.col_width,fill="white", tags="undeletable")
        
        self.game_over_dict = {"G":((0,0),(0,1),(0,2),(0,3),(0,4), (1,0),(1,4), (2,0),(2,2), (3,0),(3,3), (4,0),(4,1),(4,2),(4,3)),
                               "A":((0,1),(0,2),(0,3), (1,0),(1,4), (2,0),(2,1),(2,2),(2,3),(2,4), (3,0),(3,4), (4,0),(4,4)),
                               "M":((0,0),(0,1),(0,2),(0,3), (1,0),(1,2),(1,4), (2,0),(2,2),(2,4), (3,0),(3,4), (4,0),(4,4)),
                               "E":((0,0),(0,1),(0,2),(0,3),(0,4), (1,0), (2,0),(2,1),(2,2),(2,3), (3,0), (4,0),(4,1),(4,2),(4,3),(4,4)),
                               "O":((0,0),(0,1),(0,2),(0,3),(0,4), (1,0),(1,4), (2,0),(2,4), (3,0),(3,4), (4,0),(4,1),(4,2),(4,3),(4,4)),
                               "V":((0,0),(0,4), (1,0),(1,4), (2,0),(2,4), (3,1),(3,3), (4,2)),
                               "R":((0,0),(0,1),(0,2),(0,3),(0,4), (1,0),(1,4), (2,0),(2,1),(2,2),(2,3),(2,4), (3,0),(3,3), (4,0),(4,4))}
        
        self.moveset = (("↓/Down Arrow", "Move piece downwards"),
                        ("←/Left Arrow", "Move piece left sideways"),
                        ("→/Right Arrow", "Move piece right sideways"),
                        ("g", "Rotate Counter-Clockwise"),
                        ("h", "Rotate Clockwise"))

        self.bottom_panel = tk.Frame(root, bg="black")
        self.speed_slider = tk.Scale(self.bottom_panel, from_= 0.1, to=5.0, resolution=0.1,
                                     orient=tk.HORIZONTAL, length=self.cols*self.col_width, 
                                     label="Adjust Speed", showvalue=True, bg="black", fg="white",
                                     troughcolor="gray30", highlightthickness=0, takefocus=0, activebackground="gray50")


        self.right_panel = tk.Frame(root, bg="black")
        self.score_label = tk.Label(self.right_panel, text="Score: 0", fg="white",
                                    bg="black", font=("Arial", 16))
        self.multiplier_label = tk.Label(self.right_panel, text="Mul: 1X", fg="white",
                                    bg="black", font=("Arial", 16))
        self.diff_label = tk.Label(self.right_panel, text="Difficulty: 0", fg="white",
                                    bg="black", font=("Arial", 12))
        
        self.piece_preview_window = Display(self.right_panel, rows=5, cols=5, pitch=self.col_width//2, bg="gray10", cell=cell//2)

        self.bottom_panel.pack(side=tk.BOTTOM, fill=tk.X)
        self.speed_slider.pack(fill=tk.X, padx=5, pady=10)
        self.play_area.pack(side=tk.LEFT)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.score_label.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        self.multiplier_label.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        self.diff_label.pack(side=tk.TOP, fill=tk.X, padx=5,pady=5)
        self.piece_preview_window.pack(expand=True, padx=5, pady=5)

    def show_moves(self):
        move_window = tk.Toplevel(self.root)
        move_window.title("Moves")
        move_window.configure(bg="gray10")
        move_window.resizable(False, False)

        move_set_table = tk.Frame(move_window, bg="gray10")
        for i in range(len(self.moveset)):
            tk.Label(move_set_table, text=self.moveset[i][0], bg="gray15",fg="white").grid(row=i,column=0, padx=(0,25), sticky="w")
            tk.Label(move_set_table, text=self.moveset[i][1], bg="gray15",fg="white").grid(row=i,column=1, sticky="w")

        move_set_comment = tk.Label(move_window, text="Press Esc or Click X to exit.",
                                        fg="gray70", bg="gray15", font=("Arial", 8))
        move_set_comment.pack(side=tk.BOTTOM, padx=3, pady=3)
        move_set_table.pack(side=tk.TOP, fill=tk.X, padx=10,pady=10)

        def close(event=None):
            move_window.destroy()

        move_window.protocol("WM_DELETE_WINDOW", close)
        move_window.bind("<Escape>", close)
        move_window.transient(self.root)
        move_window.wait_visibility()
        move_window.grab_set()
        move_window.focus_set()
        move_window.wait_window()


    def make_piece_generator_window(self):
        editor = PieceEditor(parent=self.root, pitch=self.col_width, cell=self.cell)
        return editor.show()

    def make_button(self,text_par, command_par, parent=None):
        parent_req = parent if parent is not None else self.right_panel
        new_button = tk.Button(parent_req, text=text_par, command=command_par, takefocus=0)
        new_button.pack(side=tk.BOTTOM, padx=5, pady=5)
        return new_button

    def show_next(self, piece, tag="deletable"):
        window_row_span = (self.piece_preview_window.rows-1)
        window_col_span = (self.piece_preview_window.cols-1)

        piece_row_expanse = (max(x[0] for x in piece)) - (min(x[0] for x in piece))
        piece_col_expanse = (max(x[1] for x in piece)) - (min(x[1] for x in piece))

        ref_row = (window_row_span- piece_row_expanse)/2
        ref_col = (window_col_span- piece_col_expanse)/2

        self.piece_preview_window.clear(tag)
        self.piece_preview_window.draw_piece(ref_row, ref_col, piece)

    def game_over_screen(self):
        end_string = "GAMEOVER"
        gmov_list = []
        for c in end_string:
            gmov_list.append(self.game_over_dict[c])

        color_list = ["red", "green", "blue", "yellow"]
        for i in range(len(gmov_list)):
            if i < 4:
                self.play_area.draw_piece(((i%4)*5), 0, gmov_list[i], color_list[i%4])
            else:
                self.play_area.draw_piece(((i%4)*5), self.cols - 5, gmov_list[i], color_list[i%4])

    def score_display(self, n):
        self.score_label.config(text=f"Score: {n}")

    def multiplier_display(self, mul):
        self.multiplier_label.config(text=f"Mul: {mul}X")

    def difficulty_display(self, diff):
        self.diff_label.config(text=f"Difficulty: {diff}")

if __name__ == "__main__":
    root = tk.Tk()
    root.title("ExTetris")
    window = GameWindow(root)
    new_piece = Pieces.piece_maker()[0]
    window.draw_piece(0, window.cols//2, new_piece)
    root.mainloop()