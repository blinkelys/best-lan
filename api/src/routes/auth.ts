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

// POST /auth/users
// Create another admin account from the admin panel.
router.post('/users', authenticate, async (req: Request, res: Response) => {
    try {
        const { username, password } = req.body

        if (
            typeof username !== 'string' ||
            typeof password !== 'string' ||
            !username.trim() ||
            password.length < 12
        ) {
            return res.status(400).json({
                message: 'Username is required and password must be at least 12 characters',
            })
        }

        const normalizedUsername = username.trim().toLowerCase()

        const existingUser = await User.findOne({
            username: normalizedUsername,
        })

        if (existingUser) {
            return res.status(409).json({
                message: 'Username already exists',
            })
        }

        const user = await User.create({
            username: normalizedUsername,
            password,
        })

        return res.status(201).json({
            message: 'User created successfully',
            user: {
                id: user._id.toString(),
                username: user.username,
            },
        })
    } catch (error) {
        console.error('User creation error:', error)

        return res.status(500).json({
            message: 'Could not create user',
        })
    }
})

export default router