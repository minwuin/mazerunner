import cv2
import time
import numpy as np
import sys
from constants import *
import logic, objects, items

class MazeRunnerGame:
    def __init__(self):
        sys.setrecursionlimit(3000)
        self.logic_engine = logic.GameLogic()
        self.maze = self.logic_engine.generate_maze()
        
        # 이미지 대용 단색 사각형 (실제 이미지는 cv2.imread 사용 가능)
        self.p_img = np.full((BS, BS, 3), (0, 255, 0), np.uint8)
        self.e_img = np.full((BS, BS, 3), (0, 0, 255), np.uint8)

        # 적 속도 조절 (4프레임당 1칸 이동)
        self.enemy_update_delay = 4 
        self.frame_count = 0

        self.reset_game()
        self.item_logic = {ord('e'): items.Shoe, ord('r'): items.Spring, ord('t'): items.Hourglass}
        self.item_timers = {'e': 0, 't': 0}
        self.state = "PLAY"

    def reset_game(self):
        self.player = objects.Player(1, 1, self.p_img)
        # 적 스폰 위치: 우측 상단 (row=1, col=38)
        self.enemies = [objects.Enemy(38, 1, self.e_img, "red")]
        self.start_time = time.time()

    def handle_events(self):
        key = cv2.waitKey(30) & 0xFF
        if key == ord('q'): return False
        
        if self.state == "PLAY":
            m = {ord('w'):(0,-1), ord('s'):(0,1), ord('a'):(-1,0), ord('d'):(1,0)}
            if key in m: self.player.move(*m[key], self.maze)

            char_key = chr(key) if key in [ord('e'), ord('r'), ord('t')] else None
            if char_key and self.player.inventory[char_key] > 0:
                self.player.inventory[char_key] -= 1
                t = self.item_logic[key].use(self.player, self.enemies)
                if char_key in self.item_timers: self.item_timers[char_key] = t
        return True

    def update(self):
        if self.state != "PLAY": return
        self.frame_count += 1
        
        # 적 이동: 딜레이 주기에 맞춰 실행 (속도 하향)
        if self.frame_count % self.enemy_update_delay == 0:
            for e in self.enemies:
                if not e.is_frozen:
                    next_pos = self.logic_engine.get_enemy_next_pos(e, self.player.get_pos())
                    e.y, e.x = next_pos[0], next_pos[1]
        
        for e in self.enemies:
            if self.logic_engine.check_collision(self.player.get_pos(), e.get_pos()):
                self.state = "OVER"

    def render(self):
        frame = np.zeros((SCREEN_H, SCREEN_W, 3), np.uint8)
        
        # 미로 그리기: 테두리 한 줄 벽 유지
        for y in range(self.logic_engine.rows):
            for x in range(self.logic_engine.cols):
                if self.maze[y, x] == 1:
                    cv2.rectangle(frame, (x*BS, y*BS), ((x+1)*BS, (y+1)*BS), (70, 70, 70), -1)
        
        self.player.draw(frame)
        for e in self.enemies: e.draw(frame)
        
        # 인벤토리 UI
        cv2.rectangle(frame, (0, 800), (800, 900), (30, 30, 30), -1)
        status = f"SHOE(E):{self.player.inventory['e']} SPRING(R):{self.player.inventory['r']} TIME(T):{self.player.inventory['t']}"
        cv2.putText(frame, status, (150, 860), 0, 0.7, (255,255,255), 2)
        
        cv2.imshow("Maze Runner Final", frame)

if __name__ == "__main__":
    game = MazeRunnerGame()
    while game.handle_events():
        game.update()
        game.render()