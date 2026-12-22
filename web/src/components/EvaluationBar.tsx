type EvaluationBarProps = {
    playerColour: 'w' | 'b'
    score: number | null
    result: string | null
}

function EvaluationBar({
    playerColour,
    score,
    result
}: EvaluationBarProps) {

    const evaluation = (score ?? 0) / 100

    const isMate = score !== null &&
        Math.abs(score) >= 99000

    let whitePercentage =
        100 / (1 + Math.exp(-evaluation * 0.4))

    if (isMate) {
        whitePercentage = score! > 0 ? 100 : 0
    }

    if (result === '1-0') {
        whitePercentage = 100
    } else if (result === '0-1') {
        whitePercentage = 0
    } else if (result === '1/2-1/2') {
        whitePercentage = 50
    }

    const isFinished =
        result === '1-0' ||
        result === '0-1' ||
        result === '1/2-1/2'

    const label = isFinished
        ? result
        : isMate
            ? 'M'
            : Math.abs(evaluation).toFixed(2)

    return (
        <div
            className="evaluation-bar"
            style={{ flexDirection: playerColour === 'w' ? 'column' : 'column-reverse' }}
            aria-label={`White evaluation: ${isFinished ? result : score === null ? 'Unavailable' : isMate ? (score > 0 ? 'White mates' : 'Black mates') : evaluation.toFixed(2)}`}
        >
            <div
                className="evaluation-black"
                style={{
                    height: `${100 - whitePercentage}%`,
                    alignItems: playerColour === 'w' ? 'flex-start' : 'flex-end'
                }}
            >
                {whitePercentage < 50 && (
                    <span>{label}</span>
                )}
            </div>

            <div
                className="evaluation-white"
                style={{
                    height: `${whitePercentage}%`,
                    alignItems: playerColour === 'w' ? 'flex-end' : 'flex-start'
                }}
            >
                {whitePercentage >= 50 && (
                    <span>{label}</span>
                )}
            </div>
        </div>
    )
}

export default EvaluationBar