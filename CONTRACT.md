# Frontend ↔ Backend API & UI Contract (`test_app`)

> Single source of truth for routes, form field `name` attributes, error keys, and seeded test accounts.
> **Rule:** Announce any change here in team chat before merging to `development`.

---

## 1. Login Page (`/web/login`)
*Uses Odoo's built-in authentication route. Frontend only styles the inherited `web.login` template.*

| Field | Value |
| :--- | :--- |
| **GET** | `/web/login` (renders login page) |
| **POST** | `/web/login` (handled by Odoo core) |
| **Required Inputs** | `login` (email), `password`, `csrf_token` |
| **On Success** | `303` redirect to `/dashboard` (or Odoo home `/web`) |
| **On Failure** | Renders page with `error` message string from Odoo |

---

## 2. Registration Page (`/custom/register`)

| Field | Value |
| :--- | :--- |
| **GET** | `/custom/register` (renders `test_app.register_page`) |
| **POST** | `/custom/register` (`auth="public"`, `website=True`, `csrf=True`) |

### Form Inputs (`name` attributes)
| `name` | Type | Required | Notes |
| :--- | :--- | :---: | :--- |
| `csrf_token` | `hidden` | Yes | `t-att-value="request.csrf_token()"` |
| `full_name` | `text` | Yes | Stored on `res.users.name` |
| `email` | `email` | Yes | Stored on `res.users.login` (normalized to lowercase) |
| `password` | `password` | Yes | Min 8 characters |
| `confirm_password` | `password` | Yes | Must match `password` |

### Responses & Error Keys
| Scenario | Backend Action | Template `error` Key |
| :--- | :--- | :--- |
| Success | Creates `res.users` with least-privilege group, redirects to `/web/login?registered=1` | *(none)* |
| Missing field | Re-renders `test_app.register_page` with `values` preserved | `missing_fields` |
| Invalid email format | Re-renders `test_app.register_page` | `invalid_email` |
| Email already exists | Re-renders `test_app.register_page` | `email_taken` |
| Password < 8 chars | Re-renders `test_app.register_page` | `weak_password` |
| Passwords don't match | Re-renders `test_app.register_page` | `password_mismatch` |

---

## 3. Role Assignment / Delegation (`/custom/roles/assign`)

| Field | Value |
| :--- | :--- |
| **POST** | `/custom/roles/assign` (`auth="user"`, `csrf=True`) |

### Form / Request Inputs
| `name` | Type | Required | Notes |
| :--- | :--- | :---: | :--- |
| `csrf_token` | `hidden` | Yes | `request.csrf_token()` |
| `target_user_id` | `int` | Yes | ID of the `res.users` record |
| `group_id` | `int` | Yes | ID of the `res.groups` record |
| `action` | `string` | Yes | `"grant"` or `"revoke"` |
| `reason` | `string` | No | Optional audit note |

### Responses & Error Keys
| Scenario | Status / Behavior | `error` Key |
| :--- | :--- | :--- |
| Success | Updates `res.groups` and writes `test_app.role.assignment.audit` row | *(none)* |
| Caller not authorized | Blocked before `.sudo()` | `forbidden_role` |
| Invalid `action` | Fails validation | `invalid_action` |
| User/group not found | Fails lookup | `not_found` |

---

## 4. Seeded Test Accounts (`demo/demo.xml`)
*For local development and QA only. Never use in production.*

| Role | Email (`login`) | Password | Group XML ID |
| :--- | :--- | :--- | :--- |
| Admin / Delegator | `admin@test.local` | `Admin@1234` | `base.group_system` |
| Standard User | `user@test.local` | `User@1234` | `base.group_user` |

