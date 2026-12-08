
# Predefined SQL templates.
# The LLM must never generate SQL directly.

SQL_TEMPLATES = {
    "orders_by_customer": """
        SELECT
            o.order_id,
            c.customer_name,
            o.product_name,
            o.amount,
            o.order_status
        FROM orders o
        JOIN customers c
            ON o.customer_id = c.customer_id
        WHERE o.customer_id = %s;
    """,

    "leave_balance": """
        SELECT
            e.employee_id,
            e.employee_name,
            e.total_leave,
            COALESCE(
                SUM(l.leave_days) FILTER (
                    WHERE l.leave_status = 'Approved'
                ), 0
            ) AS used_leave,
            e.total_leave - COALESCE(
                SUM(l.leave_days) FILTER (
                    WHERE l.leave_status = 'Approved'
                ), 0
            ) AS remaining_leave
        FROM employees e
        LEFT JOIN leaves l
            ON e.employee_id = l.employee_id
        WHERE e.employee_id = %s
        GROUP BY e.employee_id, e.employee_name, e.total_leave;
    """,

    "open_tickets": """
        SELECT
            ticket_id,
            customer_id,
            subject,
            status
        FROM support_tickets
        WHERE status = %s;
    """
}
