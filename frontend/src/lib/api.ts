export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

/** FastAPI errors are {"detail": "..."} or, for validation, {"detail": [{loc, msg}]} */
function errorMessage(body: unknown, fallback: string): string {
  if (body && typeof body === "object" && "detail" in body) {
    const detail = (body as { detail: unknown }).detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail) && detail[0]?.msg) {
      const field = Array.isArray(detail[0].loc) ? detail[0].loc.at(-1) : "";
      const msg = String(detail[0].msg).replace(/^Value error, /, "");
      return field ? `${String(field).replace("_", " ")}: ${msg}` : msg;
    }
  }
  return fallback;
}

/**
 * Only one refresh at a time. The dashboard loads several cards at once; if the
 * access token expired, all of them get 401 together. Without this, each would
 * call /refresh, and the 2nd call would reuse an already-rotated token, which the
 * server treats as theft and logs everyone out.
 */
let refreshing: Promise<boolean> | null = null;

export function refreshSession(): Promise<boolean> {
  if (!refreshing) {
    refreshing = fetch("/api/auth/refresh", { method: "POST", credentials: "same-origin" })
      .then((res) => res.ok)
      .catch(() => false)
      .finally(() => {
        refreshing = null;
      });
  }
  return refreshing;
}

// Auth endpoints answer 401 for their own reasons; retrying them makes no sense.
const NO_RETRY = ["/api/auth/login", "/api/auth/signup", "/api/auth/refresh", "/api/auth/logout"];

type Options = { method?: string; body?: unknown };

function send(path: string, options: Options): Promise<Response> {
  const headers: Record<string, string> = {};
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  return fetch(path, {
    method: options.method ?? "GET",
    headers,
    body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
    credentials: "same-origin", // the browser attaches our httpOnly cookies
  });
}

/** fetch wrapper: JSON in/out, refreshes an expired session once, throws ApiError with a readable message. */
export async function api<T>(path: string, options: Options = {}): Promise<T> {
  let res = await send(path, options);

  if (res.status === 401 && !NO_RETRY.includes(path) && (await refreshSession())) {
    res = await send(path, options); // new cookies are set, so try once more
  }

  if (res.status === 204) return undefined as T; // e.g. DELETE: no body
  const data: unknown = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, errorMessage(data, `Request failed (${res.status})`));
  return data as T;
}