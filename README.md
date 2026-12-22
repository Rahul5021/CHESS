# CHESS — Custom AI Chess Engine

![Python](https://img.shields.io/badge/Python-Engine-3776AB)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6)
![Tests](https://img.shields.io/badge/Tests-600%20Passed-brightgreen)
![CI](https://github.com/Rahul5021/CHESS/actions/workflows/ci.yml/badge.svg?branch=main)
![Cloudflare](https://img.shields.io/badge/Cloudflare-Deployed-F38020)

A browser-based chess application powered by a custom Python chess engine, featuring optimised adversarial search, WebAssembly execution and a responsive React interface.

## Live Demo

**[Play CHESS Online](https://chess.rahulagrawal.com.np)**

![CHESS web application](docs/images/chess-web-demo.png)

No installation or account required.

## Project Overview

Originally developed as a desktop Python chess game, this project evolved into a publicly accessible web application.

The chess engine implements its own move generation, game state management, positional evaluation and AI search algorithms without relying on Stockfish or an external chess engine.

Python executes directly inside the browser through Pyodide and WebAssembly, with AI computation isolated in a Web Worker.

## Features

### Chess Engine

- Legal move generation and validation
- Check, checkmate and stalemate detection
- Castling and en passant
- Pawn promotion with four piece choices
- FEN position loading
- Move history and undo
- Position repetition tracking
- Fifty-move and seventy-five-move rule detection
- Common insufficient-material draw detection
- Zobrist position hashing

### Artificial Intelligence

- Negamax search with alpha-beta pruning
- Principal Variation Search (PVS)
- MVV-LVA move ordering
- Transposition tables
- Iterative deepening
- Time-controlled search
- Mate-distance scoring
- Centipawn-based positional evaluation
- Search performance instrumentation

### Web Application

- Play as White, Black or Random
- Five difficulty presets and custom search settings
- Desktop drag-and-drop
- Mobile tap-to-move
- Legal move and check highlighting
- Evaluation bar
- Captured pieces and material advantage
- Move history
- Engine analysis statistics
- Sound effects with mute control
- Responsive desktop and mobile layouts

## System Architecture

```mermaid
flowchart TD
    A[React and TypeScript UI] <-->|Worker messages| B[Web Worker]
    B <--> C[Pyodide / WebAssembly]
    C <--> D[Python Browser Bridge]
    D <--> E[Chess Engine]
    D <--> F[AI Search]
    F <--> G[Transposition Table]
    E <--> H[Position Hashing and History]
```

The application is hosted using Cloudflare Workers with static assets.

Chess computation takes place on the client rather than a dedicated backend server. The Python runtime is loaded from a CDN during initialisation.

## Testing and Validation

The engine passed 600 automated Python tests during release validation.

### Move Generation Benchmarks

Standard perft benchmarks were used to validate legal move generation.

| Position | Depth | Expected Nodes | Actual Nodes |
|---|---:|---:|---:|
| Starting position | 1 | 20 | 20 |
| Starting position | 2 | 400 | 400 |
| Starting position | 3 | 8,902 | 8,902 |
| Starting position | 4 | 197,281 | 197,281 |
| Kiwipete | 1 | 48 | 48 |
| Kiwipete | 2 | 2,039 | 2,039 |
| Kiwipete | 3 | 97,862 | 97,862 |

All seven benchmark results matched their expected node counts.

## Search Performance

Search algorithms were evaluated using controlled benchmark positions, repeated measurements and comparisons against reference implementations.

### Principal Variation Search

Depth-3 comparison across ten benchmark positions:

| Metric | Negamax | PVS |
|---|---:|---:|
| Search nodes | 7,122 | 6,939 |
| Aggregate median execution time | 1.2307 s | 1.1041 s |

Results:

- 2.57% aggregate node reduction
- 1.11x measured aggregate speedup
- Identical evaluated scores across all ten positions
- Identical selected moves across all ten positions

[Detailed PVS benchmark methodology](docs/benchmarks/pvs.md)

Performance improvements are specific to the tested configurations and positions. No universal speedup or Elo improvement is claimed.

## Technology Stack

| Layer | Technologies |
|---|---|
| Chess engine | Python |
| Artificial intelligence | Adversarial search, heuristic evaluation |
| Frontend | React, TypeScript, CSS |
| Browser execution | Pyodide, WebAssembly |
| Concurrency | Web Workers |
| Build tooling | Vite |
| Testing | pytest, perft benchmarks |
| CI | GitHub Actions |
| Deployment | Cloudflare Workers, Wrangler |

## Repository Structure

```text
CHESS/
├── chess_engine.py
├── chess_ai.py
├── browser_bridge.py
├── fen.py
├── zobrist.py
├── transposition_table.py
├── benchmark_engine.py
├── benchmark_positions.py
├── tests/
├── docs/
├── web/
│   ├── public/
│   │   ├── engine/
│   │   ├── pieces/
│   │   └── sounds/
│   ├── src/
│   ├── package.json
│   └── wrangler.jsonc
└── .github/
    └── workflows/
```

## Local Development

### Clone the Repository

```bash
git clone https://github.com/Rahul5021/CHESS.git
cd CHESS
```

### Run Python Tests

```bash
python -m pip install pytest
python -m pytest -q
```

### Run Move Generation Benchmarks

```bash
python benchmark_engine.py
python benchmark_positions.py
```

### Start the Web Application

```bash
cd web
npm ci
npm run dev
```

### Build for Production

```bash
npm run build
npm run preview
```

### Cloudflare Local Preview

```bash
npm run build
npm run preview:cloudflare
```

Development and CI were validated using Python 3.14 and Node.js 26.

## Continuous Integration

GitHub Actions automates:

- Python regression testing
- Move generation benchmark execution
- TypeScript compilation
- Vite production builds
- Cloudflare deployment dry-run validation

Production hosting is configured through Cloudflare's GitHub integration.

## Current Limitations

- Difficulty presets are not calibrated against Elo ratings.
- Search performance depends on the user's device.
- Mobile gameplay currently uses tap-to-move rather than touch dragging.
- Multiplayer and persistent game storage are not implemented.
- Full FIDE draw-claim workflows are not implemented.
- Initial loading requires access to the Python runtime CDN.

## Future Development

- Opening book integration
- Quiescence search
- Advanced evaluation heuristics
- Playing-strength benchmarking
- Mobile touch dragging
- PGN import and export
- Online multiplayer

## Third-Party Assets

Chess piece graphics and sound effects are third-party assets. Their original sources, specific licences and attribution requirements are being verified.

## Author

**Rahul Agrawal**

MSc student with interests in artificial intelligence, data science, algorithms and software engineering.

- [Professional Portfolio](https://rahulagrawal.com.np)
- [GitHub](https://github.com/Rahul5021)
- [Live Chess Application](https://chess.rahulagrawal.com.np)

## Acknowledgements

The original desktop implementation drew inspiration and guidance from a [Python chess-engine tutorial series](https://www.youtube.com/watch?v=EnYui0e73Rs&list=PLBwF487qi8MGU81nDGaeNE1EnNEPYWKY_).

The project has since been extended with improved chess-rule handling, search optimisation, automated testing, experimental benchmarking and browser-based deployment.

The chess piece graphics were obtained from the [image resources associated with the original tutorial](https://drive.google.com/drive/folders/1qH7IQj5lj7o3MQIb5TAZhsDr_5f9p8aq).