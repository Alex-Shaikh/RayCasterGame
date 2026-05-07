import random
from cmath import sqrt

import pygame
import math



from Enemy import Enemy
from Player import Player
from Coin import Coin
from HealthPickup import HealthPickup
TILE_SIZE =50
DISPLAY_SIZE = 10
SCALE =DISPLAY_SIZE / TILE_SIZE
# oldDifference = 0
depth = []
SCREEN_HEIGHT = 800
SCREEN_WIDTH_ACTUAL = 1000
SCREEN_WIDTH_TEMP =1000
FOV=66
NUM_RAYS = 500
playerAngleRay = []
mouseSwitch = True
DRAWINGTHERAYS = []
shop = [
    {
        "Name": "Player Speed",
        "Current level": 0,
        "Levels": [1.5,2.0,2.5,3.0,3.5,4.0] ,
        "Costs": [5, 10, 20, 30, 50]
    },
    {
        "Name": "Shoot Speed",
        "Current level": 0,
        "Levels": [54,48,36,24,12,6] ,
        "Costs": [5, 15, 20, 30, 50]
    },
    {
        "Name": "Damage",
        "Current level": 0,
        "Levels": [17,20,25,35,50,100],
        "Costs": [5, 15, 30, 50, 100]
    },
    {
        "Name": "Health Drops",
        "Current level": 0,
        "Levels": [0,5,10,20,30,50],
        "Costs": [5, 15, 30, 50,150]
    },
    {
        "Name": "Max Health",
        "Current level": 0,
        "Levels": [100, 125, 150, 175, 200, 250],
        "Costs": [5, 15, 30, 50, 100]
    },
    {
        "Name": "Show Enemies",
        "Current level": 0,
        "Levels": [False,True],
        "Costs": [10]
    }

]
def drawRays(playerAngle, screen, player_x, player_y, center, map,wallTexture ):
    global depth, FOV, NUM_RAYS, playerAngleRay,DRAWINGTHERAYS
    DRAWINGTHERAYS = []
    RAY_INCREMENT = FOV / (NUM_RAYS - 1)
    START_OFFSET = (NUM_RAYS // 2) * RAY_INCREMENT
    MAP_WIDTH = int(math.sqrt(len(map)))
    MAP_HEIGHT = MAP_WIDTH
    startVerticalLineX = 1000 #  ray inrement ?

    depth = []
    for i in range(NUM_RAYS):
        tempAngle = playerAngle - START_OFFSET + (i * RAY_INCREMENT)
        pos_x = player_x/ TILE_SIZE
        pos_y = player_y / TILE_SIZE
        map_x = int(pos_x)
        map_y = int(pos_y)
        ray_dx = math.cos(math.radians(tempAngle))
        ray_dy =- math.sin(math.radians(tempAngle))
        if ray_dx > 0:
            step_x = 1
            side_dist_x = (map_x + 1 - pos_x) / ray_dx
        elif ray_dx < 0:
            step_x = -1
            side_dist_x = (pos_x - map_x) / abs(ray_dx)
        else:  # ray_dx == 0
            step_x = 0
            side_dist_x = float('inf')

        if ray_dy > 0:
            step_y = 1
            side_dist_y = (map_y + 1 - pos_y) / ray_dy
        elif ray_dy < 0:
            step_y = -1
            side_dist_y = (pos_y - map_y) / abs(ray_dy)
        else:
            step_y = 0
            side_dist_y = float('inf')

        delta_dist_x = float('inf') if ray_dx == 0 else abs(1 / ray_dx)
        delta_dist_y = float('inf') if ray_dy == 0 else abs(1 / ray_dy)

        while True:
            if side_dist_x < side_dist_y:
                side_dist_x += delta_dist_x
                map_x += step_x
                hit_vertical = True
            else:
                side_dist_y += delta_dist_y
                map_y += step_y
                hit_vertical = False
            if map_x < 0 or map_x >= MAP_WIDTH or map_y < 0 or map_y >= MAP_HEIGHT:
                rayEnd = None
                break
            wallHit = map_y * MAP_WIDTH + map_x
            if map[wallHit] >= 1:
                if hit_vertical:
                    dist = (side_dist_x - delta_dist_x) * TILE_SIZE
                    wallX = player_y + dist * ray_dy
                else:
                    dist = (side_dist_y - delta_dist_y) * TILE_SIZE
                    wallX = player_x +dist *ray_dx
                rayEnd = (
                    player_x + math.cos(math.radians(tempAngle)) * dist,
                    player_y - math.sin(math.radians(tempAngle)) * dist
                )
                depth.append(dist)
                if not playerAngle-tempAngle == 0:
                    dist = dist*math.cos(math.radians(abs(playerAngle-tempAngle)))
                if map[wallHit] == 2:
                    WALLHIEGHT = 0.4*TILE_SIZE
                else:
                    WALLHIEGHT = TILE_SIZE
                screenHeight = 400
                lineHeight = WALLHIEGHT*screenHeight/dist
                # if lineHeight > screenHeight:
                #     lineHeight = screenHeight
                color = int(255- (dist/2))
                if color > 255:
                    color = 255
                elif color < 20:
                    color = 20
                wallX = wallX % TILE_SIZE
                textureColumn = int((wallX / TILE_SIZE) * wallTexture.get_width())
                if lineHeight> screenHeight:
                    # print(textureColumn)
                    # lineHeight = screenHeight
                    # offset = (scaledColumn.get_height()-800)/2
                    # scaledColumn = scaledColumn.subsurface(pygame.Rect(0,offset,scaledColumn.get_width(),800))

                    # Calculate the visible texture portion BEFORE scaling
                    # lineHeight = screenHeight
                    offset_ratio = (lineHeight - screenHeight) / 2 /lineHeight
                    texture_start = int(offset_ratio * wallTexture.get_height())
                    texture_height = wallTexture.get_height() - (texture_start * 2)

                    # Extract visible portion from ORIGINAL texture

                    columnTexture = wallTexture.subsurface(
                        pygame.Rect(textureColumn, texture_start, 1, texture_height))

                    # Scale only to screen height, not full lineHeight
                    scaledColumn = pygame.transform.scale(columnTexture, (int(1000 / NUM_RAYS), screenHeight*2))
                    # print(scaledColumn.get_width())
                    screen.blit(scaledColumn,
                                (startVerticalLineX,0, int(1000 / NUM_RAYS), screenHeight*2))
                else:

                    columnTexture = wallTexture.subsurface(pygame.Rect(textureColumn, 0, 1, wallTexture.get_height()))
                    scaledColumn = pygame.transform.scale(columnTexture, (int(1000 / NUM_RAYS), int(lineHeight * 2)))

                # if color> 20:
                #     if not hit_vertical:
                #         pygame.draw.line(screen, (0, 0, color), (startVerticalLineX,lineHeight+400),
                #                          (startVerticalLineX,400-lineHeight), int(1000/NUM_RAYS))
                #     else:
                #         pygame.draw.line(screen, (0,0,color-20), (startVerticalLineX, lineHeight + 400),
                #                          (startVerticalLineX, 400-lineHeight), int(1000/NUM_RAYS))
                    screen.blit(scaledColumn, (startVerticalLineX, 400 - lineHeight, int(1000 / NUM_RAYS), lineHeight * 2))
                startVerticalLineX -= 1000/NUM_RAYS
                break


        if rayEnd is not None:
            displayEnd = (rayEnd[0]*SCALE, rayEnd[1]*SCALE)
            displayCenter = (player_x*SCALE, player_y*SCALE)
            if i == NUM_RAYS // 2:
                # pygame.draw.line(screen, (255, 0, 0), displayCenter, displayEnd, 1)

                playerAngleRay = [displayCenter,displayEnd]
                x= 2
            else:
                # pygame.draw.line(screen, (0, 255, 0), displayCenter, displayEnd, 1)
                x =3
            DRAWINGTHERAYS.append([displayCenter,displayEnd])

    depth.reverse()
def drawMap(map,screen):
    yPos = 0
    num = 0
    width = int(math.sqrt(len(map)))
    height = width
    for i in range(width):
        xPos = 0
        for j in range(height):

            if map[num] >= 1:
                pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(xPos,yPos, DISPLAY_SIZE,DISPLAY_SIZE),1)
            # else:
                # pygame.draw.rect(screen, (50, 50, 50), pygame.Rect(xPos,yPos,DISPLAY_SIZE,DISPLAY_SIZE),1)
            xPos += DISPLAY_SIZE
            num += 1
        yPos += DISPLAY_SIZE


def mapInnit(map):
    yPos = 0
    num = 0
    # spriteGroup = pygame.sprite.Group()
    width = int(math.sqrt(len(map)))
    rects = []
    height = width
    for i in range(10):
        xPos = 0
        for j in range(10):
            if map[num] == 1:
                # pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(yPos, xPos, 100, 100), 1)
                # tempSprite = Wall(pygame.Rect(xPos,yPos,100,100))
                # print("added")
                rects.append(pygame.Rect(xPos,yPos,TILE_SIZE,TILE_SIZE))
                # spriteGroup.add(tempSprite)
            xPos += 100
            num += 1
        yPos += 100
    return rects

def drawSprites(screen,sprites,player_x,player_y,playerAngle,center):
    global depth,FOV,SCREEN_WIDTH_TEMP
    for sprite in sprites:
        if sprite.alive:
            positionWorldX = (sprite.x + sprite.width/2) - player_x
            positionWorldY = (sprite.y+ sprite.width/2) - player_y
            angleToEnemy = math.degrees(math.atan2(-positionWorldY,positionWorldX))
            angleDifference = (playerAngle-angleToEnemy)
            # pygame.draw.line(screen, (255, 0, 0), ((player.x+player.width/2)*SCALE,(player.y+player.width/2)*SCALE),((sprite.x+10)*SCALE,(sprite.y+10)*SCALE))
            if angleDifference >180:
                angleDifference -= 360
            if angleDifference <-180:
                angleDifference += 360
            if abs(angleDifference)>((FOV/2)+20):
                # print("killed")
                continue
            distance =  math.sqrt(positionWorldX*positionWorldX + positionWorldY*positionWorldY)
            if distance > 0:
                size = sprite.width * SCREEN_WIDTH_TEMP / (distance*1.9)
                height = size * sprite.widthToHeight
                increment = (size / sprite.imageWidth)
                # print(int(increment))
                screenX = (((angleDifference / FOV) * SCREEN_WIDTH_TEMP + SCREEN_WIDTH_TEMP / 2)
                           -size/2)
                # print(increment)
                drawX = float(screenX)
                startColumn = -1
                endColumn = -1
                startPosition = screenX
                # width = 0
                endposition = -1
                for i in range(sprite.imageWidth):
                    columnStart = drawX
                    columnEnd = drawX + increment
                    clamped_x = max(0, min(columnStart, SCREEN_WIDTH_ACTUAL - 1))
                    index = max(0, min(int((clamped_x / SCREEN_WIDTH_TEMP) * len(depth)), len(depth) - 1))

                    if 0 <= columnStart < SCREEN_WIDTH_ACTUAL and distance < depth[index-1]:
                        if startColumn == -1:
                            startColumn = i
                            startPosition = columnStart
                        endColumn = i
                        endPosition = columnEnd

                    drawX = columnEnd
                if endColumn != -1:

                    if sprite.type ==1:
                        width = endPosition - startPosition
                        imageRect = pygame.Rect(startPosition, 400 - int((height/2)*0.65), width, int(height))
                        tempImage = sprite.getArea(startColumn, endColumn, imageRect)
                        screen.blit(tempImage, imageRect)

                        font = pygame.font.Font(None, 40)
                        textSurface = font.render(
                            "Health: %d/%d" % (sprite.health, sprite.maxHealth), True, (255, 255, 255))

                        scaleText = width/textSurface.get_width()
                        text_rect = pygame.Rect(startPosition, (400 - int((height / 2) * 0.65))-textSurface.get_height()*scaleText, width, textSurface.get_height()*scaleText)
                        textSurface2 = pygame.transform.scale(textSurface,  (text_rect.width, text_rect.height))
                        screen.blit(textSurface2, text_rect)
                    else:
                        width = endPosition - startPosition
                        imageRect = pygame.Rect(startPosition, 400+ int(height), width, int(height))
                        tempImage = sprite.getArea(startColumn, endColumn, imageRect)
                        screen.blit(tempImage, imageRect)


def enemyAi(sprites, player_x, player_y, map, mapWidth, screen, player,pickupSound,healSound,moved,drawPath):
    for sprite in sprites:
        if sprite.type == 1:
            if math.dist((player_x,player_y), (sprite.x, sprite.y)) <1500 and sprite.alive:
                if math.dist((player_x, player_y), (sprite.x, sprite.y)) > 40:
                    # path = pathfinding(sprite,player_x,player_y,mapWidth,map,screen)
                    path = sprite.path
                    open = sprite.open
                    closed = sprite.closed
                    if sprite.path == 0 or moved:
                        outputs = pathfinding(sprite,player_x,player_y,mapWidth,map,screen)
                        sprite.open = outputs[1]
                        sprite.closed = outputs[2]
                        sprite.path = outputs[0]
                        path = sprite.path
                        open = sprite.open
                        closed = sprite.closed
                        # print(sprite.path)
                    if drawPath:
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
                    checkForwardXTop = ((sprite.x * SCALE) + sprite.drawWidth + speed, sprite.y * SCALE)
                    checkForwardXBottom = ((sprite.x * SCALE) + sprite.drawWidth + speed, (sprite.y * SCALE) + sprite.drawWidth)
                    checkForwardYRight =  ((sprite.x * SCALE) + sprite.drawWidth, (sprite.y * SCALE) + sprite.drawWidth + speed)
                    checkForwardYLeft = ((sprite.x * SCALE), (sprite.y * SCALE) + sprite.drawWidth + speed)
                    checkBackwardXBottom = ((sprite.x * SCALE) - speed, (sprite.y * SCALE) + sprite.drawWidth)
                    checkBackwardXTop = ((sprite.x * SCALE) - speed, (sprite.y * SCALE))
                    checkBackwardYLeft = ((sprite.x * SCALE), (sprite.y * SCALE) - speed)
                    checkBackwardYRight = ((sprite.x * SCALE) + sprite.drawWidth, (sprite.y * SCALE) - speed)
                    if len(path) > 0 and int(int(sprite.y / TILE_SIZE) * mapWidth + int(sprite.x/ TILE_SIZE)) == path[0]:
                        del path[0]
                    if len(path) > 0:
                        squarePos = ((path[0] % mapWidth) * TILE_SIZE , (path[0] // mapWidth) * TILE_SIZE)
                    else:
                        squarePos = ((player_x) , (player_y))

                    if squarePos[0]+25 > sprite.x and map[int(int(checkForwardXTop[1] / DISPLAY_SIZE) * mapWidth + int(checkForwardXTop[0] / DISPLAY_SIZE))] == 0 and map[int(int(checkForwardXBottom[1] / DISPLAY_SIZE) * mapWidth + int(checkForwardXBottom[0] / DISPLAY_SIZE))] == 0:
                        sprite.x += speed
                    if squarePos[0]+25 < sprite.x and map[int(int(checkBackwardXTop[1] / DISPLAY_SIZE) * mapWidth + int(checkBackwardXTop[0] / DISPLAY_SIZE))] == 0 and map[int(int(checkBackwardXBottom[1] / DISPLAY_SIZE) * mapWidth + int(checkBackwardXBottom[0] / DISPLAY_SIZE))] == 0:
                        sprite.x -= speed
                    if squarePos[1]+25 > sprite.y and map[int(int(checkForwardYLeft[1] / DISPLAY_SIZE) * mapWidth + int(checkForwardYLeft[0] / DISPLAY_SIZE))] == 0 and map[int(int(checkForwardYRight[1] / DISPLAY_SIZE) * mapWidth + int(checkForwardYRight[0] / DISPLAY_SIZE))] == 0:
                        sprite.y += speed
                    if squarePos[1]+25 < sprite.y and map[int(int(checkBackwardYLeft[1] / DISPLAY_SIZE) * mapWidth + int(checkBackwardYLeft[0] / DISPLAY_SIZE))] == 0 and map[int(int(checkBackwardYRight[1] / DISPLAY_SIZE) * mapWidth + int(checkBackwardYRight[0] / DISPLAY_SIZE))] == 0:
                        sprite.y -= speed
                else:

                    player.takeDamage(0.5)
        if sprite.type == 2:
            if math.dist((player_x,player_y), (sprite.x, sprite.y)) < 25 and sprite.alive:
                pickupSound.play()
                player.coins += 25
                sprite.alive = False
                sprites.remove(sprite)

        if sprite.type == 3:
            if math.dist((player_x, player_y), (sprite.x, sprite.y)) < 25 and sprite.alive:
                healSound.play()
                player.health += int(player.maxHealth/10)
                if player.health > player.maxHealth:
                    player.health = player.maxHealth
                sprite.alive = False
                sprites.remove(sprite)
def wavesInnit(sprites,enemies,wave,freeSpaces,mapWidth,image,screen):
    for i in range(wave):
        space  = random.choice(freeSpaces)
        posY = (space // mapWidth) * TILE_SIZE
        posX = (space% mapWidth) * TILE_SIZE
        enemy = Enemy(1,True,posX,posY,30,image,100,SCALE,0.5+ wave/4)
        sprites.append(enemy)
        enemies.append(enemy)
        freeSpaces.remove(space)
def drawHUD(player,screen,wave):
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
def upgradeUI(inMenu,player,screen,enemies):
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
    for item in shop:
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

    if  pygame.mouse.get_pressed()[0] and mouseSwitch:
        for i in range(len(buttonRects)):
            if len(enemies) == 0 and i == len(buttonRects)-1:
                if buttonRects[i].collidepoint(mousePos):
                    return True
            else:
                if not  shop[i]["Current level"] == len(shop[i]["Levels"])-1 and buttonRects[i].collidepoint(mousePos) and  player.coins >= shop[i]["Costs"][shop[i]["Current level"]]:
                    player.coins -= shop[i]["Costs"][shop[i]["Current level"]]
                    shop[i]["Current level"] += 1

        mouseSwitch = False
    if not pygame.mouse.get_pressed()[0]:
        mouseSwitch = True
    return False

def pathfinding(enemy, player_x, player_y, mapwidth, map,screen):
    playerSquare = int(int(player_y/TILE_SIZE) * mapwidth + int(player_x/TILE_SIZE))
    enemySquare = int(int(enemy.y/TILE_SIZE) * mapwidth + int(enemy.x/TILE_SIZE))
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
        neighbors = [[currentSquare[1]-1,currentSquare[1]], [currentSquare[1]+1,currentSquare[1]], [currentSquare[1]-20,currentSquare[1]], [currentSquare[1]+20,currentSquare[1]], [currentSquare[1]-1-20,currentSquare[1]], [currentSquare[1]+1-20,currentSquare[1]], [currentSquare[1]-1+20,currentSquare[1]], [currentSquare[1]+1+20,currentSquare[1]]]
        neighborNum = -1
        for neighbor in neighbors:
            neighborNum += 1
            if neighbor[0] == playerSquare:
                parent = neighbor[1]
                path = []
                path.append(neighbor[0])
                while path[-1] != enemySquare:
                    for square in closed:

                        if square[1] == parent:
                            path.append(square[1])
                            parent = square[2]
                # path.append(enemySquare)
                path.reverse()
                return path,open,closed


            else:
                if neighborNum > 4:
                    gCost = currentSquare[3] + math.sqrt(2)
                else:
                    gCost = currentSquare[3] + 1
                neighborSquarePosition = (int((neighbor[0] % mapwidth) * TILE_SIZE), int((neighbor[0] // mapwidth) * TILE_SIZE))
                # hCost = math.dist(neighborSquarePosition,(int(player_x/TILE_SIZE)*TILE_SIZE, int(player_y/TILE_SIZE) * TILE_SIZE)) This is the HCost if we were using euclidian distance, which we aren't so we use the diagonal distance
                dx = abs(int(player_x/TILE_SIZE)*TILE_SIZE - neighborSquarePosition[0])
                dy = abs(int(player_y/TILE_SIZE)*TILE_SIZE - neighborSquarePosition[1])
                hCost = (1 * (dx + dy) + (math.sqrt(2) -2  * 1) * min(dx, dy))/TILE_SIZE
                fCost = gCost + hCost
                skipThis = False
                if map[int(neighbor[0])] == 1:
                    continue
                for square in open:
                    # if square[1] == neighbor[0] and square[0] < fCost:
                    if square[1] == neighbor[0]:
                        if fCost < square[0]:
                            # print("found a better way!")
                            square[0] =  fCost
                            square[2] = currentSquare[1]
                            square[3] = gCost
                        skipThis = True
                        break
                if skipThis:
                    continue
                skipThis = False
                for square in closed:
                    # if square[1] == neighbor[0] and square[0] < fCost:
                    if square[1] == neighbor[0]:
                        skipThis = True
                        break
                if skipThis:
                    continue
                else:
                    # print([fCost,neighbor[0], neighbor[1], gCost, hCost])
                    open.append([fCost,neighbor[0], neighbor[1], gCost, hCost])

def drawDeathScreen(score,screen):
    screen.fill((0,0,0))
    font = pygame.font.Font(None, 100)
    text_surface = font.render(
        "Score: %d" % score, True, (255, 255, 255))
    text_rect = text_surface.get_rect()
    text_rect.x = 250
    text_rect.y = 350
    screen.blit(text_surface, text_rect)
    font = pygame.font.Font(None, 100)
    text_surface = font.render(
        "Press R to Restart", True, (255, 255, 255))
    text_rect = text_surface.get_rect()
    text_rect.x = 250
    text_rect.y = 450
    screen.blit(text_surface, text_rect)
def main():
    pygame.init()
    running = True
    map = [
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
            freeSpaces.append(i)

    # print(len(map))
    clock = pygame.time.Clock()
    mapWidth = math.sqrt(len(map))
    mapHieght = math.sqrt(len(map))
    screen = pygame.display.set_mode((1000, 800))
    playerAngle = 0
    # player_x, player_y = TILE_SIZE*18-30, TILE_SIZE*18-30
    player_x, player_y = TILE_SIZE + 10, TILE_SIZE + 10
    # player = pygame.Rect(int(player_x), int(player_y), int(TILE_SIZE/2), int(TILE_SIZE/2))
    player = Player(True,player_x,player_y,0,int(TILE_SIZE/2),100,SCALE,15)
    playerTile = int(int(player_y/TILE_SIZE) * mapWidth + int(player_x/TILE_SIZE))
    skeleton = pygame.image.load('skeleton.png')
    coinSprite = pygame.image.load('tempCoinSprite.png')
    healthPickupSprite = pygame.image.load('healthPickup.png')
    wallTexture = pygame.image.load('WallTexture4.png')
    enemies = []

    center = (player_x + player.width / 2, player_y + player.width / 2)
    hitSound = pygame.mixer.Sound('hit.wav')
    damageSound = pygame.mixer.Sound('damage.wav')
    deathSound = pygame.mixer.Sound('death.wav')
    fireReadySound = pygame.mixer.Sound('fireReady.wav')
    shootSound = pygame.mixer.Sound("shoot.wav")
    pickupSound = pygame.mixer.Sound('pickup.wav')
    healSound = pygame.mixer.Sound('heal.wav')

    pygame.mixer.init()
    sprites = []
    currentBowTime = 0

    afterFireTime = 0
    played = False
    wave = 1
    inMenu = False
    canAccessShop = False
    menuSwitch = True
    wavesInnit(sprites,enemies,wave,freeSpaces,mapWidth,skeleton,screen)
    ran = False
    score = 0
    drawRayPositions=False
    drawPathfindingPath = False
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                # running = False
                running = False
        if player.alive:  # main loop
            requiredBowTime = (len(player.pullBackAnim)) * player.pullBackTime
            if len(enemies) == 0:
                canAccessShop = True
            key = pygame.key.get_pressed()  # get inputs
            sprites.sort(key=lambda x: math.dist((player_x, player_y), (x.x, x.y)), reverse=True)
            screen.fill((0, 0, 0))
            # jank
            playerPosX = player_x*SCALE
            playerPosY = player_y*SCALE
            checkDistance  = shop[0]["Levels"][shop[0]["Current level"]]
            checkForwardY = (player_y*SCALE-math.sin(math.radians(playerAngle)) * checkDistance)
            checkForwardX = (player_x*SCALE + math.cos(math.radians(playerAngle))* checkDistance)
            checkRightX = player_x*SCALE + math.cos(math.radians(playerAngle-90)) * checkDistance
            checkRightY = player_y*SCALE - math.sin(math.radians(playerAngle-90)) * checkDistance
            checkLeftX = player_x*SCALE + math.cos(math.radians(playerAngle+90)) * checkDistance
            checkLeftY = player_y*SCALE - math.sin(math.radians(playerAngle+90)) * checkDistance
            checkBackX = player_x*SCALE + math.cos(math.radians(playerAngle)) * - checkDistance
            checkBackY = player_y*SCALE - math.sin(math.radians(playerAngle)) * - checkDistance
            if not inMenu:
                if key[pygame.K_LEFT]:
                    playerAngle += 1.5
                    if playerAngle > 360:
                        playerAngle -= 360
                if key[pygame.K_RIGHT]:
                    playerAngle -= 1.5
                    if playerAngle < 0:
                        playerAngle += 360
                if key[pygame.K_w]:
                    if map[int(int(playerPosY/DISPLAY_SIZE) * mapWidth + int(checkForwardX/DISPLAY_SIZE))] == 0:
                        player_x += math.cos(math.radians(playerAngle)) * checkDistance
                    if map[int(int(checkForwardY/DISPLAY_SIZE) * mapWidth + int(playerPosX/DISPLAY_SIZE))] == 0:
                        player_y -= math.sin(math.radians(playerAngle)) * checkDistance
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
                if key[pygame.K_SPACE]:
                    if afterFireTime < 0:
                        currentBowTime += 1
                        player.startPullBackAnim()
                        if currentBowTime >= requiredBowTime:
                            if not played:
                                fireReadySound.play()
                                played = True
                            currentBowTime = requiredBowTime
                else:
                    played = False
                    if currentBowTime == requiredBowTime:
                        # hitSound.play()
                        shootSound.play()
                        afterFireTime = len(player.releaseAnim) * player.releaseTime
                        player.startReleaseAnim()
                        for enemy in enemies:
                            collision = []
                            collision = enemy.scaleRect.clipline((playerAngleRay[0][0], playerAngleRay[0][1]),
                                                                  (playerAngleRay[1][0], playerAngleRay[1][1]))

                            if collision:
                                if enemy.alive:
                                    if enemy.damage(player.damage):
                                        randomNum = random.randint(0,100)
                                        if randomNum <= shop[3]["Levels"][shop[3]["Current level"]]:
                                            sprites.append(HealthPickup(3, True, enemy.x+10, enemy.y+10, 20, healthPickupSprite, SCALE))
                                        sprites.append(Coin(2, True, enemy.x, enemy.y, 20, coinSprite, SCALE))
                                        deathSound.play()
                                        sprites.remove(enemy)
                                        enemies.remove(enemy)
                                        score += 1

                                    else:
                                        damageSound.play()
                                    # print(enemy.health)
                                break
                    else:
                        if player.activeInText == "pullback":
                            player.startIdle()
                    currentBowTime = 0
            if key[pygame.K_TAB] and menuSwitch and canAccessShop:
                if inMenu:
                    inMenu = False
                else:
                    inMenu = True
                menuSwitch = False
            if not key[pygame.K_TAB]:
                menuSwitch = True
            player.x = int(player_x)
            player.y = int(player_y)
            player.rect.clamp_ip(pygame.Rect(0,0,TILE_SIZE*mapWidth,TILE_SIZE*mapWidth))
            oldTile = playerTile
            playerTile = int(int(player_y/TILE_SIZE) * mapWidth + int(player_x/TILE_SIZE))
            if playerTile != oldTile:
                moved = True
            else:
                moved = False
            center = (player_x + player.width/2, player_y + player.width/2)
            pygame.draw.rect(screen, (90,45,0), pygame.Rect(0, 400, 1000, 600))
            pygame.draw.rect(screen, (40,40,40), pygame.Rect(0, 0, 1000, 400))
            drawRays(playerAngle, screen, player_x, player_y, center, map,wallTexture)
            drawMap(map, screen)
            afterFireTime -= 1
            # (shop[4]["Levels"][shop[4]["Current level"]])
            player.update(shop[1]["Levels"][shop[1]["Current level"]],shop[2]["Levels"][shop[2]["Current level"]],shop[4]["Levels"][shop[4]["Current level"]])
            pygame.draw.line(screen, (0, 255, 255), (player.x* SCALE, player.y*SCALE),((player.x*SCALE) + math.cos(math.radians(playerAngle)) * 100,
                (player.y* SCALE) - math.sin(math.radians(playerAngle)) * 100),1)

            enemyAi(sprites,player_x,player_y,map,mapWidth,screen,player, pickupSound,healSound,moved,drawPathfindingPath)
            pygame.draw.rect(screen, (255, 255, 255), player.scaleRect)

            drawSprites(screen,sprites,player_x,player_y,playerAngle,center)

            for sprite in sprites:

                if sprite.alive:
                    if sprite.type == 1:
                        if shop[5]["Current level"] == 1:
                            pygame.draw.rect(screen,  (255,0,0), sprite.scaleRect)
                    elif sprite.type == 2:
                        pygame.draw.rect(screen, (255, 255, 0), sprite.scaleRect)
                    else:
                        pygame.draw.rect(screen, (0, 255, 0), sprite.scaleRect)

            pygame.draw.rect(screen, (255, 0, 0), pygame.rect.Rect(498, 398, 4,4))
            player.drawBow(pygame.rect.Rect(250, 455, 500,500), screen)
            if inMenu:
                if upgradeUI(inMenu,player,screen,enemies):
                    wave += 1
                    wavesInnit(sprites,enemies,wave,freeSpaces,mapWidth,skeleton,screen)
                    inMenu = False
            drawHUD(player,screen,wave)
            if drawRayPositions:
                for i in range(len(DRAWINGTHERAYS)):
                    if i == NUM_RAYS // 2:
                        pygame.draw.line(screen, (255, 0, 0), DRAWINGTHERAYS[i][0], DRAWINGTHERAYS[i][1], 1)
                    else:
                        pygame.draw.line(screen, (0, 255, 0),  DRAWINGTHERAYS[i][0], DRAWINGTHERAYS[i][1], 1)

        else:
            drawDeathScreen(score,screen)
            key = pygame.key.get_pressed()  # get inputs
            if key[pygame.K_r]:
                score = 0
                player.alive = True
                player.health = 100
                player.coins = 0

                enemies.clear()
                sprites.clear()
                playerAngle = 0
                # player_x, player_y = TILE_SIZE*18-30, TILE_SIZE*18-30
                player_x, player_y = TILE_SIZE + 10, TILE_SIZE + 10
                currentBowTime = 0

                afterFireTime = 0
                played = False
                wave = 1
                inMenu = False
                canAccessShop = False
                menuSwitch = True
                wavesInnit(sprites, enemies, wave, freeSpaces, mapWidth, skeleton, screen)
                ran = False
                for item in shop:
                    item["Current level"] = 0
        pygame.display.flip()  # drawRayPositions the display
        clock.tick(60)  # framerate

if __name__ == "__main__":
    main()