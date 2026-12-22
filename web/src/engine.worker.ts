
import {
    loadPyodide,
    version,
    type PyodideInterface
} from 'pyodide'

let pyodide: PyodideInterface | null = null
let ready = false

async function initialiseEngine() {
    try {
        self.postMessage({
            type: 'status',
            message: 'Loading Python runtime...'
        })

        pyodide = await loadPyodide({
            indexURL:
                `https://cdn.jsdelivr.net/pyodide/v${version}/full/`
        })

        self.postMessage({
            type: 'status',
            message: 'Loading chess engine...'
        })

        const files = [
            'chess_engine.py',
            'chess_ai.py',
            'fen.py',
            'zobrist.py',
            'transposition_table.py',
            'browser_bridge.py'
        ]

        for (const file of files) {
            const response = await fetch(
                `${import.meta.env.BASE_URL}engine/${file}`
            )

            if (!response.ok) {
                throw new Error(`Failed to load ${file}`)
            }

            pyodide.FS.writeFile(
                file,
                await response.text()
            )
        }

        const result = pyodide.runPython(`
import sys
sys.path.insert(0, ".")

from browser_bridge import (
    get_state,
    reset_game,
    play_move,
    play_ai_move,
    undo_move,
    benchmark_search
)

get_state()
        `)

        ready = true

        self.postMessage({
            type: 'ready',
            state: JSON.parse(result)
        })

    } catch (error) {
        self.postMessage({
            type: 'error',
            message: String(error)
        })
    }
}

function callPython(
    name: string,
    ...args: (string | number)[]
) {
    if (!pyodide || !ready) {
        throw new Error('Engine not ready')
    }

    const fn = pyodide.globals.get(name)

    try {
        return JSON.parse(fn(...args))
    } finally {
        fn.destroy()
    }
}

self.onmessage = (event) => {
    try {
        const data = event.data

        switch (data.type) {

            case 'move': {
                const [sr, sc, er, ec, promotion] =
                    data.move

                const state = promotion == null
                    ? callPython(
                        'play_move', sr, sc, er, ec
                    )
                    : callPython(
                        'play_move',
                        sr, sc, er, ec, promotion
                    )

                self.postMessage({
                    type: 'state',
                    state
                })

                break
            }

            case 'aiMove': {
                self.postMessage({
                    type: 'searching'
                })

                const result = callPython(
                    'play_ai_move',
                    data.timeLimit,
                    data.maxDepth ?? 8
                )

                self.postMessage({
                    type: 'aiResult',
                    ...result
                })

                break
            }

            case 'reset': {
                self.postMessage({
                    type: 'state',
                    state: callPython('reset_game')
                })

                break
            }

            case 'undo': {
                const playerIsWhite =
                    data.playerColour !== 'b'

                let state = callPython('undo_move')

                if (
                    state.whiteToMove !== playerIsWhite &&
                    state.moveHistory.length > 0
                ) {
                    state = callPython('undo_move')
                }

                self.postMessage({
                    type: 'state',
                    state
                })

                break
            }

            default:
                throw new Error('Unknown command')
        }

    } catch (error) {
        self.postMessage({
            type: 'error',
            message: String(error)
        })
    }
}

initialiseEngine()
