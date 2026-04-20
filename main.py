"""Main entry point for VulnAutomate."""

import sys
import argparse
import logging
from pathlib import Path

from VulnAutomate.pipeline import VulnAutomatePipeline
from VulnAutomate.utils.config import ConfigLoader
from VulnAutomate.utils.logging_setup import setup_logging


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="VulnAutomate - AI-powered vulnerability automation"
    )
    parser.add_argument(
        "report",
        help="Path to Prisma vulnerability report (Excel or CSV)"
    )
    parser.add_argument(
        "-c", "--config",
        help="Path to VulnAutomate config file (JSON)"
    )
    parser.add_argument(
        "-l", "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level"
    )

    args = parser.parse_args()

    # Validate report file
    report_path = Path(args.report)
    if not report_path.exists():
        print(f"Error: Report file not found: {args.report}")
        sys.exit(1)

    if not report_path.suffix.lower() in ['.xlsx', '.csv']:
        print(f"Error: Unsupported file format. Use .xlsx or .csv")
        sys.exit(1)

    # Load configuration
    try:
        config = ConfigLoader.from_env_or_file(args.config)
    except Exception as e:
        print(f"Error loading configuration: {e}")
        sys.exit(1)

    # Setup logging
    setup_logging(log_level=args.log_level)
    logger = logging.getLogger(__name__)

    logger.info("Starting VulnAutomate")
    logger.info(f"Report: {report_path}")
    logger.info(f"Config: {args.config or 'environment variables'}")

    # Validate required configuration
    if not config.anthropic_api_key:
        logger.error("ANTHROPIC_API_KEY not set")
        sys.exit(1)

    try:
        # Initialize and run pipeline
        pipeline = VulnAutomatePipeline(config)
        results = pipeline.process_prisma_report(str(report_path))

        # Check for failures
        failed_count = len([r for r in results if r.status == "FAILED"])
        if failed_count > 0:
            logger.warning(f"{failed_count} findings failed to process")
            sys.exit(1)

        logger.info("Pipeline processing completed successfully")
        sys.exit(0)

    except Exception as e:
        logger.error(f"Pipeline processing failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
