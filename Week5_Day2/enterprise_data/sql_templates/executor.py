
from enterprise_data.database.connection import get_db_connection
from enterprise_data.sql_templates.templates import SQL_TEMPLATES


def validate_parameters(template_name, params):

    if template_name not in SQL_TEMPLATES:
        raise ValueError("Unknown SQL template")

    if not isinstance(params, dict):
        raise TypeError("Parameters must be a dictionary")

    if template_name == "orders_by_customer":
        customer_id = params.get("customer_id")

        if type(customer_id) is not int or customer_id <= 0:
            raise ValueError("customer_id must be a positive integer")

        return (customer_id,)

    elif template_name == "leave_balance":
        employee_id = params.get("employee_id")

        if type(employee_id) is not int or employee_id <= 0:
            raise ValueError("employee_id must be a positive integer")

        return (employee_id,)

    elif template_name == "open_tickets":
        status = params.get("status")

        allowed_statuses = ["Open", "In Progress"]

        if not isinstance(status, str) or status not in allowed_statuses:
            raise ValueError("Invalid ticket status")

        return (status,)


def execute_template(template_name, params):

    validated_params = validate_parameters(template_name, params)

    query = SQL_TEMPLATES[template_name]

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(query, validated_params)

        results = cursor.fetchall()

        columns = [description[0] for description in cursor.description]

        return [
            dict(zip(columns, row))
            for row in results
        ]

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":

    print("Orders by customer:")
    print(
        execute_template(
            "orders_by_customer",
            {"customer_id": 1}
        )
    )

    print("\nEmployee leave balance:")
    print(
        execute_template(
            "leave_balance",
            {"employee_id": 1}
        )
    )

    print("\nOpen tickets:")
    print(
        execute_template(
            "open_tickets",
            {"status": "Open"}
        )
    )

    # SQL Injection Test
    print("\nSQL Injection Test:")

    try:
        execute_template(
            "orders_by_customer",
            {"customer_id": "1; DROP TABLE orders;"}
        )

    except (ValueError, TypeError) as error:
        print("Attack blocked:", error)
