# gameObject class
__author__ = "Alex_Shaikh"
__version__ = "5.7.26"


# this class handles the drawing of all 3d objects
import pygame
class gameObject(pygame.sprite.Sprite):
    def __init__(self,image):
        pygame.sprite.Sprite.__init__(self)
        self.image = image
        self.imageWidth = self.image.get_width()
        self.imageHeight = self.image.get_height()

# extracts a column of the sprite to be drawn then scales it to the relevant size
    def getColumn(self, column,rect):

        columnImage = self.image.subsurface(pygame.Rect(column,0,1,self.imageHeight))
        scaledImage = pygame.transform.scale(columnImage,(rect.width,rect.height))
        return scaledImage
# takes the area of many columns and scales it to the relevant size
    def getArea(self,startCol,endCol, rect):
        # print(endCol-startCol)
        areaImage = self.image.subsurface(pygame.Rect(startCol,0,(endCol-startCol),self.imageHeight))
        scaledImage = pygame.transform.scale(areaImage,(rect.width,rect.height))
        return scaledImage