// Create the first admin account (or reset a password).
//
// Credentials are read from environment variables, not CLI arguments,
// so the password does not show up in `ps` output:
//
//   ADMIN_USERNAME=admin ADMIN_PASSWORD='...' npm run create-admin
//
// Set ADMIN_RESET=1 to overwrite the password of an existing user.
import mongoose from "mongoose";
import { connectDB } from "../db";
import User from "../models/User";
import { normalizeUsername, passwordError } from "../validation";

const main = async () => {
  const username = normalizeUsername(process.env.ADMIN_USERNAME);
  const password = process.env.ADMIN_PASSWORD;
  const reset = process.env.ADMIN_RESET === "1";

  if (!username) {
    throw new Error(
      "ADMIN_USERNAME must be 3-32 characters: letters, numbers, _ . or -",
    );
  }

  const invalidPassword = passwordError(password);
  if (invalidPassword) throw new Error(invalidPassword);

  await connectDB();

  const existing = await User.findOne({ username });

  if (existing && !reset) {
    throw new Error(
      `User "${username}" already exists. Set ADMIN_RESET=1 to reset the password.`,
    );
  }

  if (existing) {
    existing.password = password!;
    await existing.save();
    console.log(`Password reset for "${username}".`);
  } else {
    await User.create({ username, password });
    console.log(`Admin user "${username}" created.`);
  }
};

main()
  .catch((error) => {
    console.error(error instanceof Error ? error.message : error);
    process.exitCode = 1;
  })
  .finally(() => mongoose.disconnect());
