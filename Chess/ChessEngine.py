class GameState():
    def __init__(self):
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]]
        self.moveFunctions = {'p': self.getPawnMoves, 'R': self.getRookMoves, 'B': self.getBishopMoves
            ,'Q': self.getQueenMoves, 'K': self.getKingMoves, 'N': self.getKnightMoves}
        self.whiteToMove = True
        self.moveLog = []
        self.whiteKingLocation = (7,4)
        self.blackKingLocation = (0,4)
        self.inCheck = False
        self.pins = []
        self.checks = []
        self.enpassantPossible = () #coordinates for the square where en passant capture is possible


    def makeMove(self, move):
        self.board[move.startRow][move.startCol] = "--"
        self.board[move.endRow][move.endCol] = move.pieceMoved
        self.moveLog.append(move)
        self.whiteToMove = not self.whiteToMove
        #if white king has moved
        if move.pieceMoved == 'wK':
            self.whiteKingLocation = (move.endRow, move.endCol)
        if move.pieceMoved == 'bK':
            self.blackKingLocation = (move.endRow, move.endCol)

        #Pawn Promotion
        if move.isPawnPromotion:
            self.board[move.endRow][move.endCol] = move.pieceMoved[0] + 'Q'



    def undoMove(self):
        if len(self.moveLog) != 0:
            move = self.moveLog.pop()
            self.board[move.startRow][move.startCol] = move.pieceMoved
            self.board[move.endRow][move.endCol] = move.pieceCaptured
            self.whiteToMove = not self.whiteToMove
            if move.pieceMoved == 'wK':
                self.whiteKingLocation = (move.startRow, move.startCol)
            if move.pieceMoved == 'bK':
                self.blackKingLocation = (move.startRow, move.startCol)

    #All moves considering checks
    def getValidMoves(self):
        moves = []
        self.inCheck, self.pins, self.checks = self.checkForPinsAndChecks()
        if self.whiteToMove:
            kingRow = self.whiteKingLocation[0]
            kingCol = self.whiteKingLocation[1]
        else:
            kingRow = self.blackKingLocation[0]
            kingCol = self.blackKingLocation[1]
        if self.inCheck:
            if len(self.checks) == 1: #only 1 check so we can block avoid or capture
                moves = self.getAllPossibleMoves()
                check = self.checks[0]
                checkRow = check[0]
                checkCol = check[1]
                pieceChecking = self.board[checkRow][checkCol]
                validSquares = []
                #if knight then it cant be blocked
                if pieceChecking[1] == 'N':
                    validSquares = [(checkRow, checkCol)]
                else:
                    for i in range(1,8):
                        validSquare = (kingRow + check[2]*i, kingCol + check[3]*i) #check[2] and [3] are directions from where the check is coming from
                        validSquares.append(validSquare)
                        if validSquare[0] == checkRow and validSquare[1] == checkCol:
                            break
                #remove of any moves that dont block check or move king
                for i in range(len(moves)-1,-1,-1):
                    if moves[i].pieceMoved[1] != 'K':#the move doesnt move king so it must block or capture
                        if not (moves[i].endRow, moves[i].endCol) in validSquares:
                            moves.remove(moves[i])
            else: #double check king has to move
                self.getKingMoves(kingRow, kingCol, moves)
        else: #no check all moves are free
            moves = self.getAllPossibleMoves()



        return moves



    def inCheck(self):
        if self.whiteToMove:
            return self.squareUnderAttack(self.whiteKingLocation[0], self.whiteKingLocation[1])
        else:
            return self.squareUnderAttack(self.blackKingLocation[0], self.blackKingLocation[1])

    def checkForPinsAndChecks(self):
        pins = [] #square where the allied pinned piece is and the direction pinned form
        checks = [] #squares where enemy is applying a check
        inCheck = False
        if self.whiteToMove:
            enemyColor = 'b'
            allyColor = 'w'
            startRow = self.whiteKingLocation[0]
            startCol = self.whiteKingLocation[1]
        else:
            enemyColor = 'w'
            allyColor = 'b'
            startRow = self.blackKingLocation[0]
            startCol = self.blackKingLocation[1]
        #check outward from king for pins and checks, keep track of pins
        directions = ((1,0),(-1,0),(0,1),(0,-1),(-1,1),(-1,-1),(1,1),(1,-1))
        for j in range(len(directions)):
            d = directions[j]
            possiblePin = ()
            for i in range(1,8):
                endRow = startRow + d[0]*i
                endCol = startCol + d[1]*i
                if 0 <= endRow < 8 and 0 <= endCol < 8:
                    endPiece = self.board[endRow][endCol]
                    if endPiece[0] == allyColor and endPiece[1] != 'K':
                        if possiblePin == ():
                            possiblePin = (endRow, endCol, d[0], d[1])
                        else:
                            break
                    elif endPiece[0] == enemyColor:
                        type = endPiece[1]
                        #There are 5 cases possible here
                        #1 direction is up down side and the piece is a rook
                        #2 direction is diagonal and piece is bishop
                        #3 any direction but piece is queen
                        #4 1 square away diagonally there is a pawn
                        #5 any direction 1 square away and piece is a king(this is important to prevent a king move to a square controlled by another king)
                        if  (0 <= j <= 3 and type == 'R') or \
                            (4 <= j <= 7 and type == 'B') or \
                            (type == 'Q') or \
                            (i == 1 and type == 'p' and ((enemyColor == 'b' and 4 <= j <= 5) or (enemyColor == 'w' and 6 <= j <= 7))) or \
                            (i == 1 and type == 'K'):
                            if possiblePin == (): #no piece blocking so check
                                inCheck = True
                                checks.append((startRow, startCol, d[0], d[1]))
                                break
                            else:
                                pins.append(possiblePin)
                                break
                        else: #there is a enemy piece but it is not seeing the king
                            break
                else:
                    break #off the board
        #check for knight checks
        knightMoves = ((-2, -1), (-2, 1), (-1,-2), (-1,2),(1,-2),(1,2),(2,-1),(2,1))
        for m in knightMoves:
            endRow = startRow + m[0]
            endCol = startCol + m[1]
            if 0 <= endRow < 8 and 0 <= endCol < 8:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] == enemyColor and endPiece[1] == 'N':
                    inCheck = True
                    checks.append((startRow, startCol, m[0], m[1]))
        return inCheck,pins,checks


    def squareUnderAttack(self, row, col):
        self.whiteToMove = not self.whiteToMove #using enemies percepective
        oppMoves = self.getAllPossibleMoves()
        self.whiteToMove = not self.whiteToMove
        for move in oppMoves:
            if move.endRow == row and move.endCol == col:
                return True
        return False


    #All moves without considering checks
    def getAllPossibleMoves(self):
        moves = []
        for row in range(len(self.board)):
            for col in range(len(self.board[row])):
                turn = self.board[row][col][0]
                if (turn == 'w' and self.whiteToMove) or (turn == 'b' and not self.whiteToMove):
                    piece = self.board[row][col][1]
                    self.moveFunctions[piece](row, col, moves)

        return moves


    def getPawnMoves(self, row, col, moves):
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins)-1,-1,-1):
            if self.pins[i][0] == row and self.pins[i][1] == col:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break

        if self.whiteToMove:
            if self.board[row-1][col] == '--': #square next to the pawn
                if not piecePinned or pinDirection == (-1,0):
                    moves.append(Move((row, col), (row-1, col), self.board))
                    if row == 6 and self.board[row-2][col] == "--": #pawn moves 2 squares
                        moves.append(Move((row, col), (row-2, col), self.board))
            if col-1>=0:
                if self.board[row-1][col-1][0] == 'b': #there is a piece to capture
                    if not piecePinned or pinDirection == (-1,-1):
                        moves.append(Move((row, col), (row - 1, col-1), self.board))
            if col+1<=7:
                if self.board[row-1][col+1][0] == 'b': #there is a piece to capture
                    if not piecePinned or pinDirection == (-1,1):
                        moves.append(Move((row, col), (row - 1, col+1), self.board))
        else: #for black pawn moves
            if self.board[row+1][col] == '--': #square next to the pawn
                if not piecePinned or pinDirection == (1,0):
                    moves.append(Move((row, col), (row+1, col), self.board))
                    if row == 1 and self.board[row+2][col] == "--": #pawn moves 2 squares
                        moves.append(Move((row, col), (row+2, col), self.board))
            if col-1>=0:
                if self.board[row+1][col-1][0] == 'w': #there is a page to capture
                    if not piecePinned or pinDirection == (1,-1):
                        moves.append(Move((row, col), (row + 1, col-1), self.board))
            if col+1<=7:
                if self.board[row+1][col+1][0] == 'w': #there is a page to capture
                    if not piecePinned or pinDirection == (1,1):
                        moves.append(Move((row, col), (row + 1, col+1), self.board))


    def  getRookMoves(self, row, col, moves):
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == col:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                if self.board[row][col][1] != 'Q':
                    self.pins.remove(self.pins[i])
                break

        directions = ((1,0),(0,1),(-1,0),(0,-1)) #down right up left
        enemyPiece = 'b' if self.whiteToMove else 'w'
        for d in directions:
            for i in range(1,8):
                endRow = row + d[0]*i
                endCol = col + d[1]*i
                if 0 <= endRow <= 7 and 0 <= endCol <= 7:
                    if not piecePinned or pinDirection == d or pinDirection == (-d[0], -d[1]):
                        if self.board[endRow][endCol] == '--':
                            moves.append(Move((row, col), (endRow, endCol), self.board))
                        elif self.board[endRow][endCol][0] == enemyPiece:
                            moves.append(Move((row, col), (endRow, endCol), self.board))
                            break
                        else: #our piece
                            break
                else:#index out of bounds
                    break


    def getQueenMoves(self, row, col, moves):
        self.getRookMoves(row, col, moves)
        self.getBishopMoves(row, col, moves)


    def getKingMoves(self, row, col, moves):
        rowMoves = (-1, -1, -1, 0, 0, 1, 1, 1)
        colMoves = (--1, 0, 1, -1, 1, -1, 0, 1)
        allyColor = 'w' if self.whiteToMove else 'b'
        for i in range(8):
            endRow = row + rowMoves[i]
            endCol = col + colMoves[i]
            if 0 <= endRow <= 7 and 0 <= endCol <= 7:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != allyColor:
                    if allyColor == 'w':
                        self.whiteKingLocation = (endRow, endCol)
                    else:
                        self.blackKingLocation = (endRow, endCol)
                    inCheck, pins, checks = self.checkForPinsAndChecks()
                    if not inCheck:
                        moves.append(Move((row, col), (endRow, endCol), self.board))
                    if allyColor == 'w':
                        self.whiteKingLocation = (row,col)
                    else:
                        self.blackKingLocation = (row,col)


    def getKnightMoves(self, row, col, moves):
        piecePinned = False
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == col:
                piecePinned = True
                self.pins.remove(self.pins[i])
                break

        directions = ((-2,1),(-2,-1),(-1,-2),(-1,2),(1,-2),(1,2),(2,1),(2,-1))
        yourColor = 'w' if self.whiteToMove else 'b'
        for d in directions:
            for i in range(1,8):
                endRow = row + d[0]
                endCol = col + d[1]
                if 0 <= endRow <= 7 and 0 <= endCol <= 7:
                    if not piecePinned:
                        endPiece = self.board[endRow][endCol]
                        if endPiece[0] != yourColor: #add moves if its not my piece
                            moves.append(Move((row, col), (endRow, endCol), self.board))



    def getBishopMoves(self, row, col, moves):
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == col:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break

        directions = ((1, 1), (-1, 1), (-1, -1), (1, -1))  # downright upright upleft downleft
        enemyPiece = 'b' if self.whiteToMove else 'w'
        for d in directions:
            for i in range(1, 8):
                endRow = row + d[0] * i
                endCol = col + d[1] * i
                if 0 <= endRow <= 7 and 0 <= endCol <= 7:
                    if not piecePinned or pinDirection == d or pinDirection == (-d[0], -d[1]):
                        if self.board[endRow][endCol] == '--':
                            moves.append(Move((row, col), (endRow, endCol), self.board))
                        elif self.board[endRow][endCol][0] == enemyPiece:
                            moves.append(Move((row, col), (endRow, endCol), self.board))
                            break
                        else:  # our piece
                            break
                else:  # index out of bounds
                    break


class Move():
    ranksToRows = {"1":7, "2":6, "3":5, "4":4,
                   "5":3, "6":2, "7":1, "8":0}
    rowsToRanks = {i:j for j,i in ranksToRows.items()}
    filesToCols = {"a":0, "b":1, "c":2, "d":3,
                   "e":4, "f":5, "g":6, "h":7}
    colsToFiles = {i:j for j,i in filesToCols.items()}

    def __init__(self, startSq, endSq, board, enpassantPossible = ()):
         self.startRow = startSq[0]
         self.startCol = startSq[1]
         self.endRow = endSq[0]
         self.endCol = endSq[1]
         self.pieceMoved = board[self.startRow][self.startCol]
         self.pieceCaptured = board[self.endRow][self.endCol]
         self.isPawnPromotion = False
         if (self.pieceMoved == 'wp' and self.endRow == 0) or (self.pieceMoved == 'bp' and self.endRow == 7):
             self.isPawnPromotion = True
         self.isEnpassantMove = False
         if self.pieceMoved[1] == 'p' and (self.endRow, self.endCol) == enpassantPossible:
            self.isEnpassantMove = True

         self.moveId = self.startRow * 1000 + self.startCol*100 + self.endRow*10 + self.endCol

    #overriding the equals method this is to tell that 2 objects are the same
    def __eq__(self, other):
        if isinstance(other, Move):
            return self.moveId == other.moveId
        return False


    def getChessNotation(self):
        piece = self.pieceMoved[1]
        start_file = self.colsToFiles[self.startCol] #will be used for pawn captures
        end_square = self.getRankFile(self.endRow, self.endCol)
        #to check if the move is a capture
        is_capture = self.pieceCaptured != "--"

        if piece == "p":
            if is_capture:
                return f"{start_file}x{end_square}"
            else:
                return end_square
        else:
            if is_capture:
                return f"{piece.upper()}x{end_square}"
            else:
                return f"{piece.upper()}{end_square}"

    def getRankFile(self, row, col):
        return self.colsToFiles[col]+self.rowsToRanks[row]