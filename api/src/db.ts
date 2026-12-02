import dotenv from "dotenv";
dotenv.config();

import mongoose from "mongoose";

const { DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, DB_AUTHSOURCE } =
  process.env;

if (
  !DB_USER ||
  !DB_PASS ||
  !DB_HOST ||
  !DB_PORT ||
  !DB_NAME ||
  !DB_AUTHSOURCE
) {
  throw new Error(
    "Missing required environment variables for MongoDB connection",
  );
}

export const mongoUri = `mongodb://${DB_USER}:${encodeURIComponent(
  DB_PASS,
)}@${DB_HOST}:${DB_PORT}/${DB_NAME}?authSource=${DB_AUTHSOURCE}`;

export const connectDB = async (): Promise<void> => {
  try {
    await mongoose.connect(mongoUri);
    console.log("MongoDB connected successfully");
  } catch (err) {
    console.error("MongoDB connection error:", err);
    process.exit(1);
  }
};