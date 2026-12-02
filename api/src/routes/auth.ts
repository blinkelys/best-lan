import { Router, Request, Response } from 'express'
import User from '../models/User'
import bcrypt from 'bcryptjs'
import { authenticate } from '../middleware/auth'
import { createFailureLimiter } from '../middleware/rateLimit'

const router = Router()

// 10 failed logins per IP per 15 minutes.
const loginLimiter = createFailureLimiter(10, 15 * 60 * 1000)

// Hash of a random string, compared against when the username doesn't exist.
const DUMMY_HASH = bcrypt.hashSync('timing-safe-dummy-password', 12)

// POST /auth/login
router.post('/login', loginLimiter.middleware, async (req: Request, res: Response) => {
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

        // Always run bcrypt, so response time doesn't reveal whether the
        // username exists.
        const passwordMatches = user
            ? await user.comparePassword(password)
            : (await bcrypt.compare(password, DUMMY_HASH), false)

        if (!user || !passwordMatches) {
            loginLimiter.recordFailure(req)
            return res.status(401).json({
                message: 'Invalid username or password',
            })
        }

        loginLimiter.reset(req)

        // New session ID on login, to prevent session fixation.
        await new Promise<void>((resolve, reject) =>
            req.session.regenerate((error) => (error ? reject(error) : resolve()))
        )

        req.session.userId = user._id.toString()

        await new Promise<void>((resolve, reject) =>
            req.session.save((error) => (error ? reject(error) : resolve()))
        )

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