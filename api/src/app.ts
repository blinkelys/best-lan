import express, { NextFunction, Request, Response } from "express";
import dotenv from "dotenv";
import cors from "cors";
import { connectDB, mongoUri } from "./db";
import MongoStore from "connect-mongo";
import session from "express-session";

// Init dotenv
dotenv.config();

// Local vars
const app = express();
const PORT = process.env.PORT || 5000;
const clientOrigins = (process.env.CLIENT_URL || "http://localhost:8080")
  .split(",")
  .map((origin) => origin.trim())
  .filter(Boolean);

const corsConfig = {
  origin: (
    origin: string | undefined,
    callback: (err: Error | null, allow?: boolean) => void,
  ) => {
    // Same-origin / server-side / proxied requests often omit Origin
    if (!origin || clientOrigins.includes(origin)) {
      callback(null, true);
      return;
    }
    callback(null, false);
  },
  credentials: true,
  methods: ["GET", "POST", "PUT", "DELETE"],
  allowedHeaders: ["Content-Type", "Authorization"],
  optionsSuccessStatus: 200,
};

app.use(cors(corsConfig));

// Json support
app.use(express.json());

// Trust only the nginx proxy in front of the API (one hop). "true" would
// let clients spoof their IP with X-Forwarded-For and dodge rate limits.
app.set("trust proxy", Number(process.env.TRUST_PROXY_HOPS ?? 1));

// Session config
const SESSION_SECRET = process.env.SESSION_SECRET;
if (!SESSION_SECRET || SESSION_SECRET.length < 32 || SESSION_SECRET.startsWith("replace_with")) {
  throw new Error("SESSION_SECRET must be set to a random string of at least 32 characters");
}

const SESSION_TTL_MS = 8 * 60 * 60 * 1000; // 8 hours

app.use(
  session({
    name: "sid",
    secret: SESSION_SECRET,
    resave: false,
    saveUninitialized: false,
    // Extend the session on activity; idle sessions expire after the TTL.
    rolling: true,
    store: MongoStore.create({
      mongoUrl: mongoUri,
      collectionName: "sessions",
      ttl: SESSION_TTL_MS / 1000,
    }),
    cookie: {
      httpOnly: true,
      // The panel and API share an origin, so strict blocks CSRF without
      // breaking anything.
      sameSite: "strict",
      secure: process.env.NODE_ENV === "production",
      maxAge: SESSION_TTL_MS,
    },
  }),
);

// Run DB
connectDB();

import authRoutes from './routes/auth'
import botRoutes from './routes/bot'
import userRoutes from './routes/users'
app.use('/api/auth', authRoutes)
app.use('/api/bot', botRoutes)
app.use('/api/users', userRoutes)

// Start the server
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));