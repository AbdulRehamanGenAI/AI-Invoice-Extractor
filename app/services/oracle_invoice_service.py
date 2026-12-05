from app.db.oracle_connection import get_oracle_connection


def get_all_invoices():

    connection = None
    cursor = None

    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                I.INVOICE_ID,
                I.INVOICE_NUM,
                S.VENDOR_NAME,
                I.INVOICE_AMOUNT,
                I.INVOICE_STATUS,
                I.INVOICE_DATE
            FROM SYSTEM.AP_INVOICES_ALL I
            JOIN SYSTEM.AP_SUPPLIERS S
                ON I.VENDOR_ID = S.VENDOR_ID
            ORDER BY I.INVOICE_ID
        """

        cursor.execute(query)

        columns = [
            column[0].lower()
            for column in cursor.description
        ]

        rows = cursor.fetchall()

        invoices = [
            dict(zip(columns, row))
            for row in rows
        ]

        return invoices

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
            
            
def get_invoice_by_id(invoice_id: int):

    connection = None
    cursor = None

    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                I.INVOICE_ID,
                I.INVOICE_NUM,
                I.VENDOR_ID,
                S.VENDOR_NAME,
                I.INVOICE_AMOUNT,
                I.INVOICE_STATUS,
                I.INVOICE_DATE
            FROM SYSTEM.AP_INVOICES_ALL I
            JOIN SYSTEM.AP_SUPPLIERS S
                ON I.VENDOR_ID = S.VENDOR_ID
            WHERE I.INVOICE_ID = :invoice_id
        """

        cursor.execute(
            query,
            {"invoice_id": invoice_id}
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [
            column[0].lower()
            for column in cursor.description
        ]

        return dict(zip(columns, row))

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
            
            
            
def get_invoices_by_status(status: str):

    connection = None
    cursor = None

    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                I.INVOICE_ID,
                I.INVOICE_NUM,
                S.VENDOR_NAME,
                I.INVOICE_AMOUNT,
                I.INVOICE_STATUS,
                I.INVOICE_DATE
            FROM SYSTEM.AP_INVOICES_ALL I
            JOIN SYSTEM.AP_SUPPLIERS S
                ON I.VENDOR_ID = S.VENDOR_ID
            WHERE UPPER(I.INVOICE_STATUS) = UPPER(:status)
            ORDER BY I.INVOICE_ID
        """

        cursor.execute(
            query,
            {"status": status}
        )

        columns = [
            column[0].lower()
            for column in cursor.description
        ]

        rows = cursor.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
            

def get_vendor_by_id(vendor_id: int):

    connection = None
    cursor = None

    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                VENDOR_ID,
                VENDOR_NAME,
                EMAIL
            FROM SYSTEM.AP_SUPPLIERS
            WHERE VENDOR_ID = :vendor_id
        """

        cursor.execute(query, {"vendor_id": vendor_id})

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [
            column[0].lower()
            for column in cursor.description
        ]

        return dict(zip(columns, row))

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
            
            
def get_invoice_payment(invoice_id: int):

    connection = None
    cursor = None

    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                PAYMENT_ID,
                INVOICE_ID,
                PAYMENT_AMOUNT,
                PAYMENT_DATE
            FROM SYSTEM.AP_INVOICE_PAYMENTS
            WHERE INVOICE_ID = :invoice_id
        """

        cursor.execute(query, {"invoice_id": invoice_id})

        rows = cursor.fetchall()

        if not rows:
            return []

        columns = [
            column[0].lower()
            for column in cursor.description
        ]

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()
            
def get_vendor_outstanding_summary(vendor_id: int):

    connection = None
    cursor = None

    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        query = """
            SELECT
                S.VENDOR_ID,
                S.VENDOR_NAME,
                COUNT(I.INVOICE_ID) AS TOTAL_UNPAID_INVOICES,
                NVL(SUM(I.INVOICE_AMOUNT), 0) AS TOTAL_OUTSTANDING
            FROM SYSTEM.AP_SUPPLIERS S
            LEFT JOIN SYSTEM.AP_INVOICES_ALL I
                ON S.VENDOR_ID = I.VENDOR_ID
                AND UPPER(I.INVOICE_STATUS) = 'UNPAID'
            WHERE S.VENDOR_ID = :vendor_id
            GROUP BY
                S.VENDOR_ID,
                S.VENDOR_NAME
        """

        cursor.execute(query, {"vendor_id": vendor_id})

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [
            column[0].lower()
            for column in cursor.description
        ]

        return dict(zip(columns, row))

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()