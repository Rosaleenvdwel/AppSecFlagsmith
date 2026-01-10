import logging
import tempfile
import os
import uuid

import boto3
from django.core.management import call_command

logger = logging.getLogger(__name__)


class OrganisationImporter:
    def __init__(self, s3_client=None, client=None):
        self._s3_client = s3_client or boto3.client("s3")
        
    def import_organisation(self, s3_bucket: str, s3_key: str) -> None:
        
        logger.info("Starting organisation import.")
        obj = self._s3_client.get_object(Bucket=s3_bucket, Key=s3_key)
        # tempfile with automatic cleanup
        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=".json",
            delete=False  # Automatically deleted when closed
        ) as f:
            logger.debug("Writing file to %s", f.name)
            f.write(obj["Body"].read().decode("utf-8"))
            f.flush()  # Ensure data is written
            logger.debug("Calling loaddata")
            call_command("loaddata", f.name, format="json")
            logger.info("Organisation data loaded")
        # File is automatically deleted here
        logger.info("Temp file deleted.")