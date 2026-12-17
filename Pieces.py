import random as rn
from collections import deque
from tkinter import messagebox

class Pieces:
    MIN_CELL_REQUIREMENT = 3
    base_tetrominos = ( # First index is row, second is col
        (((0,0),
        (1,0),
        (1,1),
        (1,2)),3), # L
        (((0,2),
        (1,0),
        (1,1),
        (1,2)),3), # Mirrored L
        (((0,0),
        (0,1),
        (1,1),
        (1,2)),3), # Z
        (((0,1),
        (0,2),
        (1,0),
        (1,1)),3), # Z Mirrored
        (((0,0),
        (0,1),
        (0,2),
        (0,3)),4), # Bar or I
        (((0,1),
        (1,0),
        (1,1),
        (1,2)),3), # T
        (((0,0),
        (0,1),
        (1,0),
        (1,1)),2) # Square
    )

    deterministic_pieces = list(base_tetrominos)

    @staticmethod
    def _piece_position_normalizer(piece):
        piece_row_expanse = (max(x[0] for x in piece)) - (min(x[0] for x in piece))
        piece_col_expanse = (max(x[1] for x in piece)) - (min(x[1] for x in piece))

        size = max(piece_row_expanse,piece_col_expanse)+1
        k = min(X[0] for X in piece)
        if(k > 0):
            for i in range(len(piece)):
                piece[i] = (piece[i][0]-k, piece[i][1])
        l = min(X[1] for X in piece)
        if(l > 0):
            for i in range(len(piece)):
                piece[i] = (piece[i][0], piece[i][1]-l)

        return (tuple(piece),size)

    @staticmethod
    def _random_piece_generator():
        options = (-1,0,1)
        root = (rn.randint(0,3), rn.randint(0,3))
        nuclei = {root}
        while(len(nuclei) < 6): # Funnily enough, there always exists a possibility that this will never end
            seed = rn.choice(tuple(nuclei))
            dr = seed[0] + rn.choice(options)
            dc = seed[1] + rn.choice(options)
            neighbour = (dr, dc)
            if(neighbour in nuclei or not 0 <= neighbour[0] <= 3 or not 0 <= neighbour[1] <= 3):
                continue
            nuclei.add(neighbour)
        crafted_piece = list(nuclei)
        return Pieces._piece_position_normalizer(crafted_piece)
    
    @staticmethod
    def element_selector(rows,cols,grid):
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == 1:
                        return (r,c)

    @staticmethod
    def add_piece(piece):
        if piece is not None:
            Pieces.deterministic_pieces.append(piece)

    @staticmethod
    def is_connected(cell_count,rows,cols,grid,offset = (-1,0,1)):
        visited = [[0]*cols for _ in range(rows)]
        can_r, can_c = Pieces.element_selector(rows,cols,grid)

        q = deque()
        connecteds = 1
        visited[can_r][can_c] = 1
        q.append((can_r, can_c))
        while q:
            cr,cc =q.popleft()
            for i_offset in offset:
                for j_offset in offset:
                    if i_offset == j_offset == 0:
                        continue
                    nr = cr+i_offset
                    nc = cc+j_offset
                    if nr < 0 or nr >= rows or nc < 0 or nc >= cols or grid[nr][nc] == 0 or visited[nr][nc]:
                        continue
                    connecteds+=1
                    visited[nr][nc] = 1
                    q.append((nr,nc))
        return connecteds == cell_count

    @staticmethod
    def grid_to_piece(rows,cols,grid):
        no_of_cells = sum(row.count(1) for row in grid)
        if no_of_cells < Pieces.MIN_CELL_REQUIREMENT:
            raise ValueError(f"Please select {Pieces.MIN_CELL_REQUIREMENT} or more cells. Currently selected :{no_of_cells}")
        if not Pieces.is_connected(no_of_cells, rows, cols, grid):
            raise ValueError("Disconnected cells found. Please make sure that each cell is connected to another by side or diagonal.")
        entries = []
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 1:
                    entries.append((r,c))
        return Pieces._piece_position_normalizer(entries)

    @staticmethod
    def piece_maker(diff=0):
        choice = rn.randint(0,9)
        if(choice < diff):
            return Pieces._random_piece_generator()
        else: 
            return rn.choice(Pieces.deterministic_pieces)