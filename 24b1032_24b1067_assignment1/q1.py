"""
sudoku_solver.py

Implement the function `solve_sudoku(grid: List[List[int]]) -> List[List[int]]` using a SAT solver from PySAT.
"""

from pysat.formula import CNF
from pysat.solvers import Solver
from typing import List

def var(row, column, number):
    return row*100+column*10+number

def solve_sudoku(grid: List[List[int]]) -> List[List[int]]:
    """Solves a Sudoku puzzle using a SAT solver. Input is a 2D grid with 0s for blanks."""
    cnf = CNF()
    for r in range(9):
        for c in range(9):
            d = grid[r][c]
            if d != 0:
                cnf.append([var(r+1, c+1, d)])

    for i in range(1,10):#this is for row    for i in range(1,10):#this is for rows
        for k in range(1,10): #this is for numbers
            rowCheckingClause=[]
            columnCheckingClause=[]
            for j in range(1,10): #this is for columns
                rowCheckingClause.append(var(i,j,k))
                columnCheckingClause.append(var(j,i,k))
            cnf.append(rowCheckingClause)
            cnf.append(columnCheckingClause)

        for j in range(1,10): #this is for columns
            clause=[]
            for k in range(1,10): #this is for numbers
                clause.append(var(i, j, k))
            cnf.append(clause)
            for n1 in range(1,10): #this is for no cell contains 2 or more numbers
                for n2 in range(n1+1,10): #this is for no cell contains 2 or more numbers
                    cnf.append([-var(i,j,n1), -var(i,j,n2)])

    for k in range(1,10): #this is for numbers
        for a in range(0, 7, 3):
            for b in range(0, 7, 3):
                boxCheckingClause=[]
                for i in range(1+a,4+a):#this is for rows
                    for j in range(1+b,4+b): #this is for columns
                        boxCheckingClause.append(var(i,j,k))
                '''
                for i in range(len(boxCheckingClause)):
                    for j in range(i + 1, len(boxCheckingClause)):
                        cnf.append([-boxCheckingClause[i], -boxCheckingClause[j]])  # at most one box
                '''
                cnf.append(boxCheckingClause)

    # Initialize a SAT solver
    with Solver(name='glucose3') as solver:
        solver.append_formula(cnf.clauses)
        if not solver.solve():
            raise Exception("Sudoku puzzle is unsatisfiable.")
        model = solver.get_model()

    solution = [[0 for _ in range(9)] for _ in range(9)]

    for i in model:
        if (i>0) :
            r = i // 100
            c = (i // 10) % 10
            d = i % 10
            if 1 <= r <= 9 and 1 <= c <= 9 and 1 <= d <= 9:
                solution[r-1][c-1]=d
    return solution

    # TODO: implement encoding and solving using PySAT