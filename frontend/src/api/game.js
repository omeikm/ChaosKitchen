
import { getPlayerId } from "./playerId";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

async function request(endpoint, options = {}) {
  let response;
  const playerId = getPlayerId();
  const requestHeaders = new Headers({
    "Content-Type": "application/json",
    "ngrok-skip-browser-warning": "true",
    ...options.headers,
  });
  requestHeaders.set("X-Player-ID", playerId);

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers: requestHeaders,
    });
  } catch {
    throw new Error("無法連線到廚房伺服器。");
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    if (response.status === 400) {
      throw new Error(data?.detail || "目前無法執行此操作。");
    }
    if (response.status === 404) {
      throw new Error("找不到這場遊戲。");
    }
    if (response.status >= 500) {
      throw new Error("廚房伺服器發生錯誤。");
    }
    throw new Error(data?.detail || "發生未知錯誤。");
  }

  return data;
}

export function createGame() {
  return request("/games", {
    method: "POST",
  });
}

export function getGame(gameId) {
  return request(`/games/${gameId}`);
}

export function startDraft(gameId) {
  return request(`/games/${gameId}/draft/start`, {
    method: "POST",
  });
}

export function takeOffer(gameId) {
  return request(`/games/${gameId}/draft/take`, {
    method: "POST",
  });
}

export function skipOffer(gameId) {
  return request(`/games/${gameId}/draft/skip`, {
    method: "POST",
  });
}

export function startExchange(gameId) {
  return request(`/games/${gameId}/exchange/start`, {
    method: "POST",
  });
}

export function exchangeIngredient(gameId, offerIndex, selectedIndex) {
  return request(`/games/${gameId}/exchange`, {
    method: "POST",
    body: JSON.stringify({
      offer_index: offerIndex,
      selected_index: selectedIndex,
    }),
  });
}

export function skipExchange(gameId) {
  return request(`/games/${gameId}/exchange/skip`, {
    method: "POST",
  });
}

export function cookGame(gameId) {
  return request(`/games/${gameId}/cook`, {
    method: "POST",
  });
}

export function evaluateGame(gameId) {
  return request(`/games/${gameId}/evaluate`, {
    method: "POST",
  });
}

export function getPlayerPool() {
  return request("/api/pool");
}

export function addPoolIngredient(ingredientId) {
  return request("/api/pool", {
    method: "POST",
    body: JSON.stringify({ ingredient_id: ingredientId }),
  });
}

export function removePoolIngredient(ingredientId) {
  return request(`/api/pool/${encodeURIComponent(ingredientId)}`, {
    method: "DELETE",
  });
}

export function getPedia() {
  return request("/api/pedia");
}

export function resetPedia() {
  return request("/api/pedia", {
    method: "DELETE",
  });
}