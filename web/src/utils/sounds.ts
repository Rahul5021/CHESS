type SoundType = 'move' | 'capture' | 'gameOver' | 'draw'

const soundFiles: Record<SoundType, string> = {
    move: 'move-self.wav',
    capture: 'capture.wav',
    gameOver: 'game_over.wav',
    draw: 'draw.wav'
}

export function playSound(type: SoundType) {
    const audio = new Audio(
        `${import.meta.env.BASE_URL}sounds/${soundFiles[type]}`
    )

    audio.volume = 0.5

    void audio.play().catch(error => {
        console.warn('Sound playback failed:', error)
    })
}