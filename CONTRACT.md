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

---

## 5. Business Dashboard

### Purpose

The dashboard displays business performance using live data
from the Odoo database.

### Dashboard Page

| Item | Value |
|---|---|
| Page URL | `/custom/dashboard` |
| Data URL | `/custom/dashboard/data` |
| Method | GET |
| Response format | JSON |
| Status | Proposed |

### Naming Convention

- Use snake_case for data keys.
- Use descriptive names.
- Use numbers for counts and monetary amounts.
- Use ISO 8601 format for dates and timestamps.
- Include currency with monetary values.
- Use empty lists when no records are available.
- All dashboard values should come from Odoo records.

### Dashboard Variables

| Variable | Type | Description |
|---|---|---|
| business_id | Integer | Business record ID |
| business_name | String | Name of the business |
| currency | String | Currency code, such as INR |
| user_id | Integer | Current user's record ID |
| user_name | String | Current user's display name |
| total_sales | Number | Total confirmed sales amount for the selected period |
| total_orders | Integer | Number of confirmed orders in the selected period |
| average_order_value | Number | Total sales divided by total orders |
| total_products | Integer | Number of active sellable products |
| total_employees | Integer | Number of active employees |
| total_visits | Integer | Website visits during the selected period |

### Product Details

| Variable | Type | Description |
|---|---|---|
| product_id | Integer | Product record ID |
| product_name | String | Product name |
| sale_price | Number | Selling price |
| available_qty | Number | Available stock quantity |
| quantity_sold | Number | Quantity sold during selected period |

The dashboard returns product records in `top_products`.

### Employee Details

| Variable | Type | Description |
|---|---|---|
| employee_id | Integer | Employee record ID |
| employee_name | String | Employee name |
| department | String or null | Department name |
| job_title | String or null | Employee job title |

The dashboard returns employee records in `employees`
when the employee table is included in the agreed UI.

### Sales Chart

| Variable | Type | Description |
|---|---|---|
| date | String | Date in YYYY-MM-DD format |
| amount | Number | Confirmed sales amount for the date |

The dashboard returns chart records in `sales_chart`.

### Visits Chart

| Variable | Type | Description |
|---|---|---|
| date | String | Date in YYYY-MM-DD format |
| visits | Integer | Number of website visits on that date |

The dashboard returns chart records in `visits_chart`.

### Example Response

{
  "business_id": 1,
  "business_name": "Demo Business",
  "currency": "INR",
  "user_id": 7,
  "user_name": "Demo User",
  "total_sales": 125000,
  "total_orders": 85,
  "average_order_value": 1470.59,
  "total_products": 150,
  "total_employees": 12,
  "total_visits": 2450,
  "top_products": [
    {
      "product_id": 1,
      "product_name": "Laptop",
      "sale_price": 45000,
      "available_qty": 15,
      "quantity_sold": 8
    }
  ],
  "sales_chart": [
    {
      "date": "2026-12-30",
      "amount": 25000
    }
  ],
  "visits_chart": [
    {
      "date": "2026-12-30",
      "visits": 320
    }
  ],
  "employees": [
    {
      "employee_id": 1,
      "employee_name": "Demo Employee",
      "department": "Sales",
      "job_title": "Sales Executive"
    }
  ]
}

### Data Rules

- Sales metrics include confirmed orders only.
- Average order value is 0 when total_orders is 0.
- Product and employee counts include active records only.
- Draft website inventory are counted as available inventory.
- Chart dates use YYYY-MM-DD.
- Monetary values are returned as numbers.
- Empty tables return empty arrays.
- The selected date range must be agreed before implementation.
- Website visits require an agreed visit data source.

### Frontend Responsibilities

- Display business name and current user's name.
- Display sales, orders, products and employee cards.
- Display products and visit metrics when available.
- Render sales and visits charts.
- Render the top products table.
- Show an empty state when no records exist.
- Show a friendly message if dashboard data cannot be loaded.

### Backend Responsibilities

- Read the agreed data from Odoo.
- Calculate dashboard metrics.
- Return keys with the agreed names and types.
- Return consistent date and currency values.
- Handle empty datasets.
- Coordinate changes with the frontend developer.

### Change Rule

Announce changes in team chat before merging to development.
Update this contract when the agreed data structure changes.

### Implementation Notes & Defaults
- **Status:** Implemented (`auth="user"` on both `/custom/dashboard` and `/custom/dashboard/data`).
- **Module dependencies:** `sale` and `hr` are required for live sales, product, and employee metrics; missing models safely degrade to `0` / `[]`.
- **Currency:** Sourced from `res.company.currency_id` (e.g., `INR`, `USD`). Changing company currency updates the label/code, not historical order amounts.
- **Date range:** Defaults to the last 30 days (`date_from`, `date_to` in `YYYY-MM-DD`, optional `limit`).
- **Visits & limits:** `total_visits` is `0` and `visits_chart` is `[]` until a visit source is wired; `top_products` is truncated to `limit` and may not equal `total_orders`.