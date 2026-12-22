import type { MoveKey } from '../types'

type ChessBoardProps = {
    board: string[][]
    selected: [number, number] | null
    legalTargets: [number, number][]
    disabled: boolean
    onSquareClick: (row: number, col: number) => void
    lastMove: MoveKey | null
    checkedKing: [number, number] | null
}


function ChessBoard({
    board,
    selected,
    legalTargets,
    disabled,
    onSquareClick,
    lastMove,
    checkedKing,
}: ChessBoardProps) {

    return (
        <div className="chessboard">
            {board.map((row, r) =>
                row.map((piece, c) => {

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
                            aria-label={
                                `${'abcdefgh'[c]}${8-r}: ${piece}`
                            }
                        >
                            {c === 0 && (
                                <span className="rank-label">
                                    {8-r}
                                </span>
                            )}

                            {r === 7 && (
                                <span className="file-label">
                                    {'abcdefgh'[c]}
                                </span>
                            )}

                            {piece !== '--' && (
                                <img
                                    className="piece"
                                    src={`${import.meta.env.BASE_URL}pieces/${piece}.png`}
                                    alt={piece}
                                    draggable={false}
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
