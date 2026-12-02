import { Router, Request, Response } from 'express'
import User from '../models/User'
import { authenticate } from '../middleware/auth'

const router = Router()

// POST /auth/login
router.post('/login', async (req: Request, res: Response) => {
    try {
        const { username, password } = req.body

        if (
            typeof username !== 'string' ||
            typeof password !== 'string' ||
            !username.trim() ||
            !password
        ) {
            return res.status(400).json({
                message: 'Username and password are required',
            })
        }

        const user = await User.findOne({
            username: username.trim().toLowerCase(),
        }).select('+password')

        if (!user || !(await user.comparePassword(password))) {
            return res.status(401).json({
                message: 'Invalid username or password',
            })
        }

        req.session.userId = user._id.toString()

        return res.json({
            message: 'Login successful',
            user: {
                id: user._id.toString(),
                username: user.username,
            },
        })
    } catch (error) {
        console.error('Login error:', error)

        return res.status(500).json({
            message: 'Internal server error',
        })
    }
})

// POST /auth/logout
router.post('/logout', authenticate, (req: Request, res: Response) => {
    req.session.destroy((error) => {
        if (error) {
            return res.status(500).json({
                message: 'Logout failed',
            })
        }

        res.clearCookie('sid')

        return res.json({
            message: 'Logout successful',
        })
    })
})

// GET /auth/me
router.get('/me', authenticate, (req: Request, res: Response) => {
    return res.json({
        user: req.user,
    })
})

export default router