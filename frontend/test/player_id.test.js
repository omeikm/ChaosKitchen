import assert from "node:assert/strict";
import test from "node:test";

import { getPlayerId } from "../src/api/playerId.js";

function createStorage(initialValues = {}) {
  const values = new Map(Object.entries(initialValues));
  return {
    getItem(key) {
      return values.get(key) ?? null;
    },
    setItem(key, value) {
      values.set(key, value);
    },
  };
}

test("creates and persists an anonymous player ID", () => {
  const storage = createStorage();
  let generated = 0;
  const cryptoApi = {
    randomUUID() {
      generated += 1;
      return "123e4567-e89b-42d3-a456-426614174000";
    },
  };

  const firstId = getPlayerId(storage, cryptoApi);
  const reloadedId = getPlayerId(storage, cryptoApi);

  assert.equal(firstId, "123e4567-e89b-42d3-a456-426614174000");
  assert.equal(reloadedId, firstId);
  assert.equal(generated, 1);
});

test("replaces an invalid stored ID with a UUID", () => {
  const storage = createStorage({
    "chaos-kitchen.player-id": "../../other-player",
  });
  const cryptoApi = {
    randomUUID: () => "123e4567-e89b-42d3-a456-426614174000",
  };

  assert.equal(
    getPlayerId(storage, cryptoApi),
    "123e4567-e89b-42d3-a456-426614174000",
  );
});
