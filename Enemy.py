# Enemy class
__author__ = "Alex_Shaikh"
__version__ = "5.7.26"

import pygame
from gameObject import gameObject
class Enemy(gameObject):
    def __init__(self, type, alive, x, y,width,image,health,SCALE,speed):
        self.type = type # sprite type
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
        # stats of enemy
        self.health = health
        self.maxHealth = health
        self.rect = pygame.rect.Rect(x,y,width,width)
        self.SCALE = SCALE
        # scaled rect for drawing on minimap
        # had to make some corrections for the pathfinding algorithm to not be too big to fit
        self.scaleRect = pygame.rect.Rect(int(x*SCALE)+1,int(y*SCALE)+1,int(width*SCALE)-2,int(width*SCALE)-2)
        self.drawWidth = int(self.width * self.SCALE)-2
        self.speed = speed
        # list of the pathfinding lists
        self.path = 0
        self.open = 0
        self.closed = 0
        gameObject.__init__(self,image)

    #updates the characteristics of the enemy
    def update(self):
        self.centerY = self.y+self.width/2
        self.centerX = self.x+self.width/2
        self.rect = pygame.rect.Rect(self.x,self.y,self.width,self.width)
        self.scaleRect = pygame.rect.Rect(int(self.x * self.SCALE)+1, int(self.y * self.SCALE)+1, int(self.width * self.SCALE)-2, int(self.width * self.SCALE)-2) #JANK

# causes the enemy to take damage
# returns true if it is killed
    def damage(self,damage):
        self.health -= damage
        if self.health <= 0:
            self.alive = False
            return True
        else:
            return False