from typing import Any, Dict


def success_response(data: Any) -> Dict[str, Any]:
    """
    Wrap successful response data in standardized format.
    
    Args:
        data: The response data to wrap
        
    Returns:
        Dictionary with data wrapped in {"data": ...} format
    """
    return {"data": data}
