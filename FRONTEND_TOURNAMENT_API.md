# Charity Soccer Tournament: registration API

Frontend handoff for the "Register" form ("I want to play" / "My company wants to partner").

**Base URL:** `https://backend.igasummit.com/api`

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| `GET` | `/security/csrf-token/` | none | Get a one-time token. Needed before every POST. |
| `GET` | `/tournament/options/` | none | Dropdown values for the form. |
| `POST` | `/tournament/register/` | `X-CSRF-Token` header | Submit a player or partner registration. |

All requests and responses are JSON. Your website's domain must be on the backend's allowed-origins list (`https://...`, no trailing slash). Ask the backend team to add it, or requests are blocked by CORS / rejected with `403`.

---

## 1. Get a CSRF token

```
GET /api/security/csrf-token/
```

**200 response**
```json
{
  "csrf_token": "q1Vx...k9A",
  "expires_in": 900,
  "message": "Token is single-use and expires after use or 15 minutes."
}
```

Rules:
- **Single use.** A token is used up by the POST it is sent with, even if that POST fails validation (`400`). Get a fresh token right before **every** submit, including a retry.
- Expires after 15 minutes.
- Limit: 20 token requests per minute per visitor.

---

## 2. Get dropdown options (optional but recommended)

```
GET /api/tournament/options/
```

**200 response**
```json
{
  "playerTypes": [
    "Former national-team or professional player",
    "Coach or referee",
    "Summit delegate",
    "Sponsor or partner representative"
  ],
  "positions": ["Any", "Goalkeeper", "Defender", "Midfielder", "Forward"],
  "partnershipInterests": [
    "Headline sponsor",
    "Charity partner",
    "Strategic partner",
    "Individual or corporate donor",
    "Not sure yet"
  ]
}
```

Values are matched **exactly** (case and spelling). If you hard-code the dropdowns, use these strings.

---

## 3. Submit a registration

```
POST /api/tournament/register/
Content-Type: application/json
X-CSRF-Token: <csrf_token from step 1>
```

`kind` selects the form: `"player"` or `"partner"`.

### Player (`kind: "player"`)

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `kind` | string | yes | `"player"` |
| `fullName` | string | yes | max 150 chars |
| `email` | string | yes | valid email |
| `phone` | string | yes | 6–26 chars, starts with `+` or a digit; digits, spaces, `- ( )` allowed, e.g. `+254 712 345 678` |
| `organisation` | string | no | max 255 |
| `playerType` | string | yes | one of `playerTypes` |
| `position` | string | no | one of `positions`; defaults to `"Any"` |
| `message` | string | no | max 5000 |
| `consent` | boolean | yes | must be `true` |

```json
{
  "kind": "player",
  "fullName": "Jane Doe",
  "email": "jane@example.com",
  "phone": "+254712345678",
  "organisation": "Acme Gaming",
  "playerType": "Coach or referee",
  "position": "Defender",
  "message": "Available both days.",
  "consent": true
}
```

### Partner (`kind: "partner"`)

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `kind` | string | yes | `"partner"` |
| `companyName` | string | yes | max 255 |
| `contactPerson` | string | yes | max 150 |
| `email` | string | yes | valid email |
| `phone` | string | yes | same as player |
| `partnershipInterest` | string | yes | one of `partnershipInterests` |
| `message` | string | no | max 5000 |
| `consent` | boolean | yes | must be `true` |

```json
{
  "kind": "partner",
  "companyName": "Acme Ltd",
  "contactPerson": "John Roe",
  "email": "john@acme.com",
  "phone": "+254712345678",
  "partnershipInterest": "Charity partner",
  "message": "Interested in funding the kits.",
  "consent": true
}
```

Fields that belong to the other `kind` are ignored.

### Responses

**201 Created**
```json
{ "message": "Registration received. The organising team will reply by email.", "id": 42 }
```

**400 Bad Request**: field errors, keyed by the same field names you sent. Each value is a list of messages.
```json
{
  "companyName": ["This field is required."],
  "partnershipInterest": ["\"Gold sponsor\" is not a valid choice."],
  "consent": ["You must agree to be contacted by email."]
}
```

**403 Forbidden**: `{"detail": "..."}`. Missing, used or expired token, a domain that isn't allowed, or the rate limit (5 submissions per minute per visitor). Get a new token and retry once. If it still fails, show a general error.

**5xx**: show a general error ("Something went wrong, please try again or email us"). The rate limit can currently answer with a `500` instead of a `403`; treat it the same way.

---

## Example: browser (fetch)

```ts
const API_BASE = "https://backend.igasummit.com/api";

async function getCsrfToken(): Promise<string> {
  const res = await fetch(`${API_BASE}/security/csrf-token/`, { credentials: "include" });
  if (!res.ok) throw new Error(`Token request failed: ${res.status}`);
  return (await res.json()).csrf_token;
}

export async function registerForTournament(payload: Record<string, unknown>) {
  const token = await getCsrfToken(); // fresh token for every submit
  const res = await fetch(`${API_BASE}/tournament/register/`, {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json", "X-CSRF-Token": token },
    body: JSON.stringify(payload),
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 201) return { ok: true as const, data };
  if (res.status === 400) return { ok: false as const, fieldErrors: data as Record<string, string[]> };
  return { ok: false as const, error: (data as { detail?: string }).detail ?? "Something went wrong." };
}

// usage
await registerForTournament({
  kind: "partner",
  companyName: "Acme Ltd",
  contactPerson: "John Roe",
  email: "john@acme.com",
  phone: "+254712345678",
  partnershipInterest: "Headline sponsor",
  consent: true,
});
```

A complete React component (`Register.tsx`) that does this, with field error display, is available from the backend team.

## Example: curl (testing)

The backend checks the `Origin` header, so send one of the allowed sites.

```bash
TOKEN=$(curl -s https://backend.igasummit.com/api/security/csrf-token/ | python3 -c 'import sys,json;print(json.load(sys.stdin)["csrf_token"])')

curl -i https://backend.igasummit.com/api/tournament/register/ \
  -H "Origin: https://igasummit.com" \
  -H "Content-Type: application/json" \
  -H "X-CSRF-Token: $TOKEN" \
  -d '{"kind":"player","fullName":"Test Player","email":"test@example.com","phone":"+254712345678","playerType":"Summit delegate","consent":true}'
```

Test submissions are saved and emailed to staff like real ones; tell the team which entries to delete in the admin.
