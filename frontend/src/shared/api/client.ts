import type { components, paths } from "./generated";

export type Artist = components["schemas"]["Artist"];
export type Song = components["schemas"]["Song"];
export type Album = components["schemas"]["Album"];
export type AlbumTrack = components["schemas"]["AlbumTrack"];
export type PaginatedArtistList = components["schemas"]["PaginatedArtistList"];
export type PaginatedSongList = components["schemas"]["PaginatedSongList"];
export type PaginatedAlbumList = components["schemas"]["PaginatedAlbumList"];
export type ArtistInput = paths["/api/v1/artists/"]["post"]["requestBody"]["content"]["application/json"];
export type SongInput = paths["/api/v1/songs/"]["post"]["requestBody"]["content"]["application/json"];
export type AlbumInput = paths["/api/v1/albums/"]["post"]["requestBody"]["content"]["application/json"];
export type TrackInput = paths["/api/v1/albums/{id}/tracks/"]["post"]["requestBody"]["content"]["application/json"];
export type TrackReorderInput = paths["/api/v1/albums/{id}/tracks/reorder/"]["post"]["requestBody"]["content"]["application/json"];

const API_BASE = import.meta.env.VITE_API_BASE ?? "/api/v1";
export const PAGE_SIZE = 6;

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail ?? "Request failed");
  }
  return response.status === 204 ? (undefined as T) : response.json();
}

const json = (body: unknown): RequestInit => ({ method: "POST", body: JSON.stringify(body) });
const patch = (body: unknown): RequestInit => ({ method: "PATCH", body: JSON.stringify(body) });
async function listAll<T>(list: (page: number) => Promise<{ count: number; results: T[] }>) {
  const first = await list(1);
  const pages = Math.ceil(first.count / PAGE_SIZE);
  if (pages <= 1) return first.results;
  const rest = await Promise.all(Array.from({ length: pages - 1 }, (_, index) => list(index + 2)));
  return [first, ...rest].flatMap(({ results }) => results);
}

const listParams = (page: number, search: string) => {
  const params = new URLSearchParams({ page: String(page) });
  if (search.trim()) params.set("search", search.trim());
  return `?${params}`;
};
const listArtists = (page = 1, search = "") => request<PaginatedArtistList>(`/artists/${listParams(page, search)}`);
const listSongs = (page = 1, search = "") => request<PaginatedSongList>(`/songs/${listParams(page, search)}`);

export const api = {
  listArtists,
  listAllArtists: () => listAll(listArtists),
  createArtist: (body: ArtistInput) => request<Artist>("/artists/", json(body)),
  updateArtist: (id: number, body: Partial<ArtistInput>) => request<Artist>(`/artists/${id}/`, patch(body)),
  deleteArtist: (id: number) => request<void>(`/artists/${id}/`, { method: "DELETE" }),
  listSongs,
  listAllSongs: () => listAll(listSongs),
  createSong: (body: SongInput) => request<Song>("/songs/", json(body)),
  updateSong: (id: number, body: Partial<SongInput>) => request<Song>(`/songs/${id}/`, patch(body)),
  deleteSong: (id: number) => request<void>(`/songs/${id}/`, { method: "DELETE" }),
  listAlbums: (params: URLSearchParams) => request<PaginatedAlbumList>(`/albums/?${params}`),
  getAlbum: (id: number) => request<Album>(`/albums/${id}/`),
  createAlbum: (body: AlbumInput) => request<Album>("/albums/", json(body)),
  updateAlbum: (id: number, body: Partial<AlbumInput>) => request<Album>(`/albums/${id}/`, patch(body)),
  deleteAlbum: (id: number) => request<void>(`/albums/${id}/`, { method: "DELETE" }),
  addTrack: (albumId: number, body: TrackInput) => request<AlbumTrack>(`/albums/${albumId}/tracks/`, json(body)),
  reorderTracks: (albumId: number, body: TrackReorderInput) => request<AlbumTrack[]>(`/albums/${albumId}/tracks/reorder/`, json(body)),
  updateTrack: (albumId: number, trackId: number, body: Partial<TrackInput>) => request<AlbumTrack>(`/albums/${albumId}/tracks/${trackId}/`, patch(body)),
  deleteTrack: (albumId: number, trackId: number) => request<void>(`/albums/${albumId}/tracks/${trackId}/`, { method: "DELETE" }),
};
