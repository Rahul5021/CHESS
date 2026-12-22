type CapturedPiecesProps = {
    pieces: string[]
    advantage: number
}

function CapturedPieces({
    pieces,
    advantage
}: CapturedPiecesProps) {

    return (
        <div className="captured-pieces">

            {pieces.map((piece, index) => (
                <img
                    key={`${piece}-${index}`}
                    src={`${import.meta.env.BASE_URL}pieces/${piece}.png`}
                    alt={`Captured ${piece}`}
                    className="captured-piece"
                    draggable={false}
                />
            ))}

            {advantage > 0 && (
                <span className="material-advantage">
                    +{advantage}
                </span>
            )}

        </div>
    )
}

export default CapturedPieces