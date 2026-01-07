import numpy as np
import heapq
import random
from constants import *

class GameLogic:
    def __init__(self):
        self.rows = 40
        self.cols = 40
        self.maze = None

    def generate_maze(self):
        # 1. 초기화: 전체를 벽(WALL)으로 채움
        self.maze = np.ones((self.rows, self.cols), dtype=int)
        
        # 2. DFS로 기본 미로 생성
        self._dfs_carve_passages(1, 1)
        
        # 3. 막다른 길 제거 (순환 구조 생성)
        while True:
            dead_ends = self._find_dead_ends()
            if not dead_ends:
                break
            self._remove_dead_ends(dead_ends)

        # 4. 광장 만들기 (5% 확률로 벽 허물기)
        self._make_open_space(percent=5)
        
        return self.maze

    def _dfs_carve_passages(self, y, x):
        self.maze[y, x] = 0 # ROAD
        directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        random.shuffle(directions)
        for dy, dx in directions:
            ny, nx = y + dy, x + dx
            if 0 < ny < self.rows - 1 and 0 < nx < self.cols - 1:
                if self.maze[ny, nx] == 1: # WALL
                    self.maze[y + dy // 2, x + dx // 2] = 0 # 사이 벽 뚫기
                    self._dfs_carve_passages(ny, nx)

    def _find_dead_ends(self):
        dead_ends = []
        for y in range(1, self.rows - 1):
            for x in range(1, self.cols - 1):
                if self.maze[y, x] == 0:
                    walls = 0
                    for dy, dx in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                        if self.maze[y+dy, x+dx] == 1:
                            walls += 1
                    if walls >= 3:
                        dead_ends.append((y, x))
        return dead_ends

    def _remove_dead_ends(self, dead_ends):
        random.shuffle(dead_ends)
        for y, x in dead_ends:
            options = []
            for dy, dx in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                ny, nx = y + dy, x + dx
                if 0 < ny < self.rows - 1 and 0 < nx < self.cols - 1 and self.maze[ny, nx] == 1:
                    options.append((ny, nx))
            if options:
                oy, ox = random.choice(options)
                self.maze[oy, ox] = 0

    def _make_open_space(self, percent):
        for y in range(2, self.rows - 2):
            for x in range(2, self.cols - 2):
                if self.maze[y, x] == 1:
                    if random.randint(0, 100) < percent:
                        self.maze[y, x] = 0

    def get_enemy_next_pos(self, enemy, player_pos, player_dir):
        # 단순 추적 로직 (A* 연결)
        path = self.get_path_astar(enemy.get_pos(), player_pos)
        return path[1] if path and len(path) > 1 else enemy.get_pos()

    def get_path_astar(self, start, goal):
        start, goal = tuple(start), tuple(goal)
        pq = [(0, 0, start)]
        came_from = {start: None}
        g_score = {start: 0}
        while pq:
            _, _, current = heapq.heappop(pq)
            if current == goal:
                path = []
                while current: path.append(current); current = came_from[current]
                return path[::-1]
            for dy, dx in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                neighbor = (current[0] + dy, current[1] + dx)
                if 0 <= neighbor[0] < self.rows and 0 <= neighbor[1] < self.cols:
                    if self.maze[neighbor[0], neighbor[1]] == 0:
                        tg = g_score[current] + 1
                        if neighbor not in g_score or tg < g_score[neighbor]:
                            g_score[neighbor] = tg
                            h = abs(neighbor[0]-goal[0]) + abs(neighbor[1]-goal[1])
                            came_from[neighbor] = current
                            heapq.heappush(pq, (tg + h, h, neighbor))
        return None

    def check_collision(self, pos1, pos2):
        return int(pos1[0]) == int(pos2[0]) and int(pos1[1]) == int(pos2[1])