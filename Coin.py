import pygame
class Coin(pygame.sprite.Sprite):
    def __init__(self, type, alive, x, y,width,image,SCALE):
        pygame.sprite.Sprite.__init__(self)
        self.type = type
        self.alive = alive
        self.x = x
        self.y = y
        self.width = width
        self.centerY = self.y+self.width/2
        self.centerX = self.x+self.width/2
        self.image = image
        self.imageWidth = self.image.get_width()
        self.imageHeight = self.image.get_height()
        self.widthToHeight = self.imageHeight / self.imageWidth
        self.rect = pygame.rect.Rect(x,y,width,width)
        self.SCALE = SCALE
        self.scaleRect = pygame.rect.Rect(int(x*SCALE),int(y*SCALE),int(width*SCALE),int(width*SCALE))
        self.drawWidth = int(self.width * self.SCALE)

    # def update(self):
    #
    #     self.centerY = self.y+self.width/2
    #     self.centerX = self.x+self.width/2
    #     self.rect = pygame.rect.Rect(self.x,self.y,self.width,self.width)
    #     self.scaleRect = pygame.rect.Rect(int(self.x * self.SCALE), int(self.y * self.SCALE), int(self.width * self.SCALE)-2, int(self.width * self.SCALE)-2) #JANK


    def getColumn(self, column,rect):
        # print("drawing %d column"% column)
        columnImage = self.image.subsurface(pygame.Rect(column,0,1,self.imageHeight))
        scaledImage = pygame.transform.scale(columnImage,(rect.width,rect.height))
        return scaledImage
    def getArea(self,startCol,endCol, rect):
        # print(endCol-startCol)
        areaImage = self.image.subsurface(pygame.Rect(startCol,0,(endCol-startCol),self.imageHeight))
        scaledImage = pygame.transform.scale(areaImage,(rect.width,rect.height))
        return scaledImage