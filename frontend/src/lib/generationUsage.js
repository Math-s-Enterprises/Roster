import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "./api";

export function useGenerationUsage() {
  const [usage, setUsage] = useState(null);
  const request = useRef(0);
  const refresh = useCallback(async (snapshot) => {
    const id = ++request.current;
    try {
      const current = snapshot?.limit != null ? snapshot : (await api.get("/roster/usage")).data;
      if (id === request.current) setUsage(current);
    } catch {
      // A stale local zero must never lock a customer out after upgrading.
      if (id === request.current) setUsage(null);
    }
  }, []);
  useEffect(() => {
    refresh();
    window.addEventListener("focus", refresh);
    return () => {
      window.removeEventListener("focus", refresh);
    };
  }, [refresh]);

  return { usage, refresh, exhausted: usage?.can_generate === false,
    label: usage?.remaining == null ? "" :
      `${usage.remaining} of ${usage.limit} free generations remaining` };
}

// A restricted browser may block session storage. Retain the key in this
// tab's memory so the next attempt after a network error is still a retry.
const pending = new Map();
export function generationRequest(userId, payload) {
  const name = "roster:pending:" + JSON.stringify([userId, payload]);
  let key = pending.get(name);
  if (!key) {
    try { key = sessionStorage.getItem(name); } catch {}
  }
  if (!key) {
    key = window.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`;
    try { sessionStorage.setItem(name, key); } catch {}
  }
  pending.set(name, key);
  return { key, clear() {
    if (pending.get(name) === key) pending.delete(name);
    try { if (sessionStorage.getItem(name) === key) sessionStorage.removeItem(name); } catch {}
  } };
}
