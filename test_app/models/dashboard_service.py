from datetime import timedelta
from odoo import api, fields, models


class DashboardService(models.AbstractModel):
    _name = "test_app.dashboard.service"
    _description = "Business Dashboard Aggregation Service"

    @api.model
    def get_dashboard_payload(self, date_from=None, date_to=None, limit=5):
        company = self.env.company
        user = self.env.user

        end_date = fields.Date.to_date(date_to) if date_to else fields.Date.context_today(self)
        start_date = fields.Date.to_date(date_from) if date_from else (end_date - timedelta(days=29))

        start_dt = fields.Datetime.to_string(fields.Datetime.from_string(f"{start_date} 00:00:00"))
        end_dt = fields.Datetime.to_string(fields.Datetime.from_string(f"{end_date} 23:59:59"))

        total_sales = 0.0
        total_orders = 0
        sales_by_day = {}
        sold_qty_by_product = {}

        if "sale.order" in self.env:
            orders = self.env["sale.order"].search([
                ("company_id", "=", company.id),
                ("state", "in", ["sale", "done"]),
                ("date_order", ">=", start_dt),
                ("date_order", "<=", end_dt),
            ])
            total_orders = len(orders)
            total_sales = float(sum(orders.mapped("amount_total")))

            for order in orders:
                day_key = fields.Date.context_today(order, timestamp=order.date_order).isoformat()
                sales_by_day[day_key] = sales_by_day.get(day_key, 0.0) + float(order.amount_total)

                if hasattr(order, "order_line"):
                    for line in order.order_line:
                        tmpl = getattr(line.product_id, "product_tmpl_id", False)
                        if tmpl:
                            sold_qty_by_product[tmpl.id] = (
                                sold_qty_by_product.get(tmpl.id, 0.0) + float(line.product_uom_qty or 0.0)
                            )

        average_order_value = round(total_sales / total_orders, 2) if total_orders else 0.0

        total_products = 0
        top_products = []
        if "product.template" in self.env:
            Product = self.env["product.template"]
            domain = [("active", "=", True), ("sale_ok", "=", True)]
            if "website_published" in Product._fields and "is_published" in Product._fields:
                domain = [
                    ("active", "=", True),
                    ("sale_ok", "=", True),
                    "|",
                    ("website_published", "=", True),
                    ("is_published", "=", False),
                ]
            products = Product.search(domain)
            total_products = len(products)

            ranked = sorted(
                products,
                key=lambda p: sold_qty_by_product.get(p.id, float(getattr(p, "sales_count", 0.0) or 0.0)),
                reverse=True,
            )
            for prod in ranked[:limit]:
                qty_sold = sold_qty_by_product.get(prod.id, float(getattr(prod, "sales_count", 0.0) or 0.0))
                available_qty = float(getattr(prod, "qty_available", 0.0) or 0.0)
                top_products.append({
                    "product_id": prod.id,
                    "product_name": prod.name,
                    "sale_price": float(prod.list_price or 0.0),
                    "available_qty": available_qty,
                    "quantity_sold": float(qty_sold),
                })

        total_employees = 0
        employees = []
        if "hr.employee" in self.env:
            emp_recs = self.env["hr.employee"].search([("active", "=", True)])
            total_employees = len(emp_recs)
            for emp in emp_recs[:limit]:
                employees.append({
                    "employee_id": emp.id,
                    "employee_name": emp.name,
                    "department": emp.department_id.name if emp.department_id else None,
                    "job_title": emp.job_title or None,
                })

        sales_chart = [
            {"date": day, "amount": round(amount, 2)}
            for day, amount in sorted(sales_by_day.items())
        ]

        return {
            "business_id": company.id,
            "business_name": company.name,
            "currency": company.currency_id.name or "INR",
            "user_id": user.id,
            "user_name": user.name,
            "total_sales": round(total_sales, 2),
            "total_orders": total_orders,
            "average_order_value": average_order_value,
            "total_products": total_products,
            "total_employees": total_employees,
            "total_visits": 0,
            "top_products": top_products,
            "sales_chart": sales_chart,
            "visits_chart": [],
            "employees": employees,
        }