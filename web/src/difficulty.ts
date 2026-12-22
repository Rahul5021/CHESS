export type Difficulty =
    | 'beginner'
    | 'easy'
    | 'intermediate'
    | 'advanced'
    | 'expert'
    | 'custom'

export const DIFFICULTIES = {
    beginner: {
        label: 'Beginner',
        maxDepth: 1,
        timeLimit: 0.1
    },
    easy: {
        label: 'Easy',
        maxDepth: 2,
        timeLimit: 0.25
    },
    intermediate: {
        label: 'Intermediate',
        maxDepth: 3,
        timeLimit: 0.5
    },
    advanced: {
        label: 'Advanced',
        maxDepth: 5,
        timeLimit: 2
    },
    expert: {
        label: 'Expert',
        maxDepth: 8,
        timeLimit: 5
    }
} as const