import { Router, Request, Response } from "express";
import { authenticate } from "../middleware/auth";
import { botRequest, BotApiError } from "../botClient";

const router = Router();

// Everything here requires an admin session.
router.use(authenticate);

const proxy =
  (method: "GET" | "PUT", path: string) =>
  async (req: Request, res: Response) => {
    try {
      const data = await botRequest(
        method,
        path,
        method === "PUT" ? req.body : undefined,
      );
      return res.json(data);
    } catch (error) {
      if (error instanceof BotApiError) {
        return res.status(error.status).json({ message: error.message });
      }
      console.error("Bot proxy error:", error);
      return res.status(500).json({ message: "Internal server error" });
    }
  };

// GET /api/bot/status
router.get("/status", proxy("GET", "/status"));
// GET /api/bot/server
router.get("/server", proxy("GET", "/server"));
// GET /api/bot/commands
router.get("/commands", proxy("GET", "/commands"));
// GET /api/bot/activity
router.get("/activity", proxy("GET", "/activity"));
// GET /api/bot/config
router.get("/config", proxy("GET", "/config"));
// PUT /api/bot/config
router.put("/config", proxy("PUT", "/config"));

export default router;
