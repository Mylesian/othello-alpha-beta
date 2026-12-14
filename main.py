import time
import pygame
import minimax
import asyncio

BOARD_SIZE = 8
CELL_SIZE = 80
GRID_SIZE = BOARD_SIZE*CELL_SIZE
WHITE = 1
BLACK = -1
BGCOL = (190,60,0)

DIRECTIONS = [(-1, -1), (-1, 0), (-1, 1),
              (0, -1),           (0, 1),
              (1, -1),  (1, 0),  (1, 1)]

class Reversi:
    def __init__(self):
        self.board = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        for r in range(3,5):
            for c in range(3,5):
                if (r+c)%2==0: self.board[r][c] = BLACK
                else: self.board[r][c] = WHITE
        
        self.current_player = BLACK
        
    def get_valid_moves(self):
        out = []
        
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] == 0 and len(self.flips(r, c)) > 0:
                    out.append((r, c))
        
        return out

    def flips(self, r, c):
        out = []
        
        for dr, dc in DIRECTIONS:
            nowr = r + dr
            nowc = c + dc
            dir_out = []
            
            while 0 <= nowr < BOARD_SIZE and 0 <= nowc < BOARD_SIZE:
                if self.board[nowr][nowc] == 0:
                    break
                if self.board[nowr][nowc] != self.current_player:
                    dir_out.append((nowr, nowc))
                    
                    nowr += dr
                    nowc += dc
                    continue
                    
                for pos in dir_out:
                    out.append(pos)
                break
        
        return out
                
    def make_move(self, r, c):
        self.board[r][c] = self.current_player
        for r, c in self.flips(r, c):
            self.board[r][c] *= -1
        
        self.current_player *= -1
    
    def check_winner(self):
        score = 0
        
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                score += self.board[r][c]

        if score < 0: return BLACK
        if score > 0: return WHITE
        return None
    
    def evaluate(self):
        score_w = 0
        score_b = 0
                
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] == WHITE:
                    score_w += 1
                elif self.board[r][c] == BLACK:
                    score_b += 1

        return score_w, score_b
    
    def is_terminal(self):
        current_cannot_move = len(self.get_valid_moves()) == 0
        self.current_player *= -1
        other_cannot_move = len(self.get_valid_moves()) == 0
        self.current_player *= -1
        
        return current_cannot_move and other_cannot_move
    
    def clone(self):
        new_model = Reversi()
        new_model.board = [row[:] for row in self.board]
        new_model.current_player = self.current_player
        return new_model

class App:
    def __init__(self, p_white=None, p_black=None):
        pygame.init()
        self.screen = pygame.display.set_mode((GRID_SIZE, GRID_SIZE))
        self.game = Reversi()
        self.players = {WHITE: p_white, BLACK: p_black}
        
    def draw_board(self):
        self.screen.fill(BGCOL)
        
        for i in range(1,8):
            pygame.draw.line(self.screen, (0,0,0), (i*CELL_SIZE, 0), (i*CELL_SIZE, GRID_SIZE))
            pygame.draw.line(self.screen, (0,0,0), (0, i*CELL_SIZE), (GRID_SIZE, i*CELL_SIZE))
        
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                mark = self.game.board[r][c]
                center = (c*CELL_SIZE + CELL_SIZE//2, r*CELL_SIZE + CELL_SIZE//2)
                
                if mark == WHITE:
                    pygame.draw.circle(self.screen, (255, 255, 255), center, CELL_SIZE//2)
                elif mark == BLACK:
                    pygame.draw.circle(self.screen, (0,0,0), center, CELL_SIZE//2)
    
    async def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                
            self.draw_board()
            pygame.display.flip()
            
            player = self.players[self.game.current_player]
            if player is not None and len(self.game.get_valid_moves()) > 0:
                start_time = time.perf_counter()
                self.game.make_move(*player.get_move(self.game))
                elapsed_sec = (time.perf_counter() - start_time)
                
                self.draw_board()
                pygame.display.flip()
                
                score_w, score_b = self.game.evaluate()
                print(f'score: {score_b + score_w}, time: {elapsed_sec}')
                pygame.display.set_caption(f'Score: {score_w} White, {score_b} Black | Elapsed time: {elapsed_sec} sec')
            
            if len(self.game.get_valid_moves()) == 0: self.game.current_player *= -1
            
            pygame.time.wait(500)
            asyncio.wait(0)

app = App(minimax.Model(), minimax.Model())

asyncio.run(app.run())
