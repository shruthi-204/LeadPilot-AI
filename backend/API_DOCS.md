# LeadPilot AI Backend API

Base URL during local development: `http://127.0.0.1:8000`

OpenAPI UI: `http://127.0.0.1:8000/docs`

## Authentication

Protected endpoints require a Supabase access token:

```http
Authorization: Bearer <access_token>
```

To obtain a token, sign in with a Supabase Auth user through the frontend:

```javascript
const { data, error } = await supabase.auth.signInWithPassword({
  email,
  password,
});
const accessToken = data.session.access_token;
```

In `/docs`, click **Authorize** and enter the access token. Swagger adds the
`Bearer` prefix. Do not put the Supabase service-role/secret key in the frontend.
New users receive a `sales_rep` profile by default; an administrator must assign
the `admin` or `sales_manager` role in the `profiles` table.

## Endpoints

### `GET /`

- **Auth:** None
- **Body:** None
- **Example response:**

```json
{"message": "Welcome to LeadPilot AI Backend"}
```

### `GET /health`

- **Auth:** None
- **Body:** None
- **Example response:**

```json
{"status": "healthy"}
```

### `GET /health/supabase`

- **Auth:** None
- **Body:** None
- **Example response:**

```json
{"status": "connected", "message": "Supabase client initialized successfully!"}
```

This confirms the client was initialized; it is not a full database connectivity
test.

### `POST /leads/`

- **Auth:** Any logged-in user
- **Body:** `name` (2-100 characters), valid `email`, `message` (5-2000 characters),
  optional `company` (up to 150 characters).
- **Example request:**

```json
{
  "name": "Rahul",
  "email": "rahul@example.com",
  "company": "ABC Technologies",
  "message": "We are interested in purchasing our sales management software."
}
```

- **Example response:**

```json
{
  "success": true,
  "message": "Lead analyzed and saved; follow-up draft is awaiting approval.",
  "data": {
    "id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a",
    "name": "Rahul",
    "email": "rahul@example.com",
    "company": "ABC Technologies",
    "message": "We are interested in purchasing our sales management software.",
    "priority": "Medium",
    "status": "new",
    "created_at": "2026-12-08T09:00:00+00:00"
  },
  "analysis": {
    "extracted_data": {
      "name": "Rahul",
      "email": "rahul@example.com",
      "company": "ABC Technologies",
      "buying_signals": ["interested", "purchase"]
    },
    "priority": "Medium",
    "missing_info": ["budget", "timeline"],
    "recommended_rep_id": "718e6c6d-7849-4c45-8db9-e2c1f63a2ef2",
    "assignment_reason": "Assigned to an available representative with the lowest current load.",
    "followup_draft": "Hi Rahul,\\n\\nThank you for reaching out about our sales management software. We would be happy to learn more about your needs. Could you share your approximate budget and your expected timeline?\\n\\nBest,\\nLeadPilot AI Sales Team",
    "logs": [
      {
        "tool_name": "mock_lead_analysis",
        "input": {"company": "ABC Technologies", "message": "We are interested in purchasing our sales management software."},
        "output": {"priority": "Medium", "missing_info": ["budget", "timeline"]},
        "status": "success"
      },
      {
        "tool_name": "mock_rep_match",
        "input": {"available_rep_count": 4},
        "output": {
          "recommended_rep_id": "718e6c6d-7849-4c45-8db9-e2c1f63a2ef2",
          "assignment_reason": "Assigned to an available representative with the lowest current load."
        },
        "status": "success"
      }
    ]
  },
  "assignment": {
    "lead_id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a",
    "sales_rep_id": "718e6c6d-7849-4c45-8db9-e2c1f63a2ef2",
    "reason": "Assigned to an available representative with the lowest current load."
  },
  "approval": {
    "lead_id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a",
    "status": "pending",
    "draft_text": "Hi Rahul, ..."
  },
  "logs": [
    {
      "id": "fd7b4d7f-7c88-4422-9ee1-460ad677ea57",
      "lead_id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a",
      "tool_name": "mock_lead_analysis",
      "status": "success",
      "input": {"company": "ABC Technologies", "message": "We are interested in purchasing our sales management software."},
      "output": {"priority": "Medium", "missing_info": ["budget", "timeline"]},
      "created_at": "2026-12-08T09:00:00+00:00"
    },
    {
      "id": "b4bec841-cc4c-429d-8fe1-9196abc3d999",
      "lead_id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a",
      "tool_name": "mock_rep_match",
      "status": "success",
      "input": {"available_rep_count": 4},
      "output": {
        "recommended_rep_id": "718e6c6d-7849-4c45-8db9-e2c1f63a2ef2",
        "assignment_reason": "Assigned to an available representative with the lowest current load."
      },
      "created_at": "2026-12-08T09:00:00+00:00"
    }
  ]
}
```

The actual response includes database-generated IDs and timestamps. The follow-up
is only saved as a draft; no email is sent.

### `GET /leads/`

- **Auth:** Any logged-in user
- **Body:** None
- **Example response:**

```json
{"success": true, "data": [{"id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a", "name": "Rahul", "priority": "Medium", "created_at": "2026-12-08T09:00:00+00:00"}]}
```

Leads are ordered newest first.

### `GET /leads/{lead_id}`

- **Auth:** Any logged-in user
- **Body:** None
- **Example response:**

```json
{
  "success": true,
  "data": {
    "id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a",
    "name": "Rahul",
    "priority": "Medium",
    "assignments": [{"sales_rep_id": "718e6c6d-7849-4c45-8db9-e2c1f63a2ef2", "reason": "Lowest current load"}],
    "approval": {"status": "pending", "draft_text": "Hi Rahul, ..."}
  }
}
```

Returns `404` when the lead does not exist.

### `GET /leads/{lead_id}/logs`

- **Auth:** Any logged-in user
- **Body:** None
- **Example response:**

```json
{"success": true, "data": [{"tool_name": "mock_lead_analysis", "status": "success", "input": {}, "output": {}}]}
```

Returns `404` when the lead does not exist.

### `GET /sales-reps/`

- **Auth:** Any logged-in user
- **Body:** None
- **Example response:**

```json
{"success": true, "data": [{"id": "718e6c6d-7849-4c45-8db9-e2c1f63a2ef2", "name": "Alex Morgan", "email": "alex.morgan@example.com", "specialization": "Enterprise SaaS", "is_available": true, "current_load": 0}]}
```

### `POST /sales-reps/`

- **Auth:** `admin` only
- **Body:** `name` (2-100 characters), valid `email`, optional `specialization` (up to 150 characters).
- **Example request:**

```json
{"name": "Morgan Lee", "email": "morgan@example.com", "specialization": "Retail"}
```

- **Example response:**

```json
{"success": true, "message": "Sales rep created successfully", "data": {"id": "718e6c6d-7849-4c45-8db9-e2c1f63a2ef2", "name": "Morgan Lee", "email": "morgan@example.com", "specialization": "Retail", "is_available": true, "current_load": 0}}
```

### `GET /approvals/`

- **Auth:** Any logged-in user
- **Query:** Optional `status`: `pending`, `approved`, `edited`, or `rejected`
- **Body:** None
- **Example:** `GET /approvals/?status=pending`
- **Example response:**

```json
{"success": true, "data": [{"lead_id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a", "draft_text": "Hi Rahul, ...", "status": "pending"}]}
```

### `POST /leads/{lead_id}/approval`

- **Auth:** `admin` or `sales_manager`
- **Body:** `action` is `approve`, `edit`, or `reject`. For `edit`, include non-empty `edited_text`.
- **Example edit request:**

```json
{"action": "edit", "edited_text": "Hi Rahul, thank you for your interest. Could you share your target timeline?"}
```

- **Example approve or reject request:**

```json
{"action": "approve"}
```

- **Example response:**

```json
{
  "success": true,
  "message": "Approval decision saved; no email was sent.",
  "approval": {"lead_id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a", "status": "approved"},
  "lead": {"id": "8f4038ad-57d2-48ad-bf9f-34d6d7f0e28a", "status": "approved"}
}
```

The decision updates both the approval and lead status. It never sends an email.

## Mock agent contract

`analyze_lead(enquiry: dict) -> dict` accepts `name`, `email`, `message`, and
optional `company`. It returns `extracted_data`, `priority` (`High`, `Medium`,
`Low`), `missing_info`, `recommended_rep_id` (an available database rep),
`assignment_reason`, `followup_draft`, and `logs`. Each log has `tool_name`,
`input`, `output`, and `status`. The agent function can be replaced without
changing this contract or the API routes.

## Common errors

- `401`: missing, invalid, or expired access token.
- `403`: the user profile is missing or the role is not allowed.
- `404`: requested lead or approval was not found.
- `422`: invalid request data, including an edit action without `edited_text`.
- `500`: backend/database operation failed; the client receives a safe message.
