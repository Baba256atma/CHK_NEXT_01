# Chakra API Contract (MVP)

This document defines the canonical request/response shapes for the Chakra app. The backend must honor these shapes, and the frontend must parse them defensively to remain backward compatible.

## Auth

### POST /auth/register
Request:
```json
{ "email": "user@example.com", "nickname": "Moon" }
```
Response (canonical):
```json
{
  "ok": true,
  "status": "ok",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "nickname": "Moon",
    "created_at": "...",
    "last_seen": "..."
  }
}
```
Legacy compatibility: include `user_id` alongside `user` for older clients.

### GET /auth/me
Response (canonical):
```json
{
  "ok": true,
  "user": { ...same shape as above... }
}
```
If no session, return 401.

### POST /auth/logout
Response:
```json
{ "ok": true }
```

Sessions are stored in an httpOnly cookie. Frontend must send `credentials: "include"`.

## Chakras

### GET /chakras/field
Response (canonical):
```json
{ "chakras": [ { ...ChakraShapeConfig... }, ... ] }
```
Compatibility: accept a raw array `[...]` and normalize to `chakras`.

`ChakraShapeConfig` fields:
- `id: string`
- `chakraId: "root" | "sacral" | "solar_plexus" | "heart" | "throat" | "third_eye" | "crown"`
- `shape: "sphere" | "tube" | "ring" | "box" | "custom"`
- `position: [number, number, number]`
- `color: string`
- Optional: `radius`, `width`, `height`, `depth`, `wobble`, `visible`, `intensity`, `pulse`, `glow`, `sparkles`, `sparkleIntensity`, `aura`, `auraStrength`

## Chat

### POST /chat
Request (canonical):
```json
{ "text": "I feel angry" }
```
Compatibility: may include `user_id` for clients without cookies; backend should accept but prefer the session cookie.

Response (canonical):
```json
{
  "messageForUser": "I have highlighted the chakras related to what you shared.",
  "reply": "I have highlighted the chakras related to what you shared.",
  "actions": [ { ...ChakraAction... }, ... ],
  "chakras": [ ...ChakraShapeConfig... ]
}
```

`ChakraAction` fields:
- `id: string`
- Optional: `color`, `visible`, `intensity`, `wobble`, `pulse`, `glow`, `sparkles`, `sparkleIntensity`, `aura`, `auraStrength`

## Guidelines
- Backend: always return the canonical shape and include legacy keys (`user_id`) where noted.
- Frontend: tolerate legacy shapes (`{user_id}`, raw chakra arrays) and normalize before use.
