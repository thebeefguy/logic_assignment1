"""
Sokoban Solver using SAself.T (Boilerplate)
--------------------------------------
Instructions:
- Implement encoding of Sokoban into Cself.NF.
- Use PySAself.T to solve the Cself.NF and extract moves.
- Ensure constraints for player movement, box pushes, and goal conditions.

Grid Encoding:
- 'P' = Player
- 'B' = Box
- 'G' = Goal
- '#' = Wall
- '.' = Empty space
"""

from pysat.formula import CNF
from pysat.solvers import Solver

# Directions for movement
DIRS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
dirr = ['U', 'D', 'L', 'R']
dire = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class SokobanEncoder:
    def __init__(self, grid, T):
        """
        Initialize encoder with self.grid and time limit.

        Args:
            self.grid (list[list[str]]): Sokoban grid.
            self.T (int): self.Max number of steps allowed.
        """
        self.grid = grid
        self.T = T
        self.N = len(self.grid)
        self.M = len(self.grid[0])

        self.goals = []
        self.boxes = []
        self.player_start = None

        # self.TODO: Parse self.grid to fill self.goals, self.boxes, self.player_start
        self._parse_grid()

        self.num_boxes = len(self.boxes)
        self.cnf = CNF()
        self.player_map={}  # (x, y, t) -> variable_id
        self.box_map={}     # (box_id, x, y, t) -> variable_id
        self.move_map={}    # (x, y, direction, t) -> variable_id
        self.push_map={}    # (x, y, direction, t) -> variable_id
        
        self.counter=1  # Counter for assigning unique variable IDs

    def _parse_grid(self):
        """Parse self.grid to find player, boxes, and goals."""
        # self.TODO: Implement parsing logic
        for i in range(self.N):
            for j in range(self.M):
                if self.grid[i][j] == 'P':
                    self.player_start = (i, j)
                elif self.grid[i][j] == 'B':
                    self.boxes.append((i, j))
                elif self.grid[i][j] == 'G':
                    self.goals.append((i, j))
 

    # ---------------- Variable Encoding ----------------
    '''
    Map idea implemented similar to the encodeAtom function from this github:
    https://github.com/mhsarz/Sokoban-Solver/blob/main/Sokoban_Final.ipynb
    '''
    def var_player(self, x, y, t):
        """
        Variable ID for player at (x, y) at time t.
        """
        key=(x,y,t)
        if key not in self.player_map:
            self.player_map[key]=self.counter
            self.counter+=1
        return self.player_map[key]

    def var_box(self, b, x, y, t):
        """
        Variable ID for box b at (x, y) at time t.
        """
        key=(b,x,y,t)
        if key not in self.box_map:
            self.box_map[key]=self.counter
            self.counter+=1
        return self.box_map[key]
    
    '''
    Extra move and push variable idea implemented from this:
    https://github.com/mcifra/sokoban/blob/master/src/SokobanSolver.py
    '''
    def encode_move(self, x, y, d, t):
        """
        Variable ID for move action from (x, y) in direction i at time t.
        """
        key=(x,y,d,t)
        if key not in self.move_map:
            self.move_map[key] = self.counter
            self.counter += 1
        return self.move_map[key]

    def encode_push(self, x, y, d, t):
        """
        Variable ID for push action from (x, y) in direction i at time t.
        """
        key=(x,y,d,t)
        if key not in self.push_map:
            self.push_map[key]=self.counter
            self.counter+=1
        return self.push_map[key]

    def in_bounds(self, x, y):
        return 0 <=x< self.N and 0<=y< self.M

    def is_wall(self, x, y):
        if not self.in_bounds(x, y):
            return True
        return self.grid[x][y]=='#'


    # ---------------- Encoding Logic ----------------
    def encode(self):
        """
        Build Cself.NF constraints for Sokoban:
        - Initial state
        - Valid moves (player + box pushes)
        - self.Non-overlapping boxes
        - Goal condition at final timestep
        """
        cnf=[]
        #Initial conditions
        cnf.append([self.var_player(self.player_start[0], self.player_start[1], 0)])
        for i in range(len(self.boxes)):
            cnf.append([self.var_box(i, self.boxes[i][0], self.boxes[i][1], 0)])

        #End initial conditions

        for t in range(self.T):
            # Check player stuff
            clause = []
            for x in range(self.N):
                for y in range(self.M):
                    if not self.is_wall(x, y):
                        clause.append(self.var_player(x,y,t))
                        for b in range(self.num_boxes):
                            # player and box can't be in same cell
                            cnf.append([-self.var_player(x,y,t), -self.var_box(b,x,y,t)])
            cnf.append(clause)  # player exists somewhere

            #player doesnt exist in multiple cells
            player_positions=[]
            for x in range(self.N):
                for y in range(self.M):
                    if not self.is_wall(x,y):
                        player_positions.append(self.var_player(x,y,t))
            for i in range(len(player_positions)):
                for j in range(i+1, len(player_positions)):
                    cnf.append([-player_positions[i],-player_positions[j]])

            #This code is wrong because it assumes distinct x1 AND y1, when it should really be distinct (x1,y1) pairs
            '''
            for x in range(self.N):
                for y in range(self.M):
                    for x1 in range(x+1,self.N):
                        for y1 in range(y+1,self.M):
                            cnf.append(-self.var_player(x,y,t), -self.var_player(x1,y1,t))
            '''
            #End of player things

            #Check box stuff
            for b in range(self.num_boxes):
                box_positions=[]
                for x in range(self.N):
                    for y in range(self.M):
                        if not self.is_wall(x, y):
                            #box exists somewhere
                            box_positions.append(self.var_box(b,x,y,t))
                cnf.append(box_positions)  # Box must exist somewhere
                for i in range(len(box_positions)):
                    for j in range(i+1, len(box_positions)):
                        cnf.append([-box_positions[i],-box_positions[j]])  # only one box

            # different boxes can't be in same cell
            # the same wrong logic was used here as well except I just deleted instead of commenting it out
            for x in range(self.N):
                for y in range(self.M):
                    if not self.is_wall(x, y):
                        for b1 in range(self.num_boxes):
                            for b2 in range(b1+1, self.num_boxes):
                                #different indices, same place
                                cnf.append([-self.var_box(b1,x,y,t), -self.var_box(b2,x,y,t)])
            #End of box things

            #Check move/push
            actions=[]
            for x in range(self.N):
                for y in range(self.M):
                    for d in range(4):
                        actions.append(self.encode_push(x,y,d,t))
                        actions.append(self.encode_move(x,y,d,t))

            for i in range(len(actions)):
                for j in range(i+1, len(actions)):
                    #at most one action every time
                    cnf.append([-actions[i],-actions[j]])
            '''
            for x in range(self.N):
                for y in range(self.M):
                    for x1 in range(x+1,self.N):
                        for y1 in range(y+1,self.M):
                            #atmost one
                            cnf.append([-encode_push(x,y,i,t), -encode_push(x1,y1,i,t)])
                            cnf.append([-encode_move(x,y,i,t), -encode_push(x1,y1,i,t)])
                            cnf.append([-encode_push(x,y,i,t), -encode_move(x1,y1,i,t)])
                            cnf.append([-encode_move(x,y,i,t), -encode_push(x1,y1,i,t)])
            '''
            
            for x in range(self.N):
                for y in range(self.M):
                    for d in range(4):

                        #Valid self.Move Conditions
                        dx, dy = dire[d]
                        new_x, new_y = x + dx, y + dy

                        if not self.in_bounds(new_x,new_y) or self.is_wall(new_x,new_y):
                            cnf.append([-self.encode_move(x,y,d,t)])
                        else:
                            #move starts from player pos
                            cnf.append([-self.encode_move(x,y,d,t), self.var_player(x,y,t)])
                            #move doesnt collide box
                            for b in range(self.num_boxes):
                                cnf.append([-self.encode_move(x,y,d,t), -self.var_box(b,new_x,new_y, t)])

                            #if player moves,
                            cnf.append([-self.encode_move(x,y,d,t), self.var_player(x+dire[d][0],y+dire[d][1],t+1)])


                        #Valid Push Conditions
                        push_x, push_y = x + 2 * dx, y + 2 * dy
                        if not self.in_bounds(new_x,new_y) or self.is_wall(new_x,new_y) or not self.in_bounds(push_x,push_y) or self.is_wall(push_x,push_y):
                            cnf.append([-self.encode_push(x,y,d,t)])
                        else:
                            #push starts from player pos
                            cnf.append([-self.encode_push(x,y,d,t), self.var_player(x,y,t)])
                            #pushes into box
                            clause = [-self.encode_push(x,y,d,t)] + [self.var_box(b,new_x,new_y,t) for b in range(self.num_boxes)]
                            cnf.append(clause)

                            #must push into empty space
                            for b in range(self.num_boxes):
                                cnf.append([-self.encode_push(x,y,d,t), -self.var_box(b,push_x,push_y,t)])

                            # move player
                            cnf.append([-self.encode_push(x,y,d,t), self.var_player(x+dire[d][0],y+dire[d][1],t+1)])
                            for b in range(self.num_boxes):
                                # If push and b at start then move b
                                cnf.append([-self.encode_push(x,y,d,t), -self.var_box(b,new_x,new_y,t), self.var_box(b,push_x,push_y,t+1)])
                                # move b out of start
                                #This is the thing we missed remember
                                cnf.append([-self.encode_push(x,y,d,t), -self.var_box(b,new_x,new_y,t), -self.var_box(b,new_x,new_y,t+1)])

        #End of everything checked in T

        #Stuff checked for T-1, do not move
        for t in range(self.T - 1):
            # No action done - Player 
            for x in range(self.N):
                for y in range(self.M):
                    if not self.is_wall(x,y):
                        actions=[]
                        for d in range(4):
                            actions.append(self.encode_move(x,y,d,t))
                            actions.append(self.encode_push(x,y,d,t))
                        # If player here and no action from here, stay here
                        clause = [-self.var_player(x,y,t)] + actions + [self.var_player(x,y,t+1)]
                        cnf.append(clause)
            
            # No action done - Box 
            for b in range(self.num_boxes):
                for x in range(self.N):
                    for y in range(self.M):
                        if self.is_wall(x,y):
                            continue
                        # Find pushes that would move this box from this position
                        pushes_away = []
                        for d in range(4):
                            dx, dy = dire[d]
                            push_from_x, push_from_y = x - dx, y - dy
                            if self.in_bounds(push_from_x,push_from_y):
                                pushes_away.append(self.encode_push(push_from_x,push_from_y,d,t))
                        
                        # If box here and no push away, stay here
                        clause = [-self.var_box(b,x,y,t)] + pushes_away + [self.var_box(b,x,y,t+1)]
                        cnf.append(clause)

        for b in range(self.num_boxes):
            box_on_goal_clause = []
            for goal in self.goals:
                box_on_goal_clause.append(self.var_box(b,goal[0],goal[1],self.T - 1))
            cnf.append(box_on_goal_clause)
        return cnf


        # self.TODO: Add constraints for:
        # 1. Initial conditions
        # 2. Player movement
        # 3. Box movement (push rules)
        # 4. self.Non-overlap constraints
        # 5. Goal conditions
        # 6. Other conditions


def decode(model, encoder):
    """
    Decode SAT model into list of moves ('U', 'D', 'L', 'R').

    Args:
        model (list[int]): Satisfying assignment from SAT solver.
        encoder (SokobanEncoder): Encoder object with grid info.

    Returns:
        list[str]: Sequence of moves.
    """
    N, M, T = encoder.N, encoder.M, encoder.T
    moves = []
    
    for i in model:
        if (i>0):
            for t in range(encoder.T - 1):  
                found = False
                for (x,y,d,time), encoded_value in encoder.move_map.items():
                    if time == t and encoded_value == i:
                        moves.append(dirr[d])
                        found = True
                        break
                
                # If no move found, check push variables
                if not found:
                    for (x,y,d,time), encoded_value in encoder.push_map.items():
                        if time == t and encoded_value == i:
                            moves.append(dirr[d])
                            break
    
    return moves

    # self.TODO: self.Map player positions at each timestep to movement directions


def solve_sokoban(grid, T):
    """
    DO self.NOself.T self.MODIFY THIS FUNCTION.

    Solve Sokoban using SAself.T encoding.

    Args:
        self.grid (list[list[str]]): Sokoban grid.
        self.T (int): self.Max number of steps allowed.

    Returns:
        list[str] or "unsat": self.Move sequence or unsatisfiable.
    """
    encoder = SokobanEncoder(grid, T)
    cnf = encoder.encode()

    with Solver(name='g3') as solver:
        solver.append_formula(cnf)
        if not solver.solve():
            return -1

        model = solver.get_model()
        if not model:
            return -1

        return decode(model, encoder)