"""Project-specific ETL exceptions."""


class ETLError(Exception):
    """Base class for ETL errors."""


class ExtractionError(ETLError):
    """Raised when dataset extraction fails."""


class DatasetValidationError(ETLError):
    """Raised when a dataframe fails technical validation."""


class DatabaseLoadError(ETLError):
    """Raised when loading data to the database fails."""


class UnsupportedFileFormatError(ExtractionError):
    """Raised when a source file extension is not supported."""
