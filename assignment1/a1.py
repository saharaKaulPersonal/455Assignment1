# CMPUT 455 Assignment 1 starter code
# Implement the specified commands to complete the assignment
# Full assignment specification on Canvas

import sys
import random
class CommandInterface:
    # The following is already defined and does not need modification
    # However, you may change or add to this code as you see fit, e.g. adding class variables to init

    def __init__(self):
        # Define the string to function command mapping
        self.command_dict = {
            "help" : self.help,
            "init_game" : self.init_game,
            "legal" : self.legal,
            "play" : self.play,
            "genmove" : self.genmove,
            "undo" : self.undo,
            "score" : self.score,
            "winner" : self.winner,
            "show" : self.show,
        }

    # Convert a raw string to a command and a list of arguments
    def process_command(self, string):
        string = string.lower().strip()
        command = string.split(" ")[0]
        args = [x for x in string.split(" ")[1:] if len(x) > 0]
        if command not in self.command_dict:
            print("? Uknown command.\nType 'help' to list known commands.", file=sys.stderr)
            print("= -1\n")
            return False
        try:
            return self.command_dict[command](args)
        except Exception as e:
            print("Command '" + string + "' failed with exception:", file=sys.stderr)
            print(e, file=sys.stderr)
            print("= -1\n")
            return False
        
    # Will continuously receive and execute commands
    # Commands should return True on success, and False on failure
    # Commands will automatically print '= 1' at the end of execution on success
    def main_loop(self):
        while True:
            string = input()
            if string.split(" ")[0] == "exit":
                print("= 1\n")
                return True
            if self.process_command(string):
                print("= 1\n")

    # List available commands
    def help(self, args):
        for command in self.command_dict:
            if command != "help":
                print(command)
        print("exit")
        return True

    #======================================================================================
    # End of predefined functionality. You will need to implement the following functions.
    # Arguments are given as a list of strings
    # We will only test error handling of the play command
    #======================================================================================

    def init_game(self, args):
        '''
            >> init_game <num_cols> <num_rows> <handicap> <score_cutoff>
            Initializes the game board with the dimension (<num_cols>, <num_rows>).
            Sets the handicap for the second player as <handicap>.
            Sets the winning score as <score_cutoff>.
        '''
        if len(args) != 4:
            raise Exception("Number of arguments provided are invalid")
        try:
            if (int(args[0]) >=1 and int(args[0]) <=20):
                self.width= int(args[0])
            else:
                raise Exception("Number of columns not within 1-20 range")
            if (int(args[1]) >=1 and int(args[1]) <=20):
                self.height = int(args[1])
            else:
                raise Exception("Number of rows not within 1-20 range")
            self.handicap = float(args[2])
            if float(args[3]) == 0.0:
                self.score_cutoff = float('inf')
            else:
                self.score_cutoff = float(args[3])
            
            # Initialize rest of the variables that will be used throughout the program
            self.player1_score = 0.0
            self.player2_score = self.handicap 
            self.winning_player = None #Stores player that has won the game
            self.playing_game = True #Used to check if game is still being played
            self.move_history = [] #Stores a tuple (x, y, player)
            self.board = []
            self.current_player = 1 #Stores current player
            
            # Initialize board
            for i in range(self.height):
                row = []
                for j in range(self.width):
                    row.append(0)
                self.board.append(row)
                
            # Check if handicap already wins
            if self.player2_score >= self.score_cutoff:
                self.winning_player = 2
                self.playing_game = False
        except Exception as e:
            raise Exception(f"init_game failed: {e}")
            
        return True
    def full_board(self):
        """
        Used in is_valid to check if board is full. Returns False if the board is not full, otherwise returns True.
        """
        for i in range(self.height):
            for j in range(self.width):
                if self.board[i][j] == 0:
                    return False
        return True
    def is_valid(self, x, y):
        """
        Used in multiple functions. Check if a move is allowed. Returns True if it is, otherwise returns False. 
        """
        if self.playing_game == False:
            return False 
        if self.winning_player is not None:
            return False
        if self.full_board():
            return False
        if self.board[y][x] != 0:
            return False 
        if x not in range(self.width):
            return False
        if y not in range(self.height):
            return False
        return True
    def get_line(self, x,y, direction, player):
        '''
        Written with the help of ChatGPT. Used to get a line of 1s/2s in a specific direction. 
        '''
        dx = direction[0]
        dy = direction[1]
        line = [(x,y)]
        # forward
        cx, cy = x+dx, y+dy
        while 0 <= cx < self.width and 0 <= cy < self.height and self.board[cy][cx] == player:
            line.append((cx,cy))
            cx += dx
            cy += dy
        # backward
        cx, cy = x-dx, y-dy
        while 0 <= cx < self.width and 0 <= cy < self.height and self.board[cy][cx] == player:
            line.append((cx,cy))
            cx -= dx
            cy -= dy
        return line

    def calculate_score(self, player):
        '''
        Written with the help of chatGPT. Calculates the score of the player using getline. 
        '''
        visited = set()
        total_score = 0
        directions = [(1,0), (0,1), (1,1), (1,-1)]
        
        for i in range(self.height):
            for j in range(self.width):
                if self.board[i][j] == player:
                    for direction in directions:
                        if (j,i,direction) not in visited:
                            line = self.get_line(j, i, direction, player)
                            if len(line) >= 2:
                                for cell in line:
                                    visited.add((cell[0], cell[1], direction))
                                total_score += 2**(len(line)-1)
        
        # add singletons
        for i in range(self.height):
            for j in range(self.width):
                if self.board[i][j] == player:
                    if not any((j,i,d) in visited for d in directions):
                        total_score += 1
        
        return total_score

    def check_winner(self, player):
        """
        Used to check winner/recalculate scores. Called in play. 
        """
        # Always recalculate both scores to ensure they're current
        
        player1_base = self.calculate_score(1)
        player2_base = self.calculate_score(2)
        
        self.player1_score = player1_base
        self.player2_score = player2_base + self.handicap  # Add handicap only when comparing
        
        if self.player1_score >= self.score_cutoff:
            return 1
        elif self.player2_score >= self.score_cutoff:
            return 2
        elif self.full_board():
            if self.player2_score > self.player1_score:
                return 2
            elif self.player1_score > self.player2_score:
                return 1
            else:
                return -1 
        return 0
    def legal(self, args):
        '''
            >> legal <col> <row>
            Checks if the current player can play at position (<col>, <row>) on the board.
        '''
        try:
            x = int(args[0])
            y = int(args[1])
            if self.is_valid(x, y):
                print("yes")
            else:
                print("no")
            return True
        except:
            raise Exception
    
    def play(self, args):
        '''
            >> play <col> <row>
            Places the current player's piece at position (<col>, <row>). Check if the move is legal before playing it.
        '''
        try: 
            x = int(args[0]); y = int(args[1])
            if self.is_valid(x, y):
                self.board[y][x] = self.current_player
                self.move_history.append((x, y, self.current_player))
                is_winner = self.check_winner(self.current_player)
                self.current_player = 2 if self.current_player == 1 else 1
                if is_winner != 0:
                    self.winning_player = is_winner 
                    self.playing_game = False 
                return True
            else:
                print("= -1\n")
                return False
        except:
            raise Exception
    
    def genmove(self, args):
        '''
            >> genmove
            Generates and plays a random valid move.
        '''
        if self.playing_game and self.winning_player is None and not self.full_board():
            valid_moves = []
            for i in range(self.height):
                for j in range(self.width):
                    if self.board[i][j] == 0:
                        valid_moves.append((j,i))
            move = random.choice(valid_moves)
            x = move[0]
            y = move[1]
            self.board[y][x] = self.current_player 
            self.move_history.append((x,y,self.current_player))
            is_winner = self.check_winner(self.current_player)
            if self.current_player == 1:
                self.current_player = 2
            else:
                self.current_player = 1
            if is_winner != 0:
                self.winning_player = is_winner 
                self.playing_game = False 
                
            print(x,y)
        else:
            print("resign")
        return True

    def undo(self, args):
        '''
            >> undo
            Undoes the last move. Chat helped debug. 
        '''
        if not self.move_history:
            print("= -1\n")
            return False
        
        x, y, player = self.move_history.pop()
        self.board[y][x] = 0
        
        # Set current player to the one who made the undone move
        self.current_player = player
        
        # Recalculate scores
        self.player1_score = self.calculate_score(1)
        self.player2_score = self.calculate_score(2) + self.handicap
        
        # Reset game state (game might be playable again after undo)
        self.playing_game = True
        self.winning_player = None
        
        # Check if game should still be over after undo
        if self.player2_score >= self.score_cutoff:
            self.winning_player = 2
            self.playing_game = False
        elif self.full_board():
            if self.player2_score > self.player1_score:
                self.winning_player = 2
            elif self.player1_score > self.player2_score:
                self.winning_player = 1
            else:
                self.winning_player = -1
            self.playing_game = False
        
        return True


    def score(self, args):
        '''
            >> score
            Prints the scores.
        '''
        def fmt(x): return str(int(x)) if x == int(x) else str(x)
        print(fmt(self.player1_score), fmt(self.player2_score))
        return True

    def winner(self, args):
        '''
            >> winner
            Prints the winner information.
        '''
        if self.winning_player is None or self.winning_player == -1:
            print("unknown")
        else:
            print(self.winning_player)
        return True

    def show(self, args):
        '''
            >> show
            Shows the game board.
        '''
        for i in range(self.height):
            row_string = ""
            for j in range(self.width):
                if self.board[i][j] == 0:
                    row_string = row_string +"_ "
                else:
                    row_string = row_string + str(self.board[i][j])+" " 
            print(row_string)
        return True
    
    #======================================================================================
    # End of functions requiring implementation
    #======================================================================================

if __name__ == "__main__":
    interface = CommandInterface()
    interface.main_loop()
