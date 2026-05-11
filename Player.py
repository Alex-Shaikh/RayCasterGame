# player class
__author__ = "Alex_Shaikh"
__version__ = "5.7.26"

import pygame
class Player(pygame.sprite.Sprite):
    def __init__(self, alive, x,y,width,health,SCALE,damage):
        pygame.sprite.Sprite.__init__(self)
        self.alive = alive
        self.x = x
        self.y = y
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
        # these are all the frames of the bow
        # These are all drawn by me
        # some of these are duplicates because some of the frames for pulling back and firing are just the same in reverse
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

        self.pullBackTime = 9 # amount of time before moves to next frame when pulling back the bow
        self.releaseTime = 1 #  amount of time before moves to next frame when firing the bow
        self.idleTime = 0
        self.idleState = [self.frame1] # the frames for the idle animation

        # the frames for the pullback animation

        self.pullBackAnim = [self.frame2,self.frame3,self.frame4,self.frame5,self.frame6,self.frame7]

        # the frames for the release animation
        # I have a lot of unused frames because It was way too slow even at max speed to go through all the frames
        self.releaseAnim = [self.frame8,self.frame12,self.frame16,self.frame20,self.frame24]
        #   self.releaseAnim = [self.frame8,self.frame9,self.frame10,self.frame11,self.frame12,self.frame13,self.frame14,self.frame15,self.frame16,self.frame17,self.frame18,self.frame19,self.frame22,self.frame23,self.frame24]
        self.animTime = 0 # what the animation timer between frames is
        self.animationFrame = 0 # the current frame the bow is in
        self.activeAnim = self.idleState # the active animation
        self.activeInText ="idle" # used for easier understanding by me
        self.requiredTime = self.idleTime # required time before moves to next frame

# updates the animation of the bow
    def updateSprite(self):


        if self.animationFrame < len(self.activeAnim)-1:
            self.animTime += 1 # move the timer foreward
            if self.animTime >= self.requiredTime:
                # if passed the required time, move to next frame
                self.animationFrame += 1
                self.animTime = 0
        else:
            if self.activeAnim == self.releaseAnim: # reset back to idle upon finishing the firing anim
                self.activeAnim = self.idleState
                self.requiredTime = self.idleTime
                self.activeInText = "idle"
                self.animationFrame = 0
                self.animTime = 0
        return self.activeAnim[self.animationFrame] # return the active frame

    #set the active anim to the pull back anim
    def startPullBackAnim(self):
        if self.activeInText != "pullback":
            self.activeInText = "pullback"
            self.activeAnim = self.pullBackAnim
            self.requiredTime = self.pullBackTime
            self.animationFrame = 0
            self.animTime = 0

    # set the active anim to the release anim
    def startReleaseAnim(self):
        if self.activeInText != "releaseAnim":
            self.activeInText = "releaseAnim"
            self.activeAnim = self.releaseAnim
            self.requiredTime = self.releaseTime
            self.animationFrame = 0
            self.animTime = 0

    # set the active anim to the idle anim
    def startIdle(self):
        self.activeInText = "idle"
        self.activeAnim = self.idleState
        self.requiredTime = self.idleTime
        self.animationFrame = 0
        self.animTime = 0
    # updates the player's stats and rect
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

    # draws the bow on-screen
    def drawBow(self,rect,screen):
        scaledImage = pygame.transform.scale(self.updateSprite(),rect.size)
        screen.blit(scaledImage,rect)

    # causes the player to take damage
    def takeDamage(self, damage):
        self.health -= damage
        if self.health <= 0: # ded
            self.alive = False