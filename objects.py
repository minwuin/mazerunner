import cv2
from constants import *

class GameObject:
    def __init__(self, x, y, img):
        self.x, self.y = x, y
        self.img = cv2.resize(img, (BS, BS))

    def draw(self, frame):
        frame[self.y*BS:(self.y+1)*BS, self.x*BS:(self.x+1)*BS] = self.img

    def get_pos(self):
        return (self.y, self.x)

class Player(GameObject):
    def __init__(self, x, y, img):
        super().__init__(x, y, img)
        self.inventory = {'e': 1, 'r': 1, 't': 1} # 테스트용 기본 지급
        self.is_boosted = False
        self.can_jump = False

    def move(self, dx, dy, maze):
        step = 2 if self.is_boosted else 1
        nx, ny = self.x + (dx * step), self.y + (dy * step)
        
        if 0 <= nx < 40 and 0 <= ny < 40:
            if maze[ny][nx] == 0 or self.can_jump:
                if maze[ny][nx] == 1: self.can_jump = False # 벽 통과 시 소모
                self.x, self.y = nx, ny

class Enemy(GameObject):
    def __init__(self, x, y, img, type="red"):
        super().__init__(x, y, img)
        self.type = type
        self.is_frozen = False