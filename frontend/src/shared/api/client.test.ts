import { afterEach, describe, expect, it, vi } from "vitest";

import { api } from "./client";

afterEach(() => vi.unstubAllGlobals());

describe("api client", () => {
  it("loads artists through the typed endpoint", async () => {
    const response = { id: 1, name: "The Beatles", created_at: "", updated_at: "" };
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => ({ count: 1, results: [response] }) });
    vi.stubGlobal("fetch", fetchMock);

    await expect(api.listArtists()).resolves.toEqual({ count: 1, results: [response] });
    expect(fetchMock).toHaveBeenCalledWith("/api/v1/artists/?page=1", expect.objectContaining({ headers: expect.any(Object) }));
  });

  it("loads all artist pages for lookup options", async () => {
    const first = { id: 1, name: "The Beatles", created_at: "", updated_at: "" };
    const second = { id: 2, name: "Radiohead", created_at: "", updated_at: "" };
    const fetchMock = vi.fn()
      .mockResolvedValueOnce({ ok: true, status: 200, json: async () => ({ count: 7, results: [first] }) })
      .mockResolvedValueOnce({ ok: true, status: 200, json: async () => ({ count: 7, results: [second] }) });
    vi.stubGlobal("fetch", fetchMock);

    await expect(api.listAllArtists()).resolves.toEqual([first, second]);
    expect(fetchMock).toHaveBeenNthCalledWith(2, "/api/v1/artists/?page=2", expect.objectContaining({ headers: expect.any(Object) }));
  });
});
