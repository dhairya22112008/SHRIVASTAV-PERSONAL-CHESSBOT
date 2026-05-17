import chess
import random

board = chess.Board()
boards_moves = []
move_count = [sum(boards_moves)]
print(board)
# comp = str(board._is_safe)
# print(len(comp))
# print(comp)

def evaluate(board):
    """Evaluate board position - positive is better for white"""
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

def minimax(board, depth, alpha, beta, is_maximizing):
    """
    Minimax algorithm with alpha-beta pruning
    Maximizing player = White (maximizes score)
    Minimizing player = Black (minimizes score)
    """
    # Terminal conditions
    if depth == 0 or board.is_game_over():
        return evaluate(board)
    
    if is_maximizing:  # White's turn (maximizing)
        max_eval = float('-inf')
        for move in board.legal_moves:
            board.push(move)
            eval_score = minimax(board, depth - 1, alpha, beta, False)
            board.pop()
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break  # Beta cutoff
        return max_eval
    else:  # Black's turn (minimizing)
        min_eval = float('inf')
        for move in board.legal_moves:
            board.push(move)
            eval_score = minimax(board, depth - 1, alpha, beta, True)
            board.pop()
            min_eval = min(min_eval, eval_score)
            beta = min(beta, eval_score)
            if beta <= alpha:
                break  # Alpha cutoff
        return min_eval

def get_best_move(board, depth):
    """Get the best move using minimax algorithm"""
    best_move = None
    best_value = float('-inf') if board.turn else float('inf')
    
    is_maximizing = board.turn  # White maximizes, Black minimizes
    
    for move in board.legal_moves:
        board.push(move)
        value = minimax(board, depth - 1, float('-inf'), float('inf'), not is_maximizing)
        board.pop()
        
        if board.turn:  # White's turn - maximize
            if value > best_value:
                best_value = value
                best_move = move
        else:  # Black's turn - minimize
            if value < best_value:
                best_value = value
                best_move = move
    
    return best_move

def capture(x):
    if board.is_capture(x):
        x_str = str(x)
        x_sqr_from = x_str[:2]
        x_sqr_to = x_str[2:]
        print(f"The piece on {x_sqr_to} is captured by the piece on {x_sqr_from}")
def amove():
    """Handle one round: white player move + black AI move"""
    # WHITE PLAYER MOVE
    while True: 
        try:
            c = chess.Move.from_uci(input("Enter your move (white): "))
            
            if c in board.legal_moves:
                c_str = str(c)
                c_sqr_from = c_str[:2]
                c_sqr_to = c_str[2:]
                if board.is_capture(c):
                    board.push(c) 
                    print(board)      
                    capture(c)
                    break
                else:
                    board.push(c)
                    print(board)
                    print(f"The piece is moved from {c_sqr_from} to {c_sqr_to}")
                    break
            else:
                print("Invalid move. Please enter a legal move.")
        except ValueError:
            print("Invalid UCI format. Please enter a move like 'e2e4'.")
    
    # Check if game is over after white's move
    if board.is_game_over():
        return
    
    # BLACK AI MOVE (using minimax)
    print("\nBlack AI is thinking...")
    ai_move = get_best_move(board, depth=3)  # depth=3 for balance between speed and strength
    
    if ai_move:
        q_str = str(ai_move)
        q_sqr_from = q_str[:2]
        q_sqr_to = q_str[2:]
        
        if board.is_capture(ai_move):
            board.push(ai_move)
            print(board)
            capture(ai_move)
        else:
            board.push(ai_move)
            print(board)
            print(f"Black moves: {q_sqr_from} to {q_sqr_to}")
        
        boards_moves.append(0.5)

while True:
    if board.is_game_over():
        print("\n" + "="*40)
        if board.is_checkmate():
            print("CHECKMATE!")
            if board.turn:
                print("White is checkmated. Black wins!")
            else:
                print("Black is checkmated. White wins!")
        elif board.is_stalemate():
            print("STALEMATE - Draw!")
        elif board.is_insufficient_material():
            print("INSUFFICIENT MATERIAL - Draw!")
        print("="*40)
        break
    
    amove()
    move_count.append(sum(boards_moves))
    print("Current score:", evaluate(board))
    print()
