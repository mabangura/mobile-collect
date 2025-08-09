export async function centralFetch(path: string, init?: RequestInit) {
  const base = process.env.CENTRAL_BASE_URL;
  const scheme = process.env.CENTRAL_AUTH_SCHEME || "Bearer";
  const token = process.env.CENTRAL_TOKEN;
  if (!base) throw new Error("CENTRAL_BASE_URL not set");
  const headers = new Headers(init?.headers || {});
  headers.set("Authorization", scheme === "Basic" ? `Basic ${token}` : `Bearer ${token}`);
  if (!headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  const res = await fetch(`${base}${path}`, { ...init, headers, cache: "no-store" });
  return res;
}
