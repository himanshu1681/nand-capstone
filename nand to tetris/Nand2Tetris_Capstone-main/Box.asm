// Box.asm (K = 09)
// Black box while a key is pressed
// Starting row = 9, height = 20 rows, width = 16 pixels

(MAIN)
    @KBD
    D=M
    @BLACK
    D;JNE

    @color
    M=0
    @DRAW
    0;JMP

(BLACK)
    @color
    M=-1

(DRAW)
    // Starting address = SCREEN + (32 * 9)
    @SCREEN
    D=A
    @288
    D=D+A
    @addr
    M=D

    // Height = 20 rows
    @20
    D=A
    @rows
    M=D

(ROWLOOP)
    @addr
    D=M
    @ptr
    M=D

    // Width = 1 word = 16 pixels
    @1
    D=A
    @cols
    M=D

(COLLOOP)
    @color
    D=M
    @ptr
    A=M
    M=D

    @ptr
    M=M+1

    @cols
    M=M-1
    D=M
    @COLLOOP
    D;JGT

    // Move to next row
    @32
    D=A
    @addr
    M=D+M

    @rows
    M=M-1
    D=M
    @ROWLOOP
    D;JGT

    @MAIN
    0;JMP