"""Log parsing tools."""

import os
import logging
from .report_tools import analyze_log_with_gemini

# Configure logger for this module
logger = logging.getLogger(__name__)


def summarize_logs():
    """
    Analyze Cloud Run logs using Gemini and generate an HTML report.
    """
    logger.info("Executing summarize_logs tool...")
    
    try:
        # Call the underlying analysis function
        report = analyze_log_with_gemini()
        
        logger.info("Successfully generated HTML report using analyze_log_with_gemini.")
        return report
        
    except Exception as e:
        logger.error(
            f"Error occurred while executing summarize_logs: {str(e)}", 
            exc_info=True
        )
        raise
