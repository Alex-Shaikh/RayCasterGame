# coin class
__author__ = "Alex_Shaikh"
__version__ = "5.7.26"

# I guess I could have made the Health pickup and the coin just be one class with a different type
# I didn't think about that and this works


import pygame
from gameObject import gameObject
class Coin(gameObject):
    def __init__(self, type, alive, x, y,width,image,SCALE):
        # sprite type
        self.type = type
        self.alive = alive
        # positions
        self.x = x
        self.y = y
        self.width = width
        self.centerY = self.y+self.width/2
        self.centerX = self.x+self.width/2
        self.image = image
        # image dimensions
        self.imageWidth = self.image.get_width()
        self.imageHeight = self.image.get_height()
        self.widthToHeight = self.imageHeight / self.imageWidth
        self.rect = pygame.rect.Rect(x,y,width,width)
        self.SCALE = SCALE
        # scaled rect for drawing on minimap
        self.scaleRect = pygame.rect.Rect(int(x*SCALE),int(y*SCALE),int(width*SCALE),int(width*SCALE))
        self.drawWidth = int(self.width * self.SCALE)
        gameObject.__init__(self,image)