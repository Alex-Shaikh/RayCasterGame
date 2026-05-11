# Health Pickup class
__author__ = "Alex_Shaikh"
__version__ = "5.7.26"

import pygame

from gameObject import gameObject
class HealthPickup(gameObject):# inherits gameObject
    def __init__(self, type, alive, x, y,width,image,SCALE):
        self.type = type # type of object
        self.alive = alive
        self.x = x# x pos
        self.y = y# y pos
        self.width = width # pickup width
        self.centerY = self.y+self.width/2
        self.centerX = self.x+self.width/2
        self.image = image # image
        self.imageWidth = self.image.get_width() # pixel width of image
        self.imageHeight = self.image.get_height()# pixel height of image
        self.widthToHeight = self.imageHeight / self.imageWidth # ratio of width to height
        self.rect = pygame.rect.Rect(x,y,width,width)
        self.SCALE = SCALE
        self.scaleRect = pygame.rect.Rect(int(x*SCALE),int(y*SCALE),int(width*SCALE),int(width*SCALE)) # rect to draw on the minimap in display size
        self.drawWidth = int(self.width * self.SCALE)
        gameObject.__init__(self,image)