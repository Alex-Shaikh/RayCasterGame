# Raycaster game First-Person Shooter
__author__ = "Alex_Shaikh"
__version__ = "5.7.26"

# I hope you enjoy!!!!!!!

#Some resources I used:
# https://lodev.org/cgtutor/raycasting.html
# https: // www.bfxr.net
# https://en.wikipedia.org/wiki/A*_search_algorithm
#  https://en.wikipedia.org/wiki/Digital_differential_analyzer_(graphics_algorithm)


# flint chats
# I for some reason used multiple because I genuinely didn't realize for some of them and also the main chat got a bit laggy with all of those attachments
# https://app.flintk12.com/activities/final-project-g-cb576a/sessions/0676beab-0c8d-4586-bb63-54763e1e5df8
# https://app.flintk12.com/chats/78fb2e3b-eb24-45f5-9561-05e785ec958a
# https://app.flintk12.com/chats/692e12d3-b9dc-4591-9b74-a57d4f41d439

__User__ = "Alex_Shaikh" # change this to put your name on the leaderboard



import random
import pygame
import math
from Enemy import Enemy
from Player import Player
from Coin import Coin
from HealthPickup import HealthPickup
# Two different tile sizes.
TILE_SIZE =50   # represents the Actual tile space player moves around in
DISPLAY_SIZE = 10 # represents the tile space that is displayed in the top left mini-map
SCALE =DISPLAY_SIZE / TILE_SIZE # Converting between the two
depth = [] # Distance of each ray. Used for drawing sprites
SCREEN_HEIGHT = 800
SCREEN_WIDTH_ACTUAL = 1000
FOV=66 # Fov of what the player can see
NUM_RAYS = 500 # how many rays the program runs on. Kind of like the graphics quality in a way
playerAngleRay = [] # The ray of where the player is facing. Used for shooting
mouseSwitch = True # Detect if mouse has been clicked
DRAWINGTHERAYS = [] # Used if user has enabled to draw the rays to see how it works
shop = [ # the shop
    {
        "Name": "Player Speed", # how fast the player moves
        "Current level": 0,
        "Levels": [1.5,2.0,2.5,3.0,3.5,4.0] ,
        "Costs": [5, 10, 20, 30, 50]
    },
    {
        "Name": "Shoot Speed", # how fast the player takes to shoot
        "Current level": 0,
        "Levels": [54,48,36,24,12,6], # Units is frames to fully pull back
        "Costs": [5, 15, 20, 30, 50]
    },
    {
        "Name": "Damage", # amount of damage dealt
        "Current level": 0,
        "Levels": [17,20,25,35,50,100],
        "Costs": [5, 15, 30, 50, 100]
    },
    {
        "Name": "Health Drops", # % chance of dropping a health drop. A health drop regains 10% of max health
        "Current level": 0,
        "Levels": [0,5,10,20,30,50],
        "Costs": [5, 15, 30, 50,150]
    },
    {
        "Name": "Max Health", # Increases Max health
        "Current level": 0,
        "Levels": [100, 125, 150, 175, 200, 250],
        "Costs": [5, 15, 30, 50, 100]
    },
    {
        "Name": "Show Enemies", # Whether to show enemies on the mini-map
        "Current level": 0,
        "Levels": [False,True],
        "Costs": [10]
    }

]
# This does the DDA calculation and then uses that to draw the walls using the wall texture
# this can help explain the dda formula https://en.wikipedia.org/wiki/Digital_differential_analyzer_(graphics_algorithm)
def drawRays(playerAngle, screen, player_x, player_y, center, map,wallTexture ):
    global depth, FOV, NUM_RAYS, playerAngleRay,DRAWINGTHERAYS
    DRAWINGTHERAYS = []
    RAY_INCREMENT = FOV / (NUM_RAYS - 1) # the distance between each ray
    START_OFFSET = (NUM_RAYS // 2) * RAY_INCREMENT # this is the starting angle where the first ray is drawn
    MAP_WIDTH = int(math.sqrt(len(map)))
    MAP_HEIGHT = MAP_WIDTH
    startVerticalLineX = 1000 - RAY_INCREMENT # Where the wall line is drawn on the screen
    depth = []
    for i in range(NUM_RAYS): # cycle through each ray
        tempAngle = playerAngle - START_OFFSET + (i * RAY_INCREMENT) # this ray's angles
        pos_x = player_x/ TILE_SIZE # Player position X in tiles
        pos_y = player_y / TILE_SIZE #Player Position Y in tiles
        # Rounded versions
        map_x = int(pos_x)
        map_y = int(pos_y)

        # x and y Angles of the ray
        ray_dx = math.cos(math.radians(tempAngle))
        ray_dy =- math.sin(math.radians(tempAngle))
        if ray_dx > 0: # whether to step forward or backward in the x direction
            # means looking right
            step_x = 1
            side_dist_x = (map_x + 1 - pos_x) / ray_dx # The current place it will check for a collision
        elif ray_dx < 0: # looking left
            step_x = -1
            side_dist_x = (pos_x - map_x) / abs(ray_dx) # The current place it will check for a collision
        else:
            step_x = 0
            side_dist_x = float('inf') # if looking up or down, won't find an intersection with a vertical line so sets position to infinite

        if ray_dy > 0: # whether to step forward or backward in the y direction
            step_y = 1 # looking down
            side_dist_y = (map_y + 1 - pos_y) / ray_dy # The current place it will check for a collision
        elif ray_dy < 0:
            step_y = -1 # looking up
            side_dist_y = (pos_y - map_y) / abs(ray_dy) # The current place it will check for a collision
        else:
            step_y = 0
            side_dist_y = float('inf') # if looking left or right, won't find an intersection with a horizontal line so sets position to infinite

        # Amount necessary to move to get to next intersection
        delta_dist_x = float('inf') if ray_dx == 0 else abs(1 / ray_dx) # in x direction
        delta_dist_y = float('inf') if ray_dy == 0 else abs(1 / ray_dy) # in y direction

        while True: # loop until find collision
            if side_dist_x < side_dist_y: # move in whichever direction is closest to the player position
                side_dist_x += delta_dist_x # move the position to the next intersection
                map_x += step_x # change map position
                hit_vertical = True
            else: #
                side_dist_y += delta_dist_y
                map_y += step_y
                hit_vertical = False
            if map_x < 0 or map_x >= MAP_WIDTH or map_y < 0 or map_y >= MAP_HEIGHT: # if for some reason the ray goes outside the map, meaning it goes on forever, end the loop
                rayEnd = None
                break
            wallHit = map_y * MAP_WIDTH + map_x # position on the map where the ray currently is
            if map[wallHit] >= 1:# if hit a wall
                if hit_vertical: # hit a vertical line
                    dist = (side_dist_x - delta_dist_x) * TILE_SIZE # calculate distance
                    wallX = player_y + dist * ray_dy # wall hit
                else:
                    dist = (side_dist_y - delta_dist_y) * TILE_SIZE # calculate distance
                    wallX = player_x +dist *ray_dx# wall hit
                rayEnd = ( # calculate where the ray hits
                    player_x + math.cos(math.radians(tempAngle)) * dist,
                    player_y - math.sin(math.radians(tempAngle)) * dist
                )
                depth.append(dist) # put the distance in the list of depths to use later for enemy/ pickup drawing
                if not playerAngle-tempAngle == 0: #
                    dist = dist*math.cos(math.radians(abs(playerAngle-tempAngle))) # this is to correct the famous "fish eye" problem you see with raycasters

                WALLHIEGHT = TILE_SIZE # make the walls cube dimensions
                halfScreenHeight = 400
                lineHeight = WALLHIEGHT*halfScreenHeight/dist # calculate the line height
                # this was used back when i didn't have textured walls and it was just blue
                # this would make further away walls darker
                # color = int(255- (dist/2))
                # if color > 255:
                #     color = 255
                # elif color < 20:
                #     color = 20
                wallX = wallX % TILE_SIZE # finding where on the wall the ray hit to know what part of the texture to use
                textureColumn = int((wallX / TILE_SIZE) * wallTexture.get_width()) # which column of the texture is the one we are using
                if lineHeight> halfScreenHeight: # if the line is bigger than the screen
                    # when off-screen calculate how much is off-screen so we can crop those out, because if we don't lag goes crazy.
                    # I messed up the formula a little bit somewhere so looks a little jank up close but its not enough for me to fix it
                    offset_ratio = (lineHeight - halfScreenHeight) / 2 /lineHeight
                    texture_start = int(offset_ratio * wallTexture.get_height())
                    texture_height = wallTexture.get_height() - (texture_start * 2)
                    columnTexture = wallTexture.subsurface( # subsurface of the wall texture to extract the column we need
                        pygame.Rect(textureColumn, texture_start, 1, texture_height))
                    scaledColumn = pygame.transform.scale(columnTexture, (int(1000 / NUM_RAYS), halfScreenHeight*2)) # scale column to the right lineheight
                    screen.blit(scaledColumn,
                                (startVerticalLineX,0, int(1000 / NUM_RAYS), halfScreenHeight*2))
                else:

                    columnTexture = wallTexture.subsurface(pygame.Rect(textureColumn, 0, 1, wallTexture.get_height())) # extract column
                    scaledColumn = pygame.transform.scale(columnTexture, (int(1000 / NUM_RAYS), int(lineHeight * 2))) # scale it

                # code for if I want to ever go back to blue again
                # if color> 20:
                #     if not hit_vertical:
                #         pygame.draw.line(screen, (0, 0, color), (startVerticalLineX,lineHeight+400),
                #                          (startVerticalLineX,400-lineHeight), int(1000/NUM_RAYS))
                #     else:
                #         pygame.draw.line(screen, (0,0,color-20), (startVerticalLineX, lineHeight + 400),
                #                          (startVerticalLineX, 400-lineHeight), int(1000/NUM_RAYS))
                    screen.blit(scaledColumn, (startVerticalLineX, 400 - lineHeight, int(1000 / NUM_RAYS), lineHeight * 2))
                startVerticalLineX -= 1000/NUM_RAYS # change the position to draw the line over
                break


        if rayEnd is not None:
            displayEnd = (rayEnd[0]*SCALE, rayEnd[1]*SCALE)
            displayCenter = (player_x*SCALE, player_y*SCALE)
            if i == NUM_RAYS // 2:
                # add these to the list for later to be used for shooting or drawing the raus
                playerAngleRay = [displayCenter,displayEnd]
            DRAWINGTHERAYS.append([displayCenter,displayEnd])

    depth.reverse()
# draws the minimap
def drawMap(map,screen):
    yPos = 0
    num = 0
    width = int(math.sqrt(len(map)))
    height = width
    for i in range(width): # goes through every column and row of the map
        xPos = 0
        for j in range(height):
            if map[num] >= 1:
                pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(xPos,yPos, DISPLAY_SIZE,DISPLAY_SIZE),1) # draw the walls
            xPos += DISPLAY_SIZE
            num += 1
        yPos += DISPLAY_SIZE
# handles drawing all game objects like enemies and pickups.
def drawSprites(screen,sprites,player_x,player_y,playerAngle,center):
    global depth,FOV,SCREEN_WIDTH_ACTUAL
    for sprite in sprites: # go through every sprite
        if sprite.alive:
            positionWorldX = (sprite.x + sprite.width/2) - player_x # x position difference
            positionWorldY = (sprite.y+ sprite.width/2) - player_y # y position difference
            angleToEnemy = math.degrees(math.atan2(-positionWorldY,positionWorldX))
            angleDifference = (playerAngle-angleToEnemy) # difference in where I am looking and the angle to enemty, used for determining the x of enemy on screen
            if angleDifference >180: # clamp angles
                angleDifference -= 360
            if angleDifference <-180: # clamp angles
                angleDifference += 360
            if abs(angleDifference)>((FOV/2)+20): #  don't draw if its off-screen
                continue
            distance =  math.sqrt(positionWorldX*positionWorldX + positionWorldY*positionWorldY)
            if distance > 0:
                size = sprite.width * SCREEN_WIDTH_ACTUAL / (distance*1.9) # calculate width
                height = size * sprite.widthToHeight # calc height
                increment = (size / sprite.imageWidth) #  increment between each column
                screenX = (((angleDifference / FOV) * SCREEN_WIDTH_ACTUAL + SCREEN_WIDTH_ACTUAL / 2) # calculate where on the screen the enemy is left and right
                           -size/2)

                drawX = float(screenX) # where drawing column
                startColumn = -1 # the first column we can see the sprite
                endColumn = -1  # the last column we can see the sprite
                startPosition = screenX
                endposition = -1
                for i in range(sprite.imageWidth): # for every column in the sprite
                    # starting and ending positions of column
                    columnStart = drawX
                    columnEnd = drawX + increment
                    # make it not go off-screen
                    clamped_x = max(0, min(columnStart, SCREEN_WIDTH_ACTUAL - 1))
                    index = max(0, min(int((clamped_x / SCREEN_WIDTH_ACTUAL) * len(depth)), len(depth) - 1))

                    if 0 <= columnStart < SCREEN_WIDTH_ACTUAL and distance < depth[index-1]: # if the column is on the screen and there are no walls in front of it
                        # update the starting and ending columns of the sprite
                        if startColumn == -1:
                            startColumn = i
                            startPosition = columnStart
                        endColumn = i
                        endPosition = columnEnd

                    drawX = columnEnd
                if endColumn != -1:

                    if sprite.type ==1: # if it is an enemy
                        width = endPosition - startPosition
                        imageRect = pygame.Rect(startPosition, 400 - int((height/2)*0.65), width, int(height)) # have it centered so it goes in center of the screen when get closer
                        tempImage = sprite.getArea(startColumn, endColumn, imageRect)
                        screen.blit(tempImage, imageRect)

                        # draw its health information
                        font = pygame.font.Font(None, 40)
                        textSurface = font.render(
                            "Health: %d/%d" % (sprite.health, sprite.maxHealth), True, (255, 255, 255))

                        scaleText = width/textSurface.get_width()
                        text_rect = pygame.Rect(startPosition, (400 - int((height / 2) * 0.65))-textSurface.get_height()*scaleText, width, textSurface.get_height()*scaleText)
                        textSurface2 = pygame.transform.scale(textSurface,  (text_rect.width, text_rect.height))
                        screen.blit(textSurface2, text_rect)
                    else: # if it is a pickup
                        width = endPosition - startPosition
                        imageRect = pygame.Rect(startPosition, 400+ int(height), width, int(height)) # make it go to the bottom of the screen, not at eye-level
                        tempImage = sprite.getArea(startColumn, endColumn, imageRect)
                        screen.blit(tempImage, imageRect)

# controls how and where the enemies move, and the logic for coins and health pickups
def enemyAi(sprites, player_x, player_y, map, mapWidth, screen, player,pickupSound,healSound,moved,drawPath):
    for sprite in sprites:
        if sprite.type == 1: # if an enemy
            if math.dist((player_x,player_y), (sprite.x, sprite.y)) <1500 and sprite.alive: #  if is in the map and alive (could tweak that value to have it only follow you when in range)
                if math.dist((player_x, player_y), (sprite.x, sprite.y)) > 40:
                    # path = pathfinding(sprite,player_x,player_y,mapWidth,map,screen)
                    path = sprite.path
                    open = sprite.open
                    closed = sprite.closed
                    if sprite.path == 0 or moved: # if does not have a path to the player, or the player has moved meaning that a new path must be made
                        # update all the lists of squares with the outputs of pathfinding
                        outputs = pathfinding(sprite,player_x,player_y,mapWidth,map,screen)
                        sprite.open = outputs[1]
                        sprite.closed = outputs[2]
                        sprite.path = outputs[0]
                        path = sprite.path
                        open = sprite.open
                        closed = sprite.closed

                    if drawPath: # draw the path of the enemies on the minimap
                        for square in open + closed:
                            squarePos = (((square[1] % mapWidth) * DISPLAY_SIZE),
                                         ((square[1] // mapWidth) * DISPLAY_SIZE))
                            if square in open:
                                pygame.draw.rect(screen, (0, 255, 0),
                                                 (squarePos[0], squarePos[1], DISPLAY_SIZE, DISPLAY_SIZE))
                            else:
                                pygame.draw.rect(screen, (155, 155, 155),
                                                 (squarePos[0], squarePos[1], DISPLAY_SIZE, DISPLAY_SIZE))
                        for square in path:
                            squarePos = (((square % mapWidth) * DISPLAY_SIZE),
                                         ((square // mapWidth) * DISPLAY_SIZE))
                            pygame.draw.rect(screen, (255, 0, 255),
                                             (squarePos[0], squarePos[1], DISPLAY_SIZE, DISPLAY_SIZE))
                    sprite.update()
                    speed = sprite.speed
                    # have 8 points 2 on each side
                    # to check and make sure that it's not colliding with anything
                    checkForwardXTop = ((sprite.x * SCALE) + sprite.drawWidth + speed, sprite.y * SCALE)
                    checkForwardXBottom = ((sprite.x * SCALE) + sprite.drawWidth + speed, (sprite.y * SCALE) + sprite.drawWidth)
                    checkForwardYRight =  ((sprite.x * SCALE) + sprite.drawWidth, (sprite.y * SCALE) + sprite.drawWidth + speed)
                    checkForwardYLeft = ((sprite.x * SCALE), (sprite.y * SCALE) + sprite.drawWidth + speed)
                    checkBackwardXBottom = ((sprite.x * SCALE) - speed, (sprite.y * SCALE) + sprite.drawWidth)
                    checkBackwardXTop = ((sprite.x * SCALE) - speed, (sprite.y * SCALE))
                    checkBackwardYLeft = ((sprite.x * SCALE), (sprite.y * SCALE) - speed)
                    checkBackwardYRight = ((sprite.x * SCALE) + sprite.drawWidth, (sprite.y * SCALE) - speed)

                    if len(path) > 0 and int(int(sprite.y / TILE_SIZE) * mapWidth + int(sprite.x/ TILE_SIZE)) == path[0]: # if enemy in closest sqaure in path, delete that square
                        del path[0]
                    if len(path) > 0: # set the target position of where to aim to
                        squarePos = ((path[0] % mapWidth) * TILE_SIZE , (path[0] // mapWidth) * TILE_SIZE)
                    else: # if really close to the player, just aim for the player
                        squarePos = ((player_x) , (player_y))

                    # + 25 to aim in the center of the squares
                    # go up or down and left or right based on relative position to its target point
                    if squarePos[0]+25 > sprite.x and map[int(int(checkForwardXTop[1] / DISPLAY_SIZE) * mapWidth + int(checkForwardXTop[0] / DISPLAY_SIZE))] == 0 and map[int(int(checkForwardXBottom[1] / DISPLAY_SIZE) * mapWidth + int(checkForwardXBottom[0] / DISPLAY_SIZE))] == 0:
                        sprite.x += speed
                    if squarePos[0]+25 < sprite.x and map[int(int(checkBackwardXTop[1] / DISPLAY_SIZE) * mapWidth + int(checkBackwardXTop[0] / DISPLAY_SIZE))] == 0 and map[int(int(checkBackwardXBottom[1] / DISPLAY_SIZE) * mapWidth + int(checkBackwardXBottom[0] / DISPLAY_SIZE))] == 0:
                        sprite.x -= speed
                    if squarePos[1]+25 > sprite.y and map[int(int(checkForwardYLeft[1] / DISPLAY_SIZE) * mapWidth + int(checkForwardYLeft[0] / DISPLAY_SIZE))] == 0 and map[int(int(checkForwardYRight[1] / DISPLAY_SIZE) * mapWidth + int(checkForwardYRight[0] / DISPLAY_SIZE))] == 0:
                        sprite.y += speed
                    if squarePos[1]+25 < sprite.y and map[int(int(checkBackwardYLeft[1] / DISPLAY_SIZE) * mapWidth + int(checkBackwardYLeft[0] / DISPLAY_SIZE))] == 0 and map[int(int(checkBackwardYRight[1] / DISPLAY_SIZE) * mapWidth + int(checkBackwardYRight[0] / DISPLAY_SIZE))] == 0:
                        sprite.y -= speed
                else: # if really close, do damage to the player
                    player.takeDamage(0.5)
        if sprite.type == 2:
            if math.dist((player_x,player_y), (sprite.x, sprite.y)) < 25 and sprite.alive: # if the coin is really close to the player and is active
                # add coins, and play sound
                pickupSound.play()
                player.coins += 25
                sprite.alive = False
                sprites.remove(sprite)

        if sprite.type == 3: # health drop
            if math.dist((player_x, player_y), (sprite.x, sprite.y)) < 25 and sprite.alive:
                healSound.play()
                player.health += int(player.maxHealth/10) # add a tenth of the health
                if player.health > player.maxHealth: # make sure it doesn't go above the maximum health
                    player.health = player.maxHealth
                sprite.alive = False
                sprites.remove(sprite)
# this is responsible for spawining all the waves in
def wavesInnit(sprites,enemies,wave,freeSpaces,mapWidth,image,screen):
    for i in range(wave): # for each wave number spawn in an enemy
        space  = random.choice(freeSpaces)
        posY = (space // mapWidth) * TILE_SIZE
        posX = (space% mapWidth) * TILE_SIZE
        enemy = Enemy(1,True,posX,posY,30,image,100,SCALE,0.5+ wave/4) # speed increases with every wave
        sprites.append(enemy)
        enemies.append(enemy)
        freeSpaces.remove(space) # so there is not two enemies in the same place
def drawHUD(player,screen,wave): # draws all the ui
    font = pygame.font.Font(None, 30)
    text_surface = font.render(
        "Health: %d/%d" % (player.health, player.maxHealth), True, (255, 255, 255))
    text_rect = text_surface.get_rect()
    text_rect.x = 0
    text_rect.y = 770
    screen.blit(text_surface, text_rect)
    text_surface = font.render(
        "Coins:%d" % player.coins, True, (255, 255, 255))
    text_rect = text_surface.get_rect()
    text_rect.x = 900
    text_rect.y = 770
    screen.blit(text_surface, text_rect)
    text_surface = font.render(
        "Wave:%d" % wave, True, (255, 255, 255))
    text_rect = text_surface.get_rect()
    text_rect.x = 900
    text_rect.y = 740
    screen.blit(text_surface, text_rect)
def upgradeUI(inMenu,player,screen,enemies): # This controls the shop
    global mouseSwitch
    menuWidth = 800
    menuHeight = 600
    pygame.draw.rect(screen,(150,150,150), pygame.rect.Rect(500 - menuWidth/2,400-menuHeight/2,menuWidth,menuHeight))
    mousePos = pygame.mouse.get_pos()
    buttonWidth = 150
    startY = 150
    startX = 125
    font = pygame.font.Font(None, 30)
    buttonRects = []
    for item in shop: # print the descriptions for each item in the shop
        text_surface = font.render(
            "%s" % item["Name"], True, (0, 0, 0))
        text_rect = text_surface.get_rect()
        text_rect.x = int(startX + buttonWidth/2 - text_rect.width/2)
        text_rect.y = startY - 30
        screen.blit(text_surface, text_rect)
        buttonRects.append(pygame.rect.Rect(startX, startY, buttonWidth, 30))
        pygame.draw.rect(screen, (0, 0, 0), pygame.rect.Rect(startX, startY - 35, 150, 150), 1)
        if not item["Current level"] == len(item["Levels"])-1:
            pygame.draw.rect(screen, (255, 255, 255), pygame.rect.Rect(startX, startY, buttonWidth, 30))

            text_surface = font.render(
                "%.1f -> %.1f" % (item["Levels"][item["Current level"]], item["Levels"][item["Current level"]+1]), True, (0, 0, 0))
            text_rect = text_surface.get_rect()
            text_rect.x = int(startX + buttonWidth / 2 - text_rect.width / 2)
            text_rect.y = startY + 60
            screen.blit(text_surface, text_rect)
            text_surface = font.render(
                "BUY", True, (0, 0, 0))
            text_rect = text_surface.get_rect()
            text_rect.x = int(startX + buttonWidth / 2 - text_rect.width / 2)
            text_rect.y = startY + 5
            screen.blit(text_surface, text_rect)
            text_surface = font.render(
                "$%d" % item["Costs"][item["Current level"]], True, (0, 0, 0))
            text_rect = text_surface.get_rect()
            text_rect.x = int(startX + buttonWidth/2 - text_rect.width/2)
            text_rect.y = startY + 90
            screen.blit(text_surface, text_rect)
            text_surface = font.render(
                "Level %d" % item["Current level"], True, (0, 0, 0))
            text_rect = text_surface.get_rect()
            text_rect.x = int(startX + buttonWidth / 2 - text_rect.width / 2)
            text_rect.y = startY + 30
            screen.blit(text_surface, text_rect)

        else:
            text_surface = font.render(
                "%.1f" % item["Levels"][item["Current level"]],
                True, (0, 0, 0))
            text_rect = text_surface.get_rect()
            text_rect.x = int(startX + buttonWidth / 2 - text_rect.width / 2)
            text_rect.y = startY
            screen.blit(text_surface, text_rect)
            text_surface = font.render(
                "Max Level %d" % item["Current level"], True, (0, 0, 0))
            text_rect = text_surface.get_rect()
            text_rect.x = int(startX + buttonWidth / 2 - text_rect.width / 2)
            text_rect.y = startY + 30
            screen.blit(text_surface, text_rect)
        startX += 200
        if startX > 725:
            startX = 125
            startY +=200

    if len(enemies) == 0:
        pygame.draw.rect(screen, (255, 255, 255), pygame.rect.Rect(580, 600, 300, 80))
        font = pygame.font.Font(None, 40)
        text_surface = font.render(
            "GO TO NEXT WAVE", True, (0, 0, 0))
        text_rect = text_surface.get_rect()
        text_rect.x = 600
        text_rect.y = 625
        screen.blit(text_surface, text_rect)
        buttonRects.append(pygame.rect.Rect(580, 600, 300, 80))

    if  pygame.mouse.get_pressed()[0] and mouseSwitch: # if has pressed the button, used to stop buying something for every frame it is pressed
        for i in range(len(buttonRects)):
            if len(enemies) == 0 and i == len(buttonRects)-1: # if the player presses the "next wave" button return true
                if buttonRects[i].collidepoint(mousePos):
                    return True
            else:
                # if has the money and is clicking on it, and can go up a level than increase current level and reduce money
                if not  shop[i]["Current level"] == len(shop[i]["Levels"])-1 and buttonRects[i].collidepoint(mousePos) and  player.coins >= shop[i]["Costs"][shop[i]["Current level"]]:
                    player.coins -= shop[i]["Costs"][shop[i]["Current level"]]
                    shop[i]["Current level"] += 1

        mouseSwitch = False
    if not pygame.mouse.get_pressed()[0]:# handles the switching logic
        mouseSwitch = True
    return False

# This controls the pathfinding for the enemy
# This uses A*  pathfinding with diagonal pathfinding distance (8-directional)
def pathfinding(enemy, player_x, player_y, mapwidth, map,screen):
    playerSquare = int(int(player_y/TILE_SIZE) * mapwidth + int(player_x/TILE_SIZE)) # the goal square
    enemySquare = int(int(enemy.y/TILE_SIZE) * mapwidth + int(enemy.x/TILE_SIZE)) # the starting point
    open = []
    closed = []
    # f cost , square index, parent index, g cost, h cost
    open.append([0,enemySquare,enemySquare,0,0])
    # Adjacent squares are the current square:
    # +1,-1,+20,-20,+20 -1, +20 +1, -20-1,-20+1
    while len(open) != 0:
        open.sort()
        currentSquare = open.pop(0)
        closed.append(currentSquare)
        # This represents all adjacent squares
        # don't need to worry about if is outside the map because surrounded on all sides with walls
        neighbors = [[currentSquare[1]-1,currentSquare[1]], [currentSquare[1]+1,currentSquare[1]], [currentSquare[1]-20,currentSquare[1]], [currentSquare[1]+20,currentSquare[1]], [currentSquare[1]-1-20,currentSquare[1]], [currentSquare[1]+1-20,currentSquare[1]], [currentSquare[1]-1+20,currentSquare[1]], [currentSquare[1]+1+20,currentSquare[1]]]
        neighborNum = -1
        for neighbor in neighbors: # go through the neighbors of the current square
            neighborNum += 1
            if neighbor[0] == playerSquare: # if it is the goal square
                parent = neighbor[1]
                path = []
                path.append(neighbor[0])
                while path[-1] != enemySquare: # go through back through the parents of this square until we get to the start square to find the optimal path
                    for square in closed:

                        if square[1] == parent:
                            path.append(square[1])
                            parent = square[2]

                path.reverse()
                return path,open,closed # return the path, the open, and closed (the open and closed is used only to draw them on the mini-map)


            else:
                if neighborNum > 4: # Use diagonal distance which is sqrt of 2
                    gCost = currentSquare[3] + math.sqrt(2)
                else:
                    gCost = currentSquare[3] + 1 # straight distance
                neighborSquarePosition = (int((neighbor[0] % mapwidth) * TILE_SIZE), int((neighbor[0] // mapwidth) * TILE_SIZE))
                # hCost = math.dist(neighborSquarePosition,(int(player_x/TILE_SIZE)*TILE_SIZE, int(player_y/TILE_SIZE) * TILE_SIZE)) This is the HCost if we were using euclidian distance, which we aren't so we use the diagonal distance
                dx = abs(int(player_x/TILE_SIZE)*TILE_SIZE - neighborSquarePosition[0])
                dy = abs(int(player_y/TILE_SIZE)*TILE_SIZE - neighborSquarePosition[1])
                hCost = (1 * (dx + dy) + (math.sqrt(2) -2  * 1) * min(dx, dy))/TILE_SIZE # diagonal distance
                fCost = gCost + hCost
                skipThis = False
                if map[int(neighbor[0])] == 1: # skip if is in a wall
                    continue
                for square in open:
                    # if square[1] == neighbor[0] and square[0] < fCost:
                    if square[1] == neighbor[0]:
                        if fCost < square[0]: # update if this path is more efficient
                            # print("found a better way!")
                            square[0] =  fCost
                            square[2] = currentSquare[1]
                            square[3] = gCost
                        skipThis = True # skip if already calculated
                        break
                if skipThis:
                    continue
                skipThis = False
                for square in closed:
                    # if square[1] == neighbor[0] and square[0] < fCost:
                    if square[1] == neighbor[0]: # if already calculated
                        skipThis = True
                        break
                if skipThis:
                    continue
                else:
                    # print([fCost,neighbor[0], neighbor[1], gCost, hCost])
                    open.append([fCost,neighbor[0], neighbor[1], gCost, hCost])

def drawDeathScreen(score,screen): # draws the game over screen
    # draws Score, death message and how to play again
    screen.fill((0,0,0))
    font = pygame.font.Font(None, 100)
    text_surface = font.render(
        "YOU DIED", True, (255, 0, 0)) # elden ring / dark souls/bloodborne/ sekiro reference
    text_rect = text_surface.get_rect()
    text_rect.x = screen.get_width()/2 - text_rect.width/2
    text_rect.y = 50
    screen.blit(text_surface, text_rect)
    font = pygame.font.Font(None, 100)
    text_surface = font.render(
        "Score: %d" % score, True, (255, 255, 255))
    text_rect = text_surface.get_rect()
    text_rect.x = screen.get_width()/2 - text_rect.width/2
    text_rect.y = 150
    screen.blit(text_surface, text_rect)
    font = pygame.font.Font(None, 100)
    text_surface = font.render(
        "Press R to Restart", True, (255, 255, 255))
    text_rect = text_surface.get_rect()
    text_rect.x = screen.get_width()/2 - text_rect.width/2
    text_rect.y = 250
    screen.blit(text_surface, text_rect)
    drawLeaderboard(screen)

# reads the leaderboard file and extracts every entry and puts into a dictionary
# I am reusing a lot of these systems from my last game
def readScores():
    handle = open('leaderboard', 'r')
    scores = []
    for line in handle:
        line = line.strip()
        scores.append({"User": line[:line.find('#')], "score": int(line[line.find("#")+1:])})
    handle.close()
    return scores # returns the list

# writes the new score to the file
def writeScores(score):
    scores = readScores()
    scores.append({"User": __User__, "score": score})
    # sorts the scores by highest score
    scores.sort(key=lambda x: x["score"], reverse=True) # i love lambda functions
    handle = open('leaderboard', 'w')
    for entry in scores: # writes them back into the file
        handle.write(entry["User"] + "#" + str(entry["score"])+"\n")
    handle.close()

# draws the top ten scores
def drawLeaderboard(screen):
    font = pygame.font.Font(None, 32)
    y = 350
    scores = readScores()
    for i in range(10):
        if len(scores) <= i:
            break
        if i == 0:
            text_surface = font.render(str(i + 1) + " " + scores[i]["User"] + "  " + str(scores[i]["score"]), True,
                                       (255, 255, 0), 0)
        elif i ==1:
            text_surface = font.render(str(i + 1) + " " + scores[i]["User"] + "  " + str(scores[i]["score"]), True,
                                       (195, 195, 195), 0)
        elif i ==2:
            text_surface = font.render(str(i + 1) + " " + scores[i]["User"] + "  " + str(scores[i]["score"]), True,
                                       (205, 127, 50), 0)
        else:
            text_surface = font.render(str(i+1)+" "+scores[i]["User"] + "  " + str(scores[i]["score"]), True, (255, 255, 255),0)
        text_rect = text_surface.get_rect()
        text_rect.y = y
        text_rect.x = screen.get_width()/2 - text_rect.width/2
        y += 32
        screen.blit(text_surface, text_rect)
def main():
    pygame.init()
    running = True
    map = [ # this is the map of the whole game. 1 = wall, 0 = empty space
        1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,
        1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1,
        1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1,
        1,0,0,0,0,0,1,0,0,0,0,1,0,0,0,1,0,0,0,1,
        1,1,1,1,0,0,1,0,0,0,0,1,0,1,1,1,1,1,0,1,
        1,0,0,0,0,0,1,0,0,0,0,1,0,0,0,0,0,0,0,1,
        1,0,0,0,0,0,1,0,0,0,0,1,0,0,0,0,0,1,0,1,
        1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1,0,1,
        1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,0,1,
        1,1,1,0,0,1,1,0,0,1,1,1,1,1,1,0,1,1,0,1,
        1,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1,
        1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
        1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,0,1,1,1,
        1,1,1,0,1,1,0,1,1,1,1,1,0,0,0,0,0,0,0,1,
        1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
        1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,
        1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,1,1,1,0,1,
        1,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,
        1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1,
        1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1

    ]
    freeSpaces = []
    for i in range(len(map)):
        if map[i] == 0:
            freeSpaces.append(i) # this is used so we can know where the enemies can spawn

    clock = pygame.time.Clock()
    mapWidth = math.sqrt(len(map))
    mapHieght = math.sqrt(len(map))
    screen = pygame.display.set_mode((1000, 800)) # start up the screen
    playerAngle = 0 # where the player is looking
    player_x, player_y = TILE_SIZE + 10, TILE_SIZE + 10 # set up initial player position
    player = Player(True, player_x, player_y, int(TILE_SIZE/2),100,SCALE,17) # init player class
    playerTile = int(int(player_y/TILE_SIZE) * mapWidth + int(player_x/TILE_SIZE)) # the tile the player is in
    skeleton = pygame.image.load('skeleton.png') # skeleton image made by flint
    coinSprite = pygame.image.load('coinSprite.png')# coin image from online
    healthPickupSprite = pygame.image.load('healthPickup.png') # health pickup image made by me
    wallTexture = pygame.image.load('WallTexture4.png') # wall texture image made by me
    enemies = [] # a list of all enemies

    # loading all the sounds
    # These were all made by me in a program called "bfxr"
    # https: // www.bfxr.net
    damageSound = pygame.mixer.Sound('damage.wav')
    deathSound = pygame.mixer.Sound('death.wav')
    fireReadySound = pygame.mixer.Sound('fireReady.wav')
    shootSound = pygame.mixer.Sound("shoot.wav")
    pickupSound = pygame.mixer.Sound('pickup.wav')
    healSound = pygame.mixer.Sound('heal.wav')

    pygame.mixer.init() # init sound
    sprites = [] # list of all the sprites
    currentBowTime = 0 # how much time since the player has been pulling back the bow

    afterFireTime = 0 # controls if player can shoot again
    played = False # whether the sound has been played for if the arrow hits an enemy
    wave = 1 # which wave it is
    inMenu = False # whether in a shop
    canAccessShop = False # while not enemies on the map
    menuSwitch = True # don't repeatedly open and close the shop by pressing tab
    wavesInnit(sprites,enemies,wave,freeSpaces,mapWidth,skeleton,screen) # start wave
    score = 0 # set up score

    addedScore = False
    # enable this if you want it to display either the pathfinding or the rays
    drawRayPositions=False
    drawPathfindingPath = False
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                # running = False
                running = False
        if player.alive:  # main loop
            addedScore = False
            requiredBowTime = (len(player.pullBackAnim)) * player.pullBackTime # amount necessary to charge the bow up
            if len(enemies) == 0: # If there are no enemies, allow access to the shop
                canAccessShop = True
            key = pygame.key.get_pressed()  # get inputs
            sprites.sort(key=lambda x: math.dist((player_x, player_y), (x.x, x .y)), reverse=True) # use a lambda function to order the sprites by distance
            # this is so we can draw the closest enemies last and figure out which enemy the arrow hit
            screen.fill((0, 0, 0))
            playerPosX = player_x*SCALE # pos in display size
            playerPosY = player_y*SCALE
            checkDistance  = shop[0]["Levels"][shop[0]["Current level"]] # this is essentially the speed
            # checks if the space of the position + or minus the speed is free, if so can move there
            checkForwardY = (player_y*SCALE-math.sin(math.radians(playerAngle)) * checkDistance)
            checkForwardX = (player_x*SCALE + math.cos(math.radians(playerAngle))* checkDistance)
            checkRightX = player_x*SCALE + math.cos(math.radians(playerAngle-90)) * checkDistance
            checkRightY = player_y*SCALE - math.sin(math.radians(playerAngle-90)) * checkDistance
            checkLeftX = player_x*SCALE + math.cos(math.radians(playerAngle+90)) * checkDistance
            checkLeftY = player_y*SCALE - math.sin(math.radians(playerAngle+90)) * checkDistance
            checkBackX = player_x*SCALE + math.cos(math.radians(playerAngle)) * - checkDistance
            checkBackY = player_y*SCALE - math.sin(math.radians(playerAngle)) * - checkDistance
            if not inMenu: # only get these inputs if not in the shop
                if key[pygame.K_LEFT]: # look left by changing player angle
                    playerAngle += 1.5
                    if playerAngle > 360:
                        playerAngle -= 360
                if key[pygame.K_RIGHT]: # look right by changing player angle
                    playerAngle -= 1.5
                    if playerAngle < 0:
                        playerAngle += 360
                if key[pygame.K_w]:
                    if map[int(int(playerPosY/DISPLAY_SIZE) * mapWidth + int(checkForwardX/DISPLAY_SIZE))] == 0: # if the x position + speed is clear move in the x
                        player_x += math.cos(math.radians(playerAngle)) * checkDistance
                    if map[int(int(checkForwardY/DISPLAY_SIZE) * mapWidth + int(playerPosX/DISPLAY_SIZE))] == 0: # if the y position + speed is clear move in the y
                        player_y -= math.sin(math.radians(playerAngle)) * checkDistance
                    # this means that the player can "slide" along walls and not just collide into them and not be able to move
                if key[pygame.K_s]:
                    # old_x, old_y = player_x, player_y  # snapshot before
                   if map[int(int(playerPosY/DISPLAY_SIZE)*mapWidth+int(checkBackX/DISPLAY_SIZE))] == 0:
                        player_x -= math.cos(math.radians(playerAngle)) * checkDistance
                   if map[int(int(checkBackY/DISPLAY_SIZE)*mapWidth+ int(playerPosX/DISPLAY_SIZE))] == 0:
                    player_y += math.sin(math.radians(playerAngle)) * checkDistance
                if key[pygame.K_d]:
                    if map[int(int(playerPosY/DISPLAY_SIZE)*mapWidth+ int(checkRightX/DISPLAY_SIZE))] == 0:
                        player_x -= math.cos(math.radians(playerAngle+90)) * checkDistance
                    if map[int(int(checkRightY/DISPLAY_SIZE)*mapWidth+ int(playerPosX/DISPLAY_SIZE))] == 0:
                        player_y += math.sin(math.radians(playerAngle+90)) * checkDistance
                if key[pygame.K_a]:
                    if map[int(int(playerPosY/DISPLAY_SIZE)*mapWidth+ int(checkLeftX/DISPLAY_SIZE))] == 0:
                        player_x -= math.cos(math.radians(playerAngle - 90)) * checkDistance
                    if map[int(int(checkLeftY/DISPLAY_SIZE)*mapWidth+ int(playerPosX/DISPLAY_SIZE))] == 0:
                        player_y += math.sin(math.radians(playerAngle - 90)) * checkDistance
                if key[pygame.K_SPACE]: # begin firing time
                    if afterFireTime < 0: # if is able to start firing
                        currentBowTime += 1 # increase amount of time pulled back
                        player.startPullBackAnim() # select pullback anim
                        if currentBowTime >= requiredBowTime:
                            if not played:
                                fireReadySound.play() # play the sound that indicates it is ready
                                played = True
                            currentBowTime = requiredBowTime
                else:
                    played = False
                    if currentBowTime == requiredBowTime:# if released space and is fully charged up
                        shootSound.play() # play sound
                        afterFireTime = len(player.releaseAnim) * player.releaseTime # time equals amount of time for the firing anim to play
                        player.startReleaseAnim() # change active anim
                        enemiesRev = enemies
                        enemiesRev.reverse()
                        for enemy in enemiesRev: # reverse the list so that hit detects on the closest enemy to the player
                            collision = []
                            collision = enemy.scaleRect.clipline((playerAngleRay[0][0], playerAngleRay[0][1]), # check if there is a collision for each enemy
                                                                  (playerAngleRay[1][0], playerAngleRay[1][1]))

                            if collision:
                                if enemy.alive:
                                    if enemy.damage(player.damage): # cause damage to the enemy (returns whether killed or not)
                                        # if enemy is killed
                                        randomNum = random.randint(0,100) # decides whether to spawn a health drop
                                        if randomNum <= shop[3]["Levels"][shop[3]["Current level"]]:
                                            sprites.append(HealthPickup(3, True, enemy.x+10, enemy.y+10, 20, healthPickupSprite, SCALE)) # add health drop
                                        sprites.append(Coin(2, True, enemy.x, enemy.y, 20, coinSprite, SCALE)) # adds a coin
                                        deathSound.play()# plays sound
                                        # get rid of the enemy
                                        sprites.remove(enemy)
                                        enemies.remove(enemy)
                                        score += 1 # add score

                                    else:
                                        damageSound.play() # if didn't die, play the hit sound

                                break # can only hit one enemy
                    else:
                        if player.activeInText == "pullback": # reset bow to idle if released to early
                            player.startIdle()
                    currentBowTime = 0
            if key[pygame.K_TAB] and menuSwitch and canAccessShop: # open the shop
                if inMenu:
                    inMenu = False
                else:
                    inMenu = True
                menuSwitch = False
            if not key[pygame.K_TAB]:
                menuSwitch = True
            # update the players position with the new movement
            player.x = int(player_x)
            player.y = int(player_y)
            player.rect.clamp_ip(pygame.Rect(0,0,TILE_SIZE*mapWidth,TILE_SIZE*mapWidth)) # keep player inside the map (doesn't really matter because surrounded on all sides by walls)
            oldTile = playerTile # check if the player has moved
            playerTile = int(int(player_y/TILE_SIZE) * mapWidth + int(player_x/TILE_SIZE))
            if playerTile != oldTile:
                moved = True # if moved, the enemies need to generate a new path
            else:
                moved = False
            center = (player_x + player.width/2, player_y + player.width/2) # player center
            pygame.draw.rect(screen, (90,45,0), pygame.Rect(0, 400, 1000, 600)) # draw the floor
            pygame.draw.rect(screen, (40,40,40), pygame.Rect(0, 0, 1000, 400))# draw the ceiling
            drawRays(playerAngle, screen, player_x, player_y, center, map,wallTexture) # draw the first person view
            drawMap(map, screen)# draws the map
            afterFireTime -= 1 # updates the timer
            # updates the playes stats and also the frame of the bow
            player.update(shop[1]["Levels"][shop[1]["Current level"]],shop[2]["Levels"][shop[2]["Current level"]],shop[4]["Levels"][shop[4]["Current level"]])

            # this draws a line of where the player is looking for clarity
            pygame.draw.line(screen, (0, 255, 255), (player.x* SCALE, player.y*SCALE),((player.x*SCALE) + math.cos(math.radians(playerAngle)) * 100,
                (player.y* SCALE) - math.sin(math.radians(playerAngle)) * 100),1)

            # adds the enemy ai
            enemyAi(sprites,player_x,player_y,map,mapWidth,screen,player, pickupSound,healSound,moved,drawPathfindingPath)

            #draws the player on the minimap
            pygame.draw.rect(screen, (255, 255, 255), player.scaleRect)

            # draws all the enemy and pickup sprites
            drawSprites(screen,sprites,player_x,player_y,playerAngle,center)

            for sprite in sprites: # draws the game objects on the map
                if sprite.alive:
                    if sprite.type == 1:
                        if shop[5]["Current level"] == 1:
                            # if has the show enemies upgrade, show them on the map
                            pygame.draw.rect(screen,  (255,0,0), sprite.scaleRect)
                    elif sprite.type == 2:
                        # draws the coins
                        pygame.draw.rect(screen, (255, 255, 0), sprite.scaleRect)
                    else:
                        # draws the health pickups
                        pygame.draw.rect(screen, (0, 255, 0), sprite.scaleRect)

            # draws the crosshair to know where you are aiming
            pygame.draw.rect(screen, (255, 0, 0), pygame.rect.Rect(498, 398, 4,4))

            # draws the bow image
            player.drawBow(pygame.rect.Rect(250, 455, 500,500), screen)

            # if is in the shop, draw the shop
            if inMenu:
                if upgradeUI(inMenu,player,screen,enemies):
                    # if the player has selected to move on to the next wave
                    wave += 1
                    wavesInnit(sprites,enemies,wave,freeSpaces,mapWidth,skeleton,screen)
                    inMenu = False
            drawHUD(player,screen,wave) # draw the player information
            if drawRayPositions: # draw the rays if enabled
                for i in range(len(DRAWINGTHERAYS)):
                    if i == NUM_RAYS // 2:
                        pygame.draw.line(screen, (255, 0, 0), DRAWINGTHERAYS[i][0], DRAWINGTHERAYS[i][1], 1)
                    else:
                        pygame.draw.line(screen, (0, 255, 0),  DRAWINGTHERAYS[i][0], DRAWINGTHERAYS[i][1], 1)

        else:# the player is dead
            if not addedScore:
                addedScore = True
                writeScores(score)

            drawDeathScreen(score,screen) # draws the death screen
            key = pygame.key.get_pressed()  # get inputs
            if key[pygame.K_r]: # restarts the game
                # restarts alls of the values to what they are originally
                score = 0
                player.alive = True
                player.health = 100
                player.coins = 0

                enemies.clear()
                sprites.clear()
                playerAngle = 0

                player_x, player_y = TILE_SIZE + 10, TILE_SIZE + 10
                currentBowTime = 0

                afterFireTime = 0
                played = False
                wave = 1
                inMenu = False
                canAccessShop = False
                menuSwitch = True
                wavesInnit(sprites, enemies, wave, freeSpaces, mapWidth, skeleton, screen)
                for item in shop: # resets the upgrades back to original
                    item["Current level"] = 0
        pygame.display.flip()  # drawRayPositions the display
        clock.tick(60)  # framerate

if __name__ == "__main__": # main entry loop
    main()