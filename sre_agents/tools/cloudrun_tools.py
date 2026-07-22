"""Cloud Run tools."""


def get_cloud_run_execution(process_name: str, execution_id: str):
    """
    Retrieve Cloud Run execution details.
    """

    return {
        "process_name": process_name,
        "execution_id": execution_id,
        "status": "SUCCESS",
    }


def get_cloud_run_logs(process_name: str, execution_id: str):
    """
    Retrieve Cloud Run logs.
    """

    return {
        "process_name": process_name,
        "execution_id": execution_id,
        "logs": [],
    }