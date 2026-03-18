from celery import shared_task
from .services import ETLPipeline
import logging

logger = logging.getLogger(__name__)

@shared_task
def run_etl_task(data_source_id):
    logger.info(f"Starting background ETL for data source {data_source_id}")
    try:
        pipeline = ETLPipeline(data_source_id)
        table_name = pipeline.run()
        logger.info(f"Successfully completed background ETL. Table: {table_name}")
        return f"Success: {table_name}"
    except Exception as e:
        logger.error(f"Error in background ETL: {str(e)}")
        return f"Error: {str(e)}"
