# items.py
import time

class BaseItem:
    @staticmethod
    def use(player, enemies): pass

class Shoe(BaseItem):
    @staticmethod
    def use(player, enemies):
        player.is_boosted = True
        return time.time()

class Spring(BaseItem):
    @staticmethod
    def use(player, enemies):
        player.can_jump = True
        return None

class Hourglass(BaseItem):
    @staticmethod
    def use(player, enemies):
        for e in enemies: e.is_frozen = True
        return time.time()