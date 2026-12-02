// Client for the bot's internal admin API (cogs/AdminApi.py).
const BOT_API_URL = (process.env.BOT_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");
const BOT_API_TOKEN = process.env.BOT_API_TOKEN || "";
const TIMEOUT_MS = 5000;

export class BotApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export const botRequest = async <T = unknown>(
  method: "GET" | "PUT",
  path: string,
  body?: unknown,
): Promise<T> => {
  if (!BOT_API_TOKEN) {
    throw new BotApiError(503, "Bot API is not configured");
  }

  let response: Response;

  try {
    response = await fetch(`${BOT_API_URL}${path}`, {
      method,
      headers: {
        Authorization: `Bearer ${BOT_API_TOKEN}`,
        ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
      },
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch {
    throw new BotApiError(503, "Bot is offline");
  }

  const data = (await response.json().catch(() => ({}))) as {
    message?: string;
  };

  if (!response.ok) {
    // Only pass through validation messages; hide other bot-side errors.
    const message =
      response.status === 400 && typeof data.message === "string"
        ? data.message
        : "Bot request failed";
    throw new BotApiError(response.status === 400 ? 400 : 502, message);
  }

  return data as T;
};
