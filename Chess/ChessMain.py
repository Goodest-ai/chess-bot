import pygame as p
from Chess import ChessEngine

p.init()
width = height = 512
dimension = 8
sq_size = height / dimension
max_fps = 20
images = {}

def loadImages():
    pieces = ["wp", "wR", "wN", "wB", "wQ", "wK","bp", "bR", "bN", "bB", "bQ", "bK"]
    for piece in pieces:
        images[piece] = p.transform.scale(p.image.load("images/" + piece + ".png"), (sq_size, sq_size))


def main():
    screen = p.display.set_mode((width, height))
    clock = p.time.Clock()
    screen.fill(p.Color("white"))
    gs = ChessEngine.GameState()
    validMoves = gs.getValidMoves()
    moveMade = False

    loadImages()
    running = True
    sqSelected = () #keep track of last click
    playerClicks = []

    while running:
        for e in p.event.get():
            if e.type == p.QUIT:
                running = False
            elif e.type == p.MOUSEBUTTONDOWN:
                location = p.mouse.get_pos() #coordinates of the mouse
                col = location[0] // sq_size
                row = location[1] // sq_size
                if sqSelected == (row, col): #the user selected the same square again
                    sqSelected = ()
                    playerClicks = []
                else:
                    sqSelected = (int(row), int(col))
                    playerClicks.append(sqSelected)
                if len(playerClicks) == 2: #after selecting the square where the player want to move
                    move = ChessEngine.Move(playerClicks[0], playerClicks[1],gs.board)
                    for i in range(len(validMoves)):
                        if move == validMoves[i]:
                            #for getting notation side by side
                            if gs.whiteToMove:
                                print(move.getChessNotation(), end=" ")
                            else:
                                print(move.getChessNotation())
                            gs.makeMove(validMoves[i])
                            moveMade = True
                            sqSelected = ()
                            playerClicks = []
                    if not moveMade:
                        playerClicks = [sqSelected]

            elif e.type == p.KEYDOWN:
                if e.key == p.K_u: #undo when u is pressed
                    gs.undoMove()
                    moveMade = True

        if moveMade:
            validMoves = gs.getValidMoves()
            moveMade = False

        drawGameState(screen, gs)
        clock.tick(max_fps)
        p.display.flip()

"""
For all the Graphics
"""
def drawGameState(screen, gs):
    drawBoard(screen) #draw sqaures
    drawPiences(screen, gs.board)

def drawBoard(screen):
    colors = [p.Color("white"), p.Color("dark green")]
    for row in range(dimension):
        for col in range(dimension):
            color = colors[((row+col) % 2)]
            p.draw.rect(screen, color, p.Rect(col*sq_size, row*sq_size, sq_size, sq_size))


def drawPiences(screen, board):
    for row in range(dimension):
        for col in range(dimension):
            piece = board[row][col]
            if piece != "--":
                screen.blit(images[piece], (col*sq_size, row*sq_size))


if __name__ == "__main__":
    main()