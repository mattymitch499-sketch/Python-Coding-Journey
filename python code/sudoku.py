"""
Sudoku Game - Phase 3: Complete Game with Puzzle Generation and Notes
Features:
- Random puzzle generation
- Note-taking mode (pencil marks)
- New game button
- Difficulty levels
"""

import tkinter as tk
from tkinter import messagebox
import random

# Constants for styling
WINDOW_SIZE = 540
CELL_SIZE = 60
GRID_SIZE = 9
SUBGRID_SIZE = 3

class SudokuGame:
    def __init__(self, root):
        """Initialize the Sudoku game window and board"""
        self.root = root
        self.root.title("Sudoku Game - Full Version!")
        
        # Create top frame for buttons
        button_frame = tk.Frame(root)
        button_frame.pack(pady=10)
        
        # New Game button
        new_game_btn = tk.Button(
            button_frame,
            text="New Game",
            command=self.new_game,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white",
            padx=20
        )
        new_game_btn.pack(side=tk.LEFT, padx=5)
        
        # Toggle notes mode button
        self.notes_mode = False
        self.notes_btn = tk.Button(
            button_frame,
            text="Notes: OFF",
            command=self.toggle_notes_mode,
            font=("Arial", 12),
            bg="#2196F3",
            fg="white",
            padx=20
        )
        self.notes_btn.pack(side=tk.LEFT, padx=5)
        
        # Create the main canvas for drawing
        self.canvas = tk.Canvas(
            root, 
            width=WINDOW_SIZE, 
            height=WINDOW_SIZE,
            bg="white"
        )
        self.canvas.pack(pady=20, padx=20)
        
        # Initialize board and notes
        self.board = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.original_board = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        
        # Notes storage: notes[row][col] is a set of numbers like {1, 3, 5}
        self.notes = [[set() for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        
        # Track which cell is currently selected
        self.selected_cell = None
        
        # Bind mouse clicks and keyboard input
        self.canvas.bind("<Button-1>", self.cell_clicked)
        self.root.bind("<Key>", self.key_pressed)
        
        # Draw the board
        self.draw_grid()
        
        # Add instructions
        instructions = tk.Label(
            root,
            text="Click cell → Type 1-9 to fill (or add note if Notes ON) → Delete to clear → 'n' to toggle notes",
            font=("Arial", 9),
            wraplength=500
        )
        instructions.pack()
        
        # Generate initial puzzle
        self.new_game()
    
    def new_game(self):
        """Generate a new random Sudoku puzzle"""
        # Clear everything
        self.board = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.notes = [[set() for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.selected_cell = None
        
        # Generate a solved board
        self.generate_solved_board()
        
        # Remove numbers to create puzzle (remove ~40-45 numbers for medium difficulty)
        self.create_puzzle(45)
        
        # Save the original puzzle
        self.original_board = [row[:] for row in self.board]
        
        # Redraw everything
        self.draw_all_numbers()
    
    def generate_solved_board(self):
        """Generate a completely solved Sudoku board"""
        # Fill diagonal 3x3 boxes first (they don't affect each other)
        for box in range(0, GRID_SIZE, SUBGRID_SIZE):
            self.fill_box(box, box)
        
        # Fill remaining cells using backtracking
        self.solve_board()
    
    def fill_box(self, row_start, col_start):
        """Fill a 3x3 box with random numbers 1-9"""
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        
        idx = 0
        for row in range(SUBGRID_SIZE):
            for col in range(SUBGRID_SIZE):
                self.board[row_start + row][col_start + col] = numbers[idx]
                idx += 1
    
    def solve_board(self):
        """Solve the board using backtracking algorithm"""
        empty = self.find_empty_cell()
        if not empty:
            return True
        
        row, col = empty
        
        # Try numbers 1-9 in random order
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        
        for num in numbers:
            if self.is_valid_move(row, col, num):
                self.board[row][col] = num
                
                if self.solve_board():
                    return True
                
                self.board[row][col] = 0
        
        return False
    
    def find_empty_cell(self):
        """Find the first empty cell (0) in the board"""
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.board[row][col] == 0:
                    return (row, col)
        return None
    
    def create_puzzle(self, num_to_remove):
        """Remove numbers from solved board to create puzzle"""
        cells = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE)]
        random.shuffle(cells)
        
        for row, col in cells[:num_to_remove]:
            self.board[row][col] = 0
    
    def toggle_notes_mode(self):
        """Toggle between normal mode and notes mode"""
        self.notes_mode = not self.notes_mode
        
        if self.notes_mode:
            self.notes_btn.config(text="Notes: ON", bg="#FF9800")
        else:
            self.notes_btn.config(text="Notes: OFF", bg="#2196F3")
    
    def draw_grid(self):
        """Draw the 9x9 grid with thicker lines for 3x3 boxes"""
        for i in range(GRID_SIZE + 1):
            line_width = 3 if i % SUBGRID_SIZE == 0 else 1
            
            self.canvas.create_line(
                0, i * CELL_SIZE,
                WINDOW_SIZE, i * CELL_SIZE,
                width=line_width
            )
            
            self.canvas.create_line(
                i * CELL_SIZE, 0,
                i * CELL_SIZE, WINDOW_SIZE,
                width=line_width
            )
    
    def draw_all_numbers(self):
        """Draw all numbers and notes on the board"""
        self.canvas.delete("number")
        self.canvas.delete("note")
        
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                self.draw_cell(row, col)
    
    def draw_cell(self, row, col):
        """Draw the number or notes for a single cell"""
        number = self.board[row][col]
        x_center = col * CELL_SIZE + CELL_SIZE // 2
        y_center = row * CELL_SIZE + CELL_SIZE // 2
        
        if number != 0:
            # Draw the main number
            is_original = self.original_board[row][col] != 0
            color = "black" if is_original else "blue"
            weight = "bold" if is_original else "normal"
            
            self.canvas.create_text(
                x_center, y_center,
                text=str(number),
                font=("Arial", 20, weight),
                fill=color,
                tags="number"
            )
        elif self.notes[row][col]:
            # Draw notes (small numbers)
            self.draw_notes(row, col)
    
    def draw_notes(self, row, col):
        """Draw small note numbers in a cell"""
        x_base = col * CELL_SIZE
        y_base = row * CELL_SIZE
        
        # Position notes in a 3x3 grid within the cell
        positions = [
            (15, 12), (30, 12), (45, 12),  # Top row: 1, 2, 3
            (15, 30), (30, 30), (45, 30),  # Middle row: 4, 5, 6
            (15, 48), (30, 48), (45, 48)   # Bottom row: 7, 8, 9
        ]
        
        for note in self.notes[row][col]:
            if 1 <= note <= 9:
                x_offset, y_offset = positions[note - 1]
                self.canvas.create_text(
                    x_base + x_offset,
                    y_base + y_offset,
                    text=str(note),
                    font=("Arial", 8),
                    fill="gray",
                    tags="note"
                )
    
    def draw_selection(self):
        """Highlight the currently selected cell"""
        self.canvas.delete("selection")
        
        if self.selected_cell:
            row, col = self.selected_cell
            x1 = col * CELL_SIZE
            y1 = row * CELL_SIZE
            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE
            
            # Different color based on mode
            color = "#FF9800" if self.notes_mode else "orange"
            
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                outline=color,
                width=3,
                tags="selection"
            )
    
    def cell_clicked(self, event):
        """Handle mouse clicks on the canvas"""
        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE
        
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            if self.original_board[row][col] == 0:
                self.selected_cell = (row, col)
                self.draw_selection()
    
    def key_pressed(self, event):
        """Handle keyboard input"""
        # Toggle notes mode with 'n' key
        if event.char == 'n' or event.char == 'N':
            self.toggle_notes_mode()
            self.draw_selection()
            return
        
        if not self.selected_cell:
            return
        
        row, col = self.selected_cell
        
        # Handle number keys (1-9)
        if event.char in "123456789":
            number = int(event.char)
            
            if self.notes_mode:
                # Add or remove note
                if number in self.notes[row][col]:
                    self.notes[row][col].remove(number)
                else:
                    self.notes[row][col].add(number)
                self.draw_all_numbers()
            else:
                # Normal mode: place number
                if self.is_valid_move(row, col, number):
                    self.board[row][col] = number
                    self.notes[row][col].clear()  # Clear notes when number placed
                    self.draw_all_numbers()
                    
                    if self.is_board_complete():
                        messagebox.showinfo("Congratulations!", "You solved the puzzle! 🎉")
                else:
                    messagebox.showwarning(
                        "Invalid Move",
                        f"Number {number} cannot be placed here!\nConflicts with row, column, or box."
                    )
        
        # Handle delete/backspace to clear cell
        elif event.keysym in ["Delete", "BackSpace"]:
            self.board[row][col] = 0
            self.notes[row][col].clear()
            self.draw_all_numbers()
    
    def is_valid_move(self, row, col, number):
        """Check if placing a number at position is valid"""
        # Check row
        for c in range(GRID_SIZE):
            if c != col and self.board[row][c] == number:
                return False
        
        # Check column
        for r in range(GRID_SIZE):
            if r != row and self.board[r][col] == number:
                return False
        
        # Check 3x3 box
        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        
        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                if (r, c) != (row, col) and self.board[r][c] == number:
                    return False
        
        return True
    
    def is_board_complete(self):
        """Check if the board is completely and correctly filled"""
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.board[row][col] == 0:
                    return False
        return True


def main():
    """Create and run the Sudoku game"""
    root = tk.Tk()
    game = SudokuGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()