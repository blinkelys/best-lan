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
app.use(
  session({
    name: "sid",
    secret: process.env.SESSION_SECRET!,
    resave: false,
    saveUninitialized: false,
    store: MongoStore.create({
      mongoUrl: mongoUri,
      collectionName: "sessions",
    }),
    cookie: {
      httpOnly: true,
      sameSite: "lax",
      secure: process.env.NODE_ENV === "production",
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