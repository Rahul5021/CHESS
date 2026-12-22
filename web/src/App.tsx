
import {
    useEffect,
    useRef,
    useState
} from 'react'

import ChessBoard from './components/ChessBoard'

import type {
    GameState,
    MoveKey,
    SearchResult
} from './types'

import './App.css'

function App() {

    const workerRef = useRef<Worker | null>(null)
    const busyRef = useRef(false)

    const [game, setGame] =
        useState<GameState | null>(null)

    const [selected, setSelected] =
        useState<[number, number] | null>(null)

    const [promotionMoves, setPromotionMoves] =
        useState<MoveKey[]>([])

    const [search, setSearch] =
        useState<SearchResult | null>(null)

    const [busy, setBusy] = useState(false)

    const [timeLimit, setTimeLimit] = useState(1)

    const timeLimitRef = useRef(1)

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

        function updateBusy(value: boolean) {
            busyRef.current = value
            setBusy(value)
        }

        function receiveState(state: GameState) {

            setGame(state)
            setSelected(null)
            setPromotionMoves([])

            if (state.status.game_over) {
                updateBusy(false)
                setStatus('Game over')
                return
            }

            if (!state.whiteToMove) {
                updateBusy(true)
                setStatus('Computer is thinking...')

                worker.postMessage({
                    type: 'aiMove',
                    timeLimit: timeLimitRef.current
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
            !game.whiteToMove ||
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

        if (game.board[row][col].startsWith('w')) {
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
        sendCommand({ type: 'reset' })
    }

    function undoTurn() {
        if (busyRef.current) return

        setSearch(null)
        setSelected(null)
        setPromotionMoves([])
        sendCommand({ type: 'undo' })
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
                            <strong>♚ Computer</strong>
                            <span>Custom Python AI</span>
                        </div>

                        <ChessBoard
                            board={game.board}
                            selected={selected}
                            legalTargets={legalTargets}
                            disabled={
                                busy ||
                                !game.whiteToMove ||
                                game.status.game_over ||
                                promotionMoves.length > 0
                            }
                            onSquareClick={handleSquareClick}
                            lastMove={game.lastMove}
                            checkedKing={game.checkedKing}
                        />

                        <div className="player-bar">
                            <strong>♔ You</strong>
                            <span>White</span>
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
                                        game.moveHistory.length === 0
                                    }
                                    onClick={undoTurn}
                                >
                                    Undo turn
                                </button>
                            </div>

                            <label htmlFor="thinking-time">
                                AI thinking time
                            </label>

                            <select
                                id="thinking-time"
                                value={timeLimit}
                                disabled={busy}
                                onChange={event => {
                                    const value =
                                        Number(event.target.value)

                                    timeLimitRef.current = value
                                    setTimeLimit(value)
                                }}
                            >
                                <option value={0.1}>
                                    100 milliseconds
                                </option>
                                <option value={0.5}>
                                    500 milliseconds
                                </option>
                                <option value={1}>
                                    1 second
                                </option>
                                <option value={2}>
                                    2 seconds
                                </option>
                                <option value={5}>
                                    5 seconds
                                </option>
                            </select>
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
                                                <span>{i+1}.</span>
                                                <span>
                                                    {game.moveHistory[i*2]}
                                                </span>
                                                <span>
                                                    {game.moveHistory[i*2+1]}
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
