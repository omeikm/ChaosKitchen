
const API_BASE_URL = "http://localhost:8000";

async function request(endpoint, options = {}) {
  let response;

  try {
    response = await fetch(`${API_BASE_URL}${endpoint}`, {
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
      ...options,
    });
  } catch {
    throw new Error("Unable to connect to the kitchen server.");
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    if (response.status === 400) {
      throw new Error(data?.detail || "This action is not allowed.");
    }
    if (response.status === 404) {
      throw new Error("Game not found.");
    }
    if (response.status >= 500) {
      throw new Error("The kitchen server encountered an error.");
    }
    throw new Error(data?.detail || "Something went wrong.");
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