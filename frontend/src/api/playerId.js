const STORAGE_KEY = "chaos-kitchen.player-id";
const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

function createUuid(cryptoApi) {
  if (typeof cryptoApi.randomUUID === "function") {
    return cryptoApi.randomUUID();
  }

  const bytes = cryptoApi.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = Array.from(bytes, (byte) =>
    byte.toString(16).padStart(2, "0")
  ).join("");

  return [
    hex.slice(0, 8),
    hex.slice(8, 12),
    hex.slice(12, 16),
    hex.slice(16, 20),
    hex.slice(20),
  ].join("-");
}

export function getPlayerId(
  storage = globalThis.localStorage,
  cryptoApi = globalThis.crypto,
) {
  try {
    const storedId = storage.getItem(STORAGE_KEY);
    if (storedId && UUID_PATTERN.test(storedId)) {
      return storedId;
    }

    const playerId = createUuid(cryptoApi);
    storage.setItem(STORAGE_KEY, playerId);
    return playerId;
  } catch (error) {
    throw new Error(
      "無法儲存玩家識別資訊，請確認瀏覽器允許使用本機儲存空間。",
      { cause: error },
    );
  }
}
