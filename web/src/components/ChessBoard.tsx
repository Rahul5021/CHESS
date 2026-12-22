import type { MoveKey } from '../types'

type ChessBoardProps = {
    playerColour: 'w' | 'b'
    board: string[][]
    selected: [number, number] | null
    legalTargets: [number, number][]
    disabled: boolean
    onSquareClick: (row: number, col: number) => void
    lastMove: MoveKey | null
    checkedKing: [number, number] | null
}


function ChessBoard({
    playerColour,
    board,
    selected,
    legalTargets,
    disabled,
    onSquareClick,
    lastMove,
    checkedKing,
}: ChessBoardProps) {

    function handleDragStart(
        event: React.DragEvent,
        row: number,
        col: number
    ) {
        if (disabled || !board[row][col].startsWith(playerColour)) {
            event.preventDefault()
            return
        }

        event.dataTransfer.effectAllowed = 'move'

        event.dataTransfer.setData(
            'text/plain',
            JSON.stringify([row, col])
        )

        if (selected?.[0] !== row || selected?.[1] !== col) {
            onSquareClick(row, col)
        }
    }

    const indices = playerColour === 'w' ? [0,1,2,3,4,5,6,7] : [7,6,5,4,3,2,1,0]

    return (
        <div className="chessboard">
            {indices.map(r =>
                indices.map(c => {
                    const piece = board[r][c]

                    const light = (r + c) % 2 === 0

                    const isSelected =
                        selected?.[0] === r &&
                        selected?.[1] === c

                    const isLegal = legalTargets.some(
                        ([tr, tc]) => tr === r && tc === c
                    )

                    const isLastMove = lastMove !== null && (
                        (lastMove[0] === r && lastMove[1] === c) ||
                        (lastMove[2] === r && lastMove[3] === c)
                    )

                    const isCheckedKing =
                        checkedKing?.[0] === r &&
                        checkedKing?.[1] === c

                    return (
                        <button
                            key={`${r}-${c}`}
                            className={[
                                'square',
                                light ? 'light' : 'dark',
                                isLastMove ? 'last-move' : '',
                                isSelected ? 'selected' : '',
                                isLegal ? 'legal-target' : '',
                                isCheckedKing ? 'in-check' : '',
                            ].join(' ')}
                            disabled={disabled}
                            onClick={() => onSquareClick(r, c)}
                            onDragOver={event => {
                                if (!disabled && isLegal) {
                                    event.preventDefault()
                                    event.dataTransfer.dropEffect = 'move'
                                }
                            }}

                            onDrop={event => {
                                event.preventDefault()

                                if (!disabled && isLegal) {
                                    onSquareClick(r, c)
                                }
                            }}
                            aria-label={
                                `${'abcdefgh'[c]}${8 - r}: ${piece}`
                            }
                        >
                            {c === indices[0] && (
                                <span className="rank-label">
                                    {8 - r}
                                </span>
                            )}

                            {r === indices[7] && (
                                <span className="file-label">
                                    {'abcdefgh'[c]}
                                </span>
                            )}

                            {piece !== '--' && (
                                <img
                                    className="piece"
                                    src={`${import.meta.env.BASE_URL}pieces/${piece}.png`}
                                    alt={piece}
                                    draggable={!disabled && piece.startsWith(playerColour)}
                                    onDragStart={event =>
                                        handleDragStart(event, r, c)
                                    }
                                />
                            )}

                            {isLegal && (
                                <span className={
                                    piece === '--'
                                        ? 'legal-dot'
                                        : 'capture-ring'
                                } />
                            )}
                        </button>
                    )
                })
            )}
        </div>
    )
}

export default ChessBoard
