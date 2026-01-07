# main.py
import cv2
import time
import numpy as np
from constants import *
import logic, objects, items

class MazeRunnerGame:
    def __init__(self):
        self.logic_engine = logic.GameLogic()
        self.maze = self.logic_engine.generate_maze()
        
        # 이미지 로드 (테스트용 단색 이미지, 실제 파일로 대체 가능)
        self.wall_img = np.full((BS, BS, 3), (100, 100, 100), np.uint8)
        p_img = np.full((BS, BS, 3), (0, 255, 0), np.uint8)
        e_img = np.full((BS, BS, 3), (0, 0, 255), np.uint8)

        self.player = objects.Player(1, 1, p_img)
        self.enemies = [objects.Enemy(38, 38, e_img, "red")]
        
        self.item_logic = {ord('e'): items.Shoe, ord('r'): items.Spring, ord('t'): items.Hourglass}
        self.item_timers = {'e': 0, 't': 0}
        self.start_time = time.time()
        self.state = "PLAY"

    def handle_events(self):
        key = cv2.waitKey(30) & 0xFF
        if key == ord('q'): return False
        
        if self.state == "PLAY":
            # 이동 처리
            m = {ord('w'):(0,-1), ord('s'):(0,1), ord('a'):(-1,0), ord('d'):(1,0)}
            if key in m: self.player.move(*m[key], self.maze)

            # 아이템 사용 (다형성)
            char_key = chr(key) if key in [ord('e'), ord('r'), ord('t')] else None
            if char_key and self.player.inventory[char_key] > 0:
                self.player.inventory[char_key] -= 1
                t = self.item_logic[key].use(self.player, self.enemies)
                if char_key in self.item_timers: self.item_timers[char_key] = t
        return True

    def update(self):
        if self.state != "PLAY": return
        curr = time.time()
        
        # 아이템 타이머 관리
        if self.player.is_boosted and curr - self.item_timers['e'] > 10:
            self.player.is_boosted = False
        if any(e.is_frozen for e in self.enemies) and curr - self.item_timers['t'] > 3:
            for e in self.enemies: e.is_frozen = False

        # 적 행동 (팀원 로직 연결)
        for e in self.enemies:
            if not e.is_frozen:
                # 팀원의 get_enemy_next_pos 호출 (row, col 주의)
                next_pos = self.logic_engine.get_enemy_next_pos(e, self.player.get_pos(), (0,0))
                e.y, e.x = next_pos[0], next_pos[1]
            
            if self.logic_engine.check_collision(self.player.get_pos(), e.get_pos()):
                self.state = "OVER"

    def render(self):
        # 화면 생성
        frame = np.zeros((SCREEN_H, SCREEN_W, 3), np.uint8)
        
        # 1. 미로 그리기 (팀원 로직 기반)
        for y in range(40):
            for x in range(40):
                if self.maze[y, x] == 1:
                    frame[y*BS:(y+1)*BS, x*BS:(x+1)*BS] = self.wall_img
        
        # 2. 객체 그리기
        self.player.draw(frame)
        for e in self.enemies: e.draw(frame)
        
        # 3. 인벤토리 UI
        cv2.rectangle(frame, (0, 800), (800, 900), (30, 30, 30), -1)
        inv = self.player.inventory
        info = f"E(SHOE):{inv['e']} R(SPRING):{inv['r']} T(CLOCK):{inv['t']}"
        cv2.putText(frame, info, (100, 860), 0, 0.7, (255,255,255), 2)
        
        cv2.imshow("Maze Runner Final", frame)

if __name__ == "__main__":
    game = MazeRunnerGame()
    while game.handle_events():
        game.update()
        game.render()