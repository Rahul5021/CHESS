
import {
    useEffect,
    useRef,
    useState
} from 'react'

import ChessBoard from './components/ChessBoard'
import CapturedPieces from './components/CapturedPieces'
import EvaluationBar from './components/EvaluationBar'
import { playSound } from './utils/sounds'

import {
    DIFFICULTIES,
    type Difficulty
} from './difficulty'

import type {
    GameState,
    MoveKey,
    SearchResult
} from './types'

import './App.css'

function App() {

    const workerRef = useRef<Worker | null>(null)
    const busyRef = useRef(false)
    const [playerColour, setPlayerColour] = useState<'w' | 'b'>('w')
    const playerColourRef = useRef<'w' | 'b'>('w')
    const [nextColour, setNextColour] = useState<'w' | 'b' | 'random'>('w')

    const [game, setGame] =
        useState<GameState | null>(null)

    const [selected, setSelected] =
        useState<[number, number] | null>(null)

    const [promotionMoves, setPromotionMoves] =
        useState<MoveKey[]>([])

    const [search, setSearch] =
        useState<SearchResult | null>(null)

    const [soundEnabled, setSoundEnabled] = useState(true)

    const soundEnabledRef = useRef(true)

    const [busy, setBusy] = useState(false)

    const [difficulty, setDifficulty] =
        useState<Difficulty>('intermediate')

    const [timeLimit, setTimeLimit] = useState(0.5)
    const timeLimitRef = useRef(0.5)

    const [maxDepth, setMaxDepth] = useState(3)
    const maxDepthRef = useRef(3)

    const [status, setStatus] = useState(
        'Initialising engine...'
    )

    useEffect(() => {
        const worker = new Worker(
            new URL(
                './engine.worker.ts',
                import.meta.url
            ),
            { type: 'module' }
        )

        workerRef.current = worker

        let previousState: GameState | null = null

        function playStateSound(
            previous: GameState | null,
            current: GameState
        ) {
            if (!soundEnabledRef.current || !previous) {
                return
            }

            // Only play sounds when a new move is completed.
            if (
                current.moveHistory.length !==
                previous.moveHistory.length + 1
            ) {
                return
            }

            // Game termination takes priority.
            if (current.status.game_over) {
                playSound(
                    current.status.result === '1/2-1/2'
                        ? 'draw'
                        : 'gameOver'
                )
                return
            }

            const previousCaptures =
                previous.material.capturedByWhite.length +
                previous.material.capturedByBlack.length

            const currentCaptures =
                current.material.capturedByWhite.length +
                current.material.capturedByBlack.length

            if (currentCaptures > previousCaptures) {
                playSound('capture')
            } else {
                playSound('move')
            }
        }

        function updateBusy(value: boolean) {
            busyRef.current = value
            setBusy(value)
        }

        function receiveState(state: GameState) {

            playStateSound(previousState, state)
            previousState = state

            setGame(state)
            setSelected(null)
            setPromotionMoves([])

            if (state.status.game_over) {
                updateBusy(false)
                setStatus('Game over')
                return
            }

            if (state.whiteToMove !== (playerColourRef.current === 'w')) {
                updateBusy(true)
                setStatus('Computer is thinking...')

                worker.postMessage({
                    type: 'aiMove',
                    timeLimit: timeLimitRef.current,
                    maxDepth: maxDepthRef.current
                })

                return
            }

            updateBusy(false)
            setStatus('Your turn')
        }

        worker.onmessage = (event) => {
            const data = event.data

            switch (data.type) {

                case 'status':
                    setStatus(data.message)
                    break

                case 'ready':
                case 'state':
                    receiveState(data.state)
                    break

                case 'searching':
                    updateBusy(true)
                    setStatus('Computer is thinking...')
                    break

                case 'aiResult':
                    setSearch(data.search)
                    receiveState(data.state)
                    break

                case 'error':
                    updateBusy(false)
                    setStatus(`Error: ${data.message}`)
                    break
            }
        }

        worker.onerror = (event) => {
            updateBusy(false)
            setStatus(`Worker error: ${event.message}`)
            setGame(null)
        }

        return () => {
            worker.terminate()
            workerRef.current = null
            busyRef.current = false
        }
    }, [])

    const legalMoves = game && selected
        ? game.legalMoves.filter(
            move =>
                move[0] === selected[0] &&
                move[1] === selected[1]
        )
        : []

    const legalTargets: [number, number][] =
        legalMoves.map(move => [move[2], move[3]])

    function sendCommand(
        command: Record<string, unknown>
    ) {
        if (!workerRef.current || busyRef.current) {
            return
        }

        busyRef.current = true
        setBusy(true)
        workerRef.current.postMessage(command)
    }

    function submitMove(move: MoveKey) {
        setSelected(null)
        setPromotionMoves([])
        setStatus('Processing move...')

        sendCommand({
            type: 'move',
            move
        })
    }

    function handleSquareClick(
        row: number,
        col: number
    ) {
        if (
            !game ||
            busyRef.current ||
            game.status.game_over ||
            game.whiteToMove !== (playerColour === 'w') ||
            promotionMoves.length > 0
        ) return

        const matchingMoves = legalMoves.filter(
            move =>
                move[2] === row &&
                move[3] === col
        )

        if (matchingMoves.length > 1) {
            setPromotionMoves(matchingMoves)
            return
        }

        if (matchingMoves.length === 1) {
            submitMove(matchingMoves[0])
            return
        }

        if (
            selected?.[0] === row &&
            selected?.[1] === col
        ) {
            setSelected(null)
            return
        }

        if (game.board[row][col].startsWith(playerColour)) {
            setSelected([row, col])
        } else {
            setSelected(null)
        }
    }

    function newGame() {
        if (busyRef.current) return

        setSearch(null)
        setSelected(null)
        setPromotionMoves([])
        const colour = nextColour === 'random'
            ? (Math.random() < 0.5 ? 'w' : 'b')
            : nextColour
        playerColourRef.current = colour
        setPlayerColour(colour)
        sendCommand({ type: 'reset' })
    }

    function undoTurn() {
        if (busyRef.current || !game || game.moveHistory.length <= (playerColour === 'b' ? 1 : 0)) return

        setSearch(null)
        setSelected(null)
        setPromotionMoves([])
        sendCommand({ type: 'undo', playerColour: playerColourRef.current })
    }

    function changeDifficulty(value: Difficulty) {
        setDifficulty(value)

        if (value === 'custom') {
            return
        }

        const settings = DIFFICULTIES[value]

        setTimeLimit(settings.timeLimit)
        timeLimitRef.current = settings.timeLimit

        setMaxDepth(settings.maxDepth)
        maxDepthRef.current = settings.maxDepth
    }


    return (
        <main className="app">

            <header className="app-header">
                <div>
                    <h1>♞ CHESS</h1>
                    <p>Original Python chess engine</p>
                </div>

                <span className="engine-status">
                    {game ? '● Engine ready' : 'Loading'}
                </span>
            </header>

            {!game ? (
                <div className="loading-panel">
                    {status}
                </div>
            ) : (
                <div className="game-layout">

                    <section className="board-section">

                        <div className="player-bar">
                            <div className="player-details">
                                <strong>{playerColour === 'w' ? '♚' : '♔'} Computer</strong>

                                <CapturedPieces
                                    pieces={playerColour === 'w' ? game.material.capturedByBlack : game.material.capturedByWhite}
                                    advantage={
                                        playerColour === 'w' ? -game.material.materialAdvantage : game.material.materialAdvantage
                                    }
                                />
                            </div>

                            <span>Custom Python AI</span>
                        </div>

                        <div className="board-with-evaluation">

                            <EvaluationBar
                                playerColour={playerColour}
                                score={
                                    search?.score != null
                                        ? (playerColour === 'w' ? -search.score : search.score)
                                        : null
                                }
                                result={game.status.result}
                            />

                            <ChessBoard
                                playerColour={playerColour}
                                board={game.board}
                                selected={selected}
                                legalTargets={legalTargets}
                                disabled={
                                    busy ||
                                    game.whiteToMove !== (playerColour === 'w') ||
                                    game.status.game_over ||
                                    promotionMoves.length > 0
                                }
                                onSquareClick={handleSquareClick}
                                lastMove={game.lastMove}
                                checkedKing={game.checkedKing}
                            />

                        </div>

                        <div className="player-bar">
                            <div className="player-details">
                                <strong>{playerColour === 'w' ? '♔' : '♚'} You</strong>

                                <CapturedPieces
                                    pieces={playerColour === 'w' ? game.material.capturedByWhite : game.material.capturedByBlack}
                                    advantage={
                                        playerColour === 'w' ? game.material.materialAdvantage : -game.material.materialAdvantage
                                    }
                                />
                            </div>

                            <span>{playerColour === 'w' ? 'White' : 'Black'}</span>
                        </div>

                        <div
                            className="game-status"
                            aria-live="polite"
                        >
                            {status}
                        </div>

                        {game.status.game_over && (
                            <div className="game-over">
                                <h2>Game over</h2>
                                <p>{game.status.result}</p>
                                <p>{game.status.reason}</p>
                            </div>
                        )}

                    </section>

                    <aside className="sidebar">

                        <section className="panel">
                            <h2>Game controls</h2>

                            <label htmlFor="next-colour">Play as (next game)</label>
                            <select
                                id="next-colour"
                                value={nextColour}
                                disabled={busy}
                                onChange={event => setNextColour(event.target.value as 'w' | 'b' | 'random')}
                                style={{ marginBottom: 12 }}
                            >
                                <option value="w">White</option>
                                <option value="b">Black</option>
                                <option value="random">Random</option>
                            </select>

                            <div className="controls">
                                <button
                                    disabled={busy}
                                    onClick={newGame}
                                >
                                    New game
                                </button>

                                <button
                                    disabled={
                                        busy ||
                                        game.moveHistory.length <= (playerColour === 'b' ? 1 : 0)
                                    }
                                    onClick={undoTurn}
                                >
                                    Undo turn
                                </button>
                            </div>

                            <label htmlFor="difficulty">
                                AI difficulty
                            </label>

                            <select
                                id="difficulty"
                                value={difficulty}
                                disabled={busy}
                                onChange={event =>
                                    changeDifficulty(
                                        event.target.value as Difficulty
                                    )
                                }
                            >
                                {Object.entries(DIFFICULTIES).map(
                                    ([key, settings]) => (
                                        <option key={key} value={key}>
                                            {settings.label}
                                        </option>
                                    )
                                )}

                                <option value="custom">
                                    Custom
                                </option>
                            </select>

                            {difficulty === 'custom' && (
                                <div className="custom-difficulty">

                                    <label htmlFor="max-depth">
                                        Maximum depth: {maxDepth}
                                    </label>

                                    <input
                                        id="max-depth"
                                        type="range"
                                        min={1}
                                        max={8}
                                        step={1}
                                        value={maxDepth}
                                        disabled={busy}
                                        onChange={event => {
                                            const value = Number(event.target.value)

                                            setMaxDepth(value)
                                            maxDepthRef.current = value
                                        }}
                                    />

                                    <label htmlFor="thinking-time">
                                        Thinking time: {timeLimit} seconds
                                    </label>

                                    <input
                                        id="thinking-time"
                                        type="range"
                                        min={0.1}
                                        max={5}
                                        step={0.05}
                                        value={timeLimit}
                                        disabled={busy}
                                        onChange={event => {
                                            const value = Number(event.target.value)

                                            setTimeLimit(value)
                                            timeLimitRef.current = value
                                        }}
                                    />

                                </div>
                            )}

                            <div className="difficulty-summary">
                                <span>Maximum depth: {maxDepth}</span>
                                <span>Time budget: {timeLimit * 1000} ms</span>
                            </div>

                            <label className="sound-toggle">
                                <input
                                    type="checkbox"
                                    checked={soundEnabled}
                                    onChange={event => {
                                        const enabled = event.target.checked

                                        soundEnabledRef.current = enabled
                                        setSoundEnabled(enabled)
                                    }}
                                />
                                Enable sound effects
                            </label>
                        </section>

                        <section className="panel">
                            <h2>Engine analysis</h2>

                            {search ? (
                                <dl className="statistics">
                                    <dt>Best move</dt>
                                    <dd>{search.move}</dd>

                                    <dt>Score (AI perspective)</dt>
                                    <dd>{search.score ?? '—'}</dd>

                                    <dt>Completed depth</dt>
                                    <dd>{search.completedDepth}</dd>

                                    <dt>Completed-search nodes</dt>
                                    <dd>
                                        {search.nodes.toLocaleString()}
                                    </dd>

                                    <dt>Thinking time</dt>
                                    <dd>
                                        {search.elapsedMs.toFixed(0)} ms
                                    </dd>

                                    <dt>TT hits</dt>
                                    <dd>{search.ttHits}</dd>
                                </dl>
                            ) : (
                                <p>Waiting for the first AI move.</p>
                            )}
                        </section>

                        <section className="panel">
                            <h2>Move history</h2>

                            <div className="move-history">
                                {game.moveHistory.length === 0
                                    ? <p>No moves played yet.</p>
                                    : Array.from(
                                        {
                                            length: Math.ceil(
                                                game.moveHistory.length / 2
                                            )
                                        },
                                        (_, i) => (
                                            <div
                                                className="move-row"
                                                key={i}
                                            >
                                                <span>{i + 1}.</span>
                                                <span>
                                                    {game.moveHistory[i * 2]}
                                                </span>
                                                <span>
                                                    {game.moveHistory[i * 2 + 1]}
                                                </span>
                                            </div>
                                        )
                                    )
                                }
                            </div>
                        </section>

                    </aside>

                </div>
            )}

            {promotionMoves.length > 0 && (
                <div className="modal-backdrop">
                    <div className="promotion-modal">
                        <h2>Promote your pawn</h2>

                        <div className="promotion-options">
                            {promotionMoves.map(move => (
                                <button
                                    key={move[4]}
                                    onClick={() => submitMove(move)}
                                >
                                    {move[4]}
                                </button>
                            ))}
                        </div>

                        <button
                            onClick={() => setPromotionMoves([])}
                        >
                            Cancel
                        </button>
                    </div>
                </div>
            )}

        </main>
    )
}

export default App
