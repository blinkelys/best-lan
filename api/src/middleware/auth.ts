import { Request, Response, NextFunction } from 'express'
import User from '../models/User'

declare module 'express-session' {
    interface SessionData {
        userId?: string
    }
}

declare global {
    namespace Express {
        interface Request {
            user?: {
                id: string
                username: string
            }
        }
    }
}

export const authenticate = async (
    req: Request,
    res: Response,
    next: NextFunction
) => {
    try {
        const userId = req.session.userId

        if (!userId) {
            return res.status(401).json({
                message: 'Authentication required',
            })
        }

        const user = await User.findById(userId)

        if (!user) {
            req.session.destroy(() => {})

            return res.status(401).json({
                message: 'User no longer exists',
            })
        }

        req.user = {
            id: user._id.toString(),
            username: user.username,
        }

        next()
    } catch (error) {
        console.error('Authentication error:', error)

        return res.status(500).json({
            message: 'Authentication error',
        })
    }
}