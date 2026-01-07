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
        # 1. 초기화: 전체를 벽(1)으로 채움
        self.maze = [[1 for _ in range(self.cols)] for _ in range(self.rows)]
        
        def walk(r, c):
            self.maze[r][c] = 0  # ROAD
            dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            random.shuffle(dirs)
            for dr, dc in dirs:
                nr, nc = r + dr * 2, c + dc * 2
                # 테두리(0, 39)를 건드리지 않도록 1 ~ rows-2 범위 내에서 작동
                if 1 <= nr < self.rows - 1 and 1 <= nc < self.cols - 1 and self.maze[nr][nc] == 1:
                    self.maze[r + dr][c + dc] = 0  # 사이 벽 뚫기
                    walk(nr, nc)

        # 2. DFS 시작 (1, 1에서 시작하여 테두리 보존)
        walk(1, 1)

        # 3. 추가로 벽 허물기 (300개 랜덤 위치)
        for _ in range(300):
            self.maze[random.randint(1, self.rows-2)][random.randint(1, self.cols-2)] = 0

        # 4. 3x3 광장 생성 (10개소)
        for _ in range(10):
            rr, rc = random.randint(1, self.rows-4), random.randint(1, self.cols-4)
            for i in range(3):
                for j in range(3):
                    self.maze[rr+i][rc+j] = 0

        # 5. 특정 지점 개방 (플레이어 시작 및 적 스폰 통로)
        self.maze[1][1] = 0
        self.maze[1][self.cols-2] = 0
        
        return np.array(self.maze)

    def get_enemy_next_pos(self, enemy, player_pos):
        # A* 알고리즘을 통한 다음 위치 계산
        path = self.get_path_astar(enemy.get_pos(), player_pos)
        return path[1] if path and len(path) > 1 else enemy.get_pos()

    def get_path_astar(self, start, goal):
        # A* 최단 경로 탐색
        start, goal = tuple(start), tuple(goal)
        pq = [(0, 0, start)]
        came_from = {start: None}
        g_score = {start: 0}
        while pq:
            _, _, current = heapq.heappop(pq)
            if current == goal:
                path = []
                while current:
                    path.append(current)
                    current = came_from[current]
                return path[::-1]
            for dy, dx in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                neighbor = (current[0] + dy, current[1] + dx)
                if 0 <= neighbor[0] < self.rows and 0 <= neighbor[1] < self.cols:
                    if self.maze[neighbor[0]][neighbor[1]] == 0:
                        tg = g_score[current] + 1
                        if neighbor not in g_score or tg < g_score[neighbor]:
                            g_score[neighbor] = tg
                            h = abs(neighbor[0]-goal[0]) + abs(neighbor[1]-goal[1])
                            came_from[neighbor] = current
                            heapq.heappush(pq, (tg + h, h, neighbor))
        return None

    def check_collision(self, pos1, pos2):
        # 좌표 일치 여부 확인
        return int(pos1[0]) == int(pos2[0]) and int(pos1[1]) == int(pos2[1])