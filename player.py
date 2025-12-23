import csv
import time

from typing import Union



class Player:
    """
    Creates and manages player instances, player data, inputs, and scores.
    """
    def __init__(self):
        self.name = "NO NAME"
        self.final_time = "N/A"
        self.lives = 3
        self.playing = False
        self.start_time = None
        self.current_time = "00:00:00"


    def update_leaderboard(self):

        file_out = "leaderboard.csv"


        if self.final_time == "N/A":
            raise ValueError("Players with time 'N/A' are not eligible for leaderboard positions!")

        with open(file_out, mode="r+", newline='') as output:
            output.seek(0)
            lb = list(csv.reader(output))

            self_val = self.calculate_time_val(self.final_time)
            inserted = False

            for i, row in enumerate(lb):
                other_val = self.calculate_time_val(row[1])
                if self_val < other_val:
                    lb.insert(i, [self.name, self.final_time])
                    inserted = True
                    break

            if not inserted:
                lb.append([self.name, self.final_time])


            if len(lb) > 10:
                lb = lb[:10]

            output.seek(0)
            output.truncate()
            writer = csv.writer(output)
            writer.writerows(lb)
    

    def subtract_life(self):
        if self.lives > 0:
            self.lives -= 1

        else:
            raise Exception("Cannot have negative lives! Game over!")


    def player_timer_begin(self):
        self.start_time = time.time()

    def player_timer_end(self):
        end_time = time.time()
        total_time = int(end_time - self.start_time)
        formated_time = []
        for time_unit in [3600, 60, 1]:
            time_digits = total_time // time_unit
            formated_time.append(str(time_digits).zfill(2))
            total_time = total_time % time_unit

        self.final_time = ":".join(formated_time)

    def player_current_time(self):
        current_time_value = int(time.time() - self.start_time)
        formated_time = []
        for time_unit in [3600, 60, 1]:
            time_digits = current_time_value // time_unit
            formated_time.append(str(time_digits).zfill(2))
            current_time_value = current_time_value % time_unit

        self.current_time = ":".join(formated_time)


    def read_leaderboard_times(self):
        file_input = "leaderboard.csv"
        with open(file_input, mode="r", newline='') as input:
            input.seek(0)
            lb = list(csv.reader(input))
        
        times = []
        
        for player in lb:
            times.append(self.calculate_time_val(player[1]))
        
        return times

    @staticmethod
    def calculate_time_val(player_time: str) -> Union[float, int]:
        if player_time == "N/A":
            return float('inf')

        parts = player_time.split(":")
        if len(parts) != 3:
            return float('inf')

        hr, minutes, sec = parts
        return int(hr) * 3600 + int(minutes) * 60 + float(sec)
            









