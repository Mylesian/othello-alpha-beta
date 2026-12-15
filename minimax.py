import math
import asyncio

WEIGHT_MATRIX = [
    [ 100, -20,  10,   5,   5,  10, -20,  100],
    [ -20, -50,  -2,  -2,  -2,  -2, -50,  -20],
    [  10,  -2,   1,   1,   1,   1,  -2,   10],
    [   5,  -2,   1,   0,   0,   1,  -2,    5],
    [   5,  -2,   1,   0,   0,   1,  -2,    5],
    [  10,  -2,   1,   1,   1,   1,  -2,   10],
    [ -20, -50,  -2,  -2,  -2,  -2, -50,  -20],
    [ 100, -20,  10,   5,   5,  10, -20,  100],
]
MAX_DEPTH = 10
MIN_DEPTH = 8
LESSEN_LOWER_BOUND = 10
LESSEN_UPPER_BOUND = 27

class Model:
    def __init__(self):
        self.depth = MAX_DEPTH
    
    async def minimax(self, game, depth, maximize, alpha=-math.inf, beta=math.inf):
        if depth == 0 or game.is_terminal():
            return self.evaluate(game), None
        
        copy = game.clone()
        valid = copy.get_valid_moves()
        
        if maximize:
            max_move = None
            
            if len(valid) == 0:
                score, _ = self.minimax(copy, depth-1, False, alpha, beta)
                if score > alpha:
                    alpha = score
            
            for move in valid:
                copy.make_move(*move)
                score, _ = self.minimax(copy, depth-1, False, alpha, beta)
                
                if score > alpha:
                    alpha = score
                    max_move = move
                if alpha >= beta:
                    break
            asyncio.wait(0)
            return alpha, max_move
        else:
            min_move = None
            
            if len(valid) == 0:
                score, _ = self.minimax(copy, depth-1, False, alpha, beta)
                if score < beta: 
                    beta = score
                    
            for move in valid:
                copy.make_move(*move)
                score, _ = self.minimax(copy, depth-1, True, alpha, beta)
                if score < beta: 
                    beta = score
                    min_move = move
                if beta <= alpha:
                    break
            asyncio.wait(0)
            return beta, min_move
        
    def evaluate(self, game):
        out = 0
        board = game.board
        
        for r in range(8):
            for c in range(8):
                out += board[r][c] * WEIGHT_MATRIX[r][c]
        
        return out
    
    def check_should_lessen(self, game):
        ct = 0
        board = game.board
        
        for r in range(8):
            for c in range(8):
                if board[r][c] != 0: ct += 1
        
        if LESSEN_LOWER_BOUND <= ct <= LESSEN_UPPER_BOUND: 
            self.depth = MIN_DEPTH
        elif self.depth != MAX_DEPTH: self.depth = MAX_DEPTH
    
    def get_move(self, game):
        self.check_should_lessen(game)
        _, move = self.minimax(game, self.depth, True if game.current_player > 0 else False)
        return move
