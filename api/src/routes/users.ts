import { Router, Request, Response } from "express";
import mongoose from "mongoose";
import User from "../models/User";
import { authenticate } from "../middleware/auth";
import { normalizeUsername, passwordError } from "../validation";

const router = Router();

// Everything here requires an admin session.
router.use(authenticate);

// GET /api/users
router.get("/", async (_req: Request, res: Response) => {
  try {
    const users = await User.find({}, { username: 1, createdAt: 1 }).sort({
      createdAt: 1,
    });

    return res.json({
      users: users.map((user) => ({
        id: user._id.toString(),
        username: user.username,
        createdAt: user.get("createdAt"),
      })),
    });
  } catch (error) {
    console.error("User list error:", error);
    return res.status(500).json({ message: "Could not list users" });
  }
});

// POST /api/users
// Create another admin account from the admin panel.
router.post("/", async (req: Request, res: Response) => {
  try {
    const username = normalizeUsername(req.body?.username);
    if (!username) {
      return res.status(400).json({
        message:
          "Username must be 3-32 characters: letters, numbers, _ . or -",
      });
    }

    const invalidPassword = passwordError(req.body?.password);
    if (invalidPassword) {
      return res.status(400).json({ message: invalidPassword });
    }

    if (await User.exists({ username })) {
      return res.status(409).json({ message: "Username already exists" });
    }

    const user = await User.create({ username, password: req.body.password });

    return res.status(201).json({
      message: "User created successfully",
      user: {
        id: user._id.toString(),
        username: user.username,
        createdAt: user.get("createdAt"),
      },
    });
  } catch (error) {
    console.error("User creation error:", error);
    return res.status(500).json({ message: "Could not create user" });
  }
});

// PUT /api/users/me/password
router.put("/me/password", async (req: Request, res: Response) => {
  try {
    const { currentPassword, newPassword } = req.body ?? {};

    if (typeof currentPassword !== "string") {
      return res.status(400).json({ message: "Current password is required" });
    }

    const invalidPassword = passwordError(newPassword);
    if (invalidPassword) {
      return res.status(400).json({ message: invalidPassword });
    }

    const user = await User.findById(req.user!.id).select("+password");
    if (!user || !(await user.comparePassword(currentPassword))) {
      return res.status(401).json({ message: "Current password is incorrect" });
    }

    user.password = newPassword;
    await user.save();

    // Log out every other session for this user.
    await mongoose.connection
      .collection("sessions")
      .deleteMany({
        _id: { $ne: req.sessionID as any },
        session: { $regex: `"userId":"${user._id.toString()}"` },
      });

    return res.json({ message: "Password changed" });
  } catch (error) {
    console.error("Password change error:", error);
    return res.status(500).json({ message: "Could not change password" });
  }
});

// DELETE /api/users/:id
router.delete("/:id", async (req: Request, res: Response) => {
  try {
    const id = String(req.params.id);

    if (!mongoose.isValidObjectId(id)) {
      return res.status(400).json({ message: "Invalid user id" });
    }

    if (id === req.user!.id) {
      return res
        .status(400)
        .json({ message: "You cannot delete your own account" });
    }

    if ((await User.countDocuments()) <= 1) {
      return res
        .status(400)
        .json({ message: "Cannot delete the last admin account" });
    }

    const deleted = await User.findByIdAndDelete(id);
    if (!deleted) {
      return res.status(404).json({ message: "User not found" });
    }

    // The auth middleware rejects sessions for deleted users, but remove
    // them right away too.
    await mongoose.connection
      .collection("sessions")
      .deleteMany({ session: { $regex: `"userId":"${id}"` } });

    return res.json({ message: "User deleted" });
  } catch (error) {
    console.error("User deletion error:", error);
    return res.status(500).json({ message: "Could not delete user" });
  }
});

export default router;
