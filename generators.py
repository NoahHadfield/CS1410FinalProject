import csv
from abc import ABC
from random import shuffle, randint
from itertools import chain


class GameGrid(ABC):
    """
    Abstract base class that provides a grid outline for bothG the SudokuSolution and PlayerSudoku
    """

    def generate_grid(self):
        pass


class SudokuGenerator(GameGrid):
    """
    Class that generates functional and accurate boards
    """
    def __init__(self):
        self._grid = self.generate_grid() #Grid is by default in row format.
        self.solution = self.align_and_create_board_solution(self.grid)
        self.board_file_upload()


    def generate_grid(self):
        return [["_" for x in range(9)] for y in range(9)]



    def align_and_create_board_solution(self, input_grid):
        def is_valid(input_grid, row, column, value):

            if value in input_grid[row]:
                return False

            if value in [input_grid[i][column] for i in range(9)]:
                return False
            #Had AI (ChatGPT) help me out on some of the box logic here.
            box_x = column // 3
            box_y = row // 3
            for i in range(box_y * 3, box_y * 3 + 3):
                for j in range(box_x * 3, box_x * 3 + 3):
                    if input_grid[i][j] == value:
                        return False
            return True


        def solution(input_grid):
            for row in range(9):
                for column in range(9):
                    if input_grid[row][column] == "_":
                        values = [x for x in range(1,10)]
                        shuffle(values)
                        for value in values:
                            if is_valid(input_grid, row, column, value):
                                input_grid[row][column] = value
                                if solution(input_grid):
                                    return True
                                input_grid[row][column] = "_"
                        return False
            return True


        solution(input_grid)
        return input_grid


    def board_file_upload(self):
        file_out = "solution.csv"

        with open(file_out, mode="w", newline='') as output:
            writer = csv.writer(output)

            for row in self.solution:
                writer.writerow(row)


    def validate_solution(self, player_board):
        pass


    @staticmethod
    def extract_solution():
        file_out = "solution.csv"
        with open(file_out, mode="r") as solution:
            return list(csv.reader(solution))


    @staticmethod
    def _individuate_boxes(grid):
        boxes = [[] for _ in range(9)]

        for i in range(9):
            for j in range(9):
                box_index = (i // 3) * 3 + (j // 3)
                boxes[box_index].append(grid[i][j])

        return boxes

    @staticmethod
    def _individuate_columns(grid):
        columns = [[] for _ in range(9)]

        for i in range(9):
            for j in range(9):
                columns[i].append(grid[j][i])

        return columns

    @property
    def grid(self):
        return self._grid


    @grid.setter
    def grid(self, value):
        self._grid = value



    @property
    def rows(self):
        return self._grid


    @property
    def boxes(self):
        return self._individuate_boxes(self.grid)


    @property
    def columns(self):
        return self._individuate_columns(self.grid)


class PlayerSudoku(SudokuGenerator):
    """
    Class that handles game board aspects relating to the player
    """
    def __init__(self):
        super().__init__()
        self.solution = self.extract_solution()
        self.hide_board_parts()
        self.player_board = self.read_player_board()




    def hide_board_parts(self):


        def hide_values(board, kept_values):
            all_vals = list(chain.from_iterable(board))
            indexes = [x for x in range(len(all_vals))]
            abstraction_value = 81 - kept_values
            for i in range(abstraction_value):
                value_hidden = False
                while not value_hidden:
                    index_to_hide = randint(1,len(all_vals) - 1)
                    if all_vals[index_to_hide] == "_":
                        continue

                    else:
                        all_vals[index_to_hide] = "_"
                        value_hidden = True

            abstracted_solution = [[] for x in range(9)]
            for row in abstracted_solution:
                for i in range(9):
                    row.append(all_vals.pop(0))

            player_board = "player_board.csv"

            with open(player_board, mode="w", newline='') as output:
                writer = csv.writer(output)

                for row in abstracted_solution:
                    writer.writerow(row)

        hide_values(self.solution, 53)


    @staticmethod
    def read_player_board():
        file_out = "player_board.csv"
        with open(file_out, mode="r") as player_board:
            return list(csv.reader(player_board))


    @staticmethod
    def check_board_completion(tile_list):
        completion_list = [False for i in range(81)]
        for i, boolean in enumerate(tile_list):
            if boolean.display_number != "":
                completion_list[i] = True

        return completion_list






