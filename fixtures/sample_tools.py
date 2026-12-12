def query_database(sql_query: str, limit: int = 10, include_metadata: bool = False) -> str:
    """
    Executes a read-only SQL query against the enterprise data warehouse.

    :param sql_query: The standard SQL SELECT query to execute.
    :param limit: Maximum number of rows to return.
    :param include_metadata: Whether to return column types and row counts.
    """
    pass

def send_notification(recipient_email: str, message: str, tags: list[str]) -> bool:
    """
    Sends an urgent email notification to an internal stakeholder.
    
    :param recipient_email: Valid email address of the receiver.
    :param message: Plain text body of the notification.
    """
    pass
