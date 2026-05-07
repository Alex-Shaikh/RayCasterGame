import pygame
class Player(pygame.sprite.Sprite):
    def __init__(self, alive, x, y,z,width,health,SCALE,damage):
        pygame.sprite.Sprite.__init__(self)
        self.alive = alive
        self.x = x
        self.y = y
        self.z = z
        self.coins = 0
        self.width = width
        self.centerY = self.y+self.width/2
        self.centerX = self.x+self.width/2
        self.health = health
        self.damage = damage
        self.maxHealth = health
        self.rect = pygame.rect.Rect(x,y,width,width)
        self.SCALE = SCALE
        self.scaleRect = pygame.rect.Rect(int(x*SCALE),int(y*SCALE),int(width*SCALE),int(width*SCALE))
        self.frame1 = pygame.image.load('BowAnimation/sprite_00.png')
        self.frame2 = pygame.image.load('BowAnimation/sprite_01.png')
        self.frame3 = pygame.image.load('BowAnimation/sprite_02.png')
        self.frame4 = pygame.image.load('BowAnimation/sprite_03.png')
        self.frame5 = pygame.image.load('BowAnimation/sprite_04.png')
        self.frame6 = pygame.image.load('BowAnimation/sprite_05.png')
        self.frame7 = pygame.image.load('BowAnimation/sprite_06.png')
        self.frame8 = pygame.image.load('BowAnimation/sprite_07.png')
        self.frame9 = pygame.image.load('BowAnimation/sprite_08.png')
        self.frame10 = pygame.image.load('BowAnimation/sprite_09.png')
        self.frame11 = pygame.image.load('BowAnimation/sprite_10.png')
        self.frame12 = pygame.image.load('BowAnimation/sprite_11.png')
        self.frame13 = pygame.image.load('BowAnimation/sprite_12.png')
        self.frame14 = pygame.image.load('BowAnimation/sprite_13.png')
        self.frame15 = pygame.image.load('BowAnimation/sprite_14.png')
        self.frame16 = pygame.image.load('BowAnimation/sprite_15.png')
        self.frame17 = pygame.image.load('BowAnimation/sprite_16.png')
        self.frame18 = pygame.image.load('BowAnimation/sprite_17.png')
        self.frame19 = pygame.image.load('BowAnimation/sprite_18.png')
        self.frame20 = pygame.image.load('BowAnimation/sprite_19.png')
        self.frame21 = pygame.image.load('BowAnimation/sprite_20.png')
        self.frame22 = pygame.image.load('BowAnimation/sprite_21.png')
        self.frame23 = pygame.image.load('BowAnimation/sprite_22.png')
        self.frame24 = pygame.image.load('BowAnimation/sprite_23.png')
        self.frame25 = pygame.image.load('BowAnimation/sprite_24.png')

        self.pullBackTime = 9
        self.releaseTime = 1
        self.idleTime = 0
        self.idleState = [self.frame1]
        self.pullBackAnim = [self.frame2,self.frame3,self.frame4,self.frame5,self.frame6,self.frame7]
        self.releaseAnim = [self.frame8,self.frame12,self.frame16,self.frame20,self.frame24]
        #   self.releaseAnim = [self.frame8,self.frame9,self.frame10,self.frame11,self.frame12,self.frame13,self.frame14,self.frame15,self.frame16,self.frame17,self.frame18,self.frame19,self.frame22,self.frame23,self.frame24]
        self.animTime = 0
        self.animationFrame = 0
        self.activeAnim = self.idleState
        self.activeInText ="idle"
        self.requiredTime = self.idleTime

    def updateSprite(self):
        # print("updateSprite")
        if self.animationFrame < len(self.activeAnim)-1:
            self.animTime += 1
            # print(self.requiredTime)
            if self.animTime >= self.requiredTime:
                self.animationFrame += 1
                self.animTime = 0
        else:
            if self.activeAnim == self.releaseAnim:
                self.activeAnim = self.idleState
                self.requiredTime = self.idleTime
                self.activeInText = "idle"
                self.animationFrame = 0
                self.animTime = 0
        return self.activeAnim[self.animationFrame]
    def startPullBackAnim(self):
        if self.activeInText != "pullback":
            self.activeInText = "pullback"
            self.activeAnim = self.pullBackAnim
            self.requiredTime = self.pullBackTime
            self.animationFrame = 0
            self.animTime = 0
    def startReleaseAnim(self):
        if self.activeInText != "releaseAnim":
            self.activeInText = "releaseAnim"
            self.activeAnim = self.releaseAnim
            self.requiredTime = self.releaseTime
            self.animationFrame = 0
            self.animTime = 0
    def startIdle(self):
        self.activeInText = "idle"
        self.activeAnim = self.idleState
        self.requiredTime = self.idleTime
        self.animationFrame = 0
        self.animTime = 0
    def update(self,fireSpeed,damage,maxHealth):
        self.pullBackTime = fireSpeed/len(self.pullBackAnim)
        self.damage = damage
        if self.maxHealth < maxHealth:
            self.health += (maxHealth - self.maxHealth)
        self.maxHealth = maxHealth
        self.centerY = self.y+self.width/2
        self.centerX = self.x+self.width/2
        self.rect = pygame.rect.Rect(self.x,self.y,self.width,self.width)
        self.scaleRect = pygame.rect.Rect(int(self.x * self.SCALE), int(self.y * self.SCALE), int(self.width * self.SCALE), int(self.width * self.SCALE))
    def drawBow(self,rect,screen):
        scaledImage = pygame.transform.scale(self.updateSprite(),rect.size)
        screen.blit(scaledImage,rect)
    def takeDamage(self, damage):
        self.health -= damage
        if self.health <= 0:
            self.alive = False