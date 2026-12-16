import { Platform } from "react-native";
import type { CampusEvent, Session } from "./events";

const address = process.env.EXPO_PUBLIC_API_URL?.trim().replace(/\/+$/, "");
export const api =
  address ||
  (Platform.OS === "android"
    ? "http://10.0.2.2:8000"
    : "http://127.0.0.1:8000");
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
  }
}
export function client(token?: string) {
  return async function request<T>(
    path: string,
    method = "GET",
    data?: unknown,
  ): Promise<T> {
    const controller = new AbortController();
    const timeout = setTimeout(
      () => controller.abort(),
      path === "/ai/chat" ? 25000 : 12000,
    );
    try {
      const res = await fetch(api + path, {
        method,
        headers: {
          Accept: "application/json",
          ...(data ? { "Content-Type": "application/json" } : {}),
          ...(token ? { Authorization: "Bearer " + token } : {}),
        },
        signal: controller.signal,
        body: data ? JSON.stringify(data) : undefined,
      });
      if (res.status === 204) return undefined as T;
      const json = await res.json().catch(() => null);
      if (!res.ok) {
        const detail = json?.detail;
        if (
          path === "/auth/login" &&
          [404, 405, 422].includes(res.status) &&
          typeof detail !== "string"
        )
          throw new ApiError(
            "This server has no compatible login route. Check the API setup.",
            res.status,
          );
        if ([404, 405].includes(res.status) && path === "/auth/login")
          throw new ApiError(
            "Login is unavailable on this server. Check the API setup.",
            res.status,
          );
        throw new ApiError(
          typeof detail === "string"
            ? detail
            : detail?.[0]?.msg || "The server could not complete this request.",
          res.status,
        );
      }
      if (json === null)
        throw new ApiError(
          "Unexpected server response. Check your API address.",
          res.status,
        );
      return json;
    } catch (e) {
      if (e instanceof ApiError) throw e;
      throw Error(
        (controller.signal.aborted
          ? "Request timed out."
          : "Cannot reach the EventLink API.") +
          " Check the server and refresh before retrying.",
      );
    } finally {
      clearTimeout(timeout);
    }
  };
}
export async function login(email: string, password: string) {
  const result = await client()<Pick<Session, "access_token">>("/auth/login", "POST", {
    email,
    password,
  });
  if (typeof result?.access_token !== "string" || !result.access_token)
    throw Error("Login did not return an access token.");
  const user = await client(result.access_token)<Session["user"]>("/auth/me");
  if (
    !user?.id ||
    !["student", "organizer", "admin"].includes(user.role)
  )
    throw Error("Login did not return a valid account.");
  return { access_token: result.access_token, user };
}
export async function loadEvents(request: ReturnType<typeof client>) {
  const events: CampusEvent[] = [];
  while (true) {
    const batch = await request<CampusEvent[]>(
      "/events/?skip=" + events.length + "&limit=100",
    );
    if (
      !Array.isArray(batch) ||
      batch.some((e) => !e?.id || !Number.isFinite(Date.parse(e.date)))
    )
      throw Error("Invalid event data.");
    if (batch.length && events.some((e) => e.id === batch[0].id))
      throw Error("Event pagination did not advance.");
    events.push(...batch);
    if (batch.length < 100)
      return events.sort((a, b) => Date.parse(a.date) - Date.parse(b.date));
  }
}
