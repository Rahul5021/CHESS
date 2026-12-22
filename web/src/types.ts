
export type Promotion = 'Q' | 'R' | 'B' | 'N'

export type MoveKey = [
    number,
    number,
    number,
    number,
    Promotion | null
]

export type MaterialState = {
    capturedByWhite: string[]
    capturedByBlack: string[]
    whiteMaterial: number
    blackMaterial: number
    materialAdvantage: number
}

export type GameState = {
    board: string[][]
    whiteToMove: boolean
    legalMoves: MoveKey[]
    moveHistory: string[]
    status: {
        game_over: boolean
        result: string | null
        reason: string | null
        claimable_draws: string[]
    }
    lastMove: MoveKey | null
    checkedKing: [number, number] | null
    material: MaterialState
}

export type SearchResult = {
    move: string | null
    score: number | null
    nodes: number
    elapsedMs: number
    completedDepth: number
    ttHits: number
    ttCutoffs: number
    timedOut: boolean
    fallbackUsed: boolean
}
