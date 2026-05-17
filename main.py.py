import tkinter as tk
from tkinter import messagebox
import chess

PIECE_SYMBOLS = {
    chess.PAWN: ('♙', '♟'),
    chess.KNIGHT: ('♘', '♞'),
    chess.BISHOP: ('♗', '♝'),
    chess.ROOK: ('♖', '♜'),
    chess.QUEEN: ('♕', '♛'),
    chess.KING: ('♔', '♚'),
}

def evaluate(board):
    piece_values = {
        chess.PAWN: 1,
        chess.KNIGHT: 3,
        chess.BISHOP: 3,
        chess.ROOK: 5,
        chess.QUEEN: 9
    }
    
    score = 0
    for piece_type in piece_values:
        score += len(board.pieces(piece_type, chess.WHITE)) * piece_values[piece_type]
        score -= len(board.pieces(piece_type, chess.BLACK)) * piece_values[piece_type]
    
    return score

def order_moves(board):
    moves = list(board.legal_moves)
    captures_and_checks = []
    quiet_moves = []
    
    for move in moves:
        if board.is_capture(move):
            captures_and_checks.append(move)
        else:
            board.push(move)
            if board.is_check():
                captures_and_checks.insert(0, move)  # Checks first
            else:
                quiet_moves.append(move)
            board.pop()
    
    return captures_and_checks + quiet_moves

def minimax(board, depth, alpha, beta, is_maximizing):
    if depth == 0 or board.is_game_over():
        return evaluate(board)
    moves = order_moves(board)
    
    if is_maximizing: 
        max_eval = float('-inf')
        for move in moves:
            board.push(move)
            eval_score = minimax(board, depth - 1, alpha, beta, False)
            board.pop()
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval
    else:  
        min_eval = float('inf') 
        for move in moves:
            board.push(move)
            eval_score = minimax(board, depth - 1, alpha, beta, True)
            board.pop()
            min_eval = min(min_eval, eval_score)
            beta = min(beta, eval_score)
            if beta <= alpha:
                break
        return min_eval

def get_best_move(board, depth):
    best_move = None
    best_value = float('-inf') if board.turn else float('inf')
    
    is_maximizing = board.turn
    
    try:
        for move in board.legal_moves:
            board.push(move)
            value = minimax(board, depth - 1, float('-inf'), float('inf'), not is_maximizing)
            board.pop()
            
            if board.turn:  
                if value > best_value:
                    best_value = value
                    best_move = move
            else:  # Black's turn - minimize
                if value < best_value:
                    best_value = value
                    best_move = move
    except:
        pass  
    if best_move is None:
        legal_moves = list(board.legal_moves)
        if legal_moves:
            best_move = legal_moves[0]
    
    return best_move
class ChessGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Chess Game vs AI")
        self.root.configure(bg='#2d2d2d')
        
        self.board = chess.Board()
        self.square_size = 60
        self.board_size = 8 * self.square_size
        self.ai_depth = 5  
        self.ai_thinking = False         
        self.canvas = tk.Canvas(
            root, 
            width=self.board_size, 
            height=self.board_size,
            bg='#2d2d2d',
            highlightthickness=0
        )
        self.canvas.pack(pady=10, padx=10)
        self.canvas.bind('<Button-1>', self.on_square_click)
        self.info_frame = tk.Frame(root, bg='#2d2d2d')
        self.info_frame.pack(fill=tk.BOTH, padx=10, pady=10)        
        self.info_label = tk.Label(
            self.info_frame, 
            text="White to move (you)", 
            bg='#2d2d2d', 
            fg='white',
            font=('Arial', 12)
        )
        self.info_label.pack()
        
        self.score_label = tk.Label(
            self.info_frame, 
            text="Score: 0", 
            bg='#2d2d2d', 
            fg='white',
            font=('Arial', 10)
        )
        self.score_label.pack()
        button_frame = tk.Frame(root, bg='#2d2d2d')
        button_frame.pack(pady=5)
        tk.Button(button_frame, text="New Game", command=self.new_game, bg='#444', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Undo", command=self.undo_move, bg='#444', fg='white').pack(side=tk.LEFT, padx=5)
        self.selected_square = None
        self.legal_moves_for_selected = []
        
        self.draw_board()
    
    def draw_board(self):
        """Draw the chess board and pieces"""
        self.canvas.delete('all')
        for row in range(8):
            for col in range(8):
                x1 = col * self.square_size
                y1 = row * self.square_size
                x2 = x1 + self.square_size
                y2 = y1 + self.square_size
                color = '#f0d9b5' if (row + col) % 2 == 0 else '#b58863'
                if self.selected_square is not None:
                    if chess.square(col, 7 - row) == self.selected_square:
                        color = '#baca44'
                if chess.square(col, 7 - row) in self.legal_moves_for_selected:
                    color = '#a9d3c7'
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline=color
                )
                if col == 0:
                    self.canvas.create_text(
                        x1 + 5, y1 + 5,
                        text=str(8 - row),
                        font=('Arial', 8),
                        fill='gray'
                    )
                if row == 7:
                    self.canvas.create_text(
                        x2 - 10, y2 - 10,
                        text=chr(97 + col),
                        font=('Arial', 8),
                        fill='gray'
                    )
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece is not None:
                col = chess.square_file(square)
                row = 7 - chess.square_rank(square)
                
                x = col * self.square_size + self.square_size // 2
                y = row * self.square_size + self.square_size // 2
                
                symbol = PIECE_SYMBOLS[piece.piece_type][0 if piece.color else 1]
                color = 'white' if piece.color else 'black'
                
                self.canvas.create_text(
                    x, y,
                    text=symbol,
                    font=('Arial', 40),
                    fill=color
                )
        if self.ai_thinking:
            self.info_label.config(text="Black AI is thinking...")
        else:
            turn = "White (you)" if self.board.turn else "Black AI"
            self.info_label.config(text=f"{turn} to move")
        
        self.score_label.config(text=f"Score: {evaluate(self.board)}")
        if self.board.is_checkmate():
            winner = "Black AI" if self.board.turn else "You (White)"
            messagebox.showinfo("Game Over", f"Checkmate! {winner} wins!")
        elif self.board.is_stalemate():
            messagebox.showinfo("Game Over", "Stalemate!")
        elif self.board.is_check():
            turn = "White (you)" if self.board.turn else "Black AI"
            self.info_label.config(text=f"{turn} to move - CHECK!")
    
    
    def on_square_click(self, event):
        if self.ai_thinking:
            return
        
        col = event.x // self.square_size
        row = event.y // self.square_size
        
        if col < 0 or col >= 8 or row < 0 or row >= 8:
            return
    
        if not self.board.turn:
            return
        
        square = chess.square(col, 7 - row)
        piece = self.board.piece_at(square)
        
    
        if piece and piece.color == self.board.turn:
            self.selected_square = square
            self.legal_moves_for_selected = [
                move.to_square for move in self.board.legal_moves
                if move.from_square == square
            ]
     
        elif self.selected_square is not None and square in self.legal_moves_for_selected:
            move = chess.Move(self.selected_square, square)
            self.board.push(move)
            self.selected_square = None
            self.legal_moves_for_selected = []
            if self.board.is_game_over():
                self.draw_board()
                return
            self.ai_thinking = True
            self.draw_board()
            self.root.after(500, self.make_ai_move)
            return
        else:
            self.selected_square = None
            self.legal_moves_for_selected = []
        
        self.draw_board()
    
    def make_ai_move(self):
  
        if self.board.is_game_over():
            self.ai_thinking = False
            self.draw_board()
            return
        
 
        ai_move = get_best_move(self.board, self.ai_depth)
        
    
        if ai_move is None:
            legal_moves = list(self.board.legal_moves)
            if legal_moves:
                ai_move = legal_moves[0]
        if ai_move:
            self.board.push(ai_move)
        
        self.ai_thinking = False
        self.selected_square = None
        self.legal_moves_for_selected = []
        self.draw_board()
    
    def new_game(self):
        self.board = chess.Board()
        self.selected_square = None
        self.legal_moves_for_selected = []
        self.ai_thinking = False
        self.draw_board()
    
    def undo_move(self):
        if self.board.move_stack and not self.ai_thinking:
            self.board.pop()
            if self.board.move_stack:
                self.board.pop()
            self.selected_square = None
            self.legal_moves_for_selected = []
            self.draw_board()

if __name__ == '__main__':
    root = tk.Tk()
    gui = ChessGUI(root)
    root.mainloop()