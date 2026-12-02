import { Request, Response, NextFunction } from "express";

interface Entry {
  count: number;
  resetAt: number;
}

// Simple in-memory limiter for failed login attempts. Fine for a single
// API instance; use a shared store (e.g. MongoDB/Redis) if you scale out.
export const createFailureLimiter = (maxFailures: number, windowMs: number) => {
  const entries = new Map<string, Entry>();

  const cleanup = setInterval(() => {
    const now = Date.now();
    for (const [key, entry] of entries) {
      if (entry.resetAt <= now) entries.delete(key);
    }
  }, windowMs);
  cleanup.unref();

  const keyFor = (req: Request) => req.ip || "unknown";

  return {
    // Block the request if this client has too many recent failures.
    middleware: (req: Request, res: Response, next: NextFunction) => {
      const entry = entries.get(keyFor(req));

      if (entry && entry.resetAt > Date.now() && entry.count >= maxFailures) {
        const retryAfter = Math.ceil((entry.resetAt - Date.now()) / 1000);
        res.setHeader("Retry-After", String(retryAfter));
        return res.status(429).json({
          message: "Too many failed login attempts. Try again later.",
        });
      }

      next();
    },

    recordFailure: (req: Request) => {
      const key = keyFor(req);
      const now = Date.now();
      const entry = entries.get(key);

      if (!entry || entry.resetAt <= now) {
        entries.set(key, { count: 1, resetAt: now + windowMs });
      } else {
        entry.count += 1;
      }
    },

    reset: (req: Request) => {
      entries.delete(keyFor(req));
    },
  };
};
