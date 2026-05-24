# EC2 Exceptions


class InvalidInstanceTypeError(Exception):
    """Raised when an invalid EC2 or RDS instance type is entered."""
    def __init__(self, instance_type, valid_types):
        self.instance_type = instance_type
        self.valid_types = valid_types
        message = (
            f"\n  [EC2 ERROR] Invalid instance type: '{instance_type}'"
            f"\n  Valid types are: {valid_types}"
        )
        super().__init__(message)


class InvalidHoursError(Exception):
    """Raised when hours entered are out of valid range (1-744)."""
    def __init__(self, hours):
        self.hours = hours
        message = (
            f"\n  [HOURS ERROR] Invalid hours: '{hours}'"
            f"\n  Hours must be between 1 and 744 (max hours in a month)."
        )
        super().__init__(message)



# S3 Exceptions


class InvalidStorageTypeError(Exception):
    """Raised when an invalid S3 storage class is entered."""
    def __init__(self, storage_type, valid_types):
        self.storage_type = storage_type
        self.valid_types = valid_types
        message = (
            f"\n  [S3 ERROR] Invalid storage type: '{storage_type}'"
            f"\n  Valid storage classes are: {valid_types}"
        )
        super().__init__(message)


class NegativeStorageError(Exception):
    """Raised when storage size entered is zero or negative."""
    def __init__(self, size):
        self.size = size
        message = (
            f"\n  [S3 ERROR] Invalid storage size: '{size} GB'"
            f"\n  Storage size must be greater than 0."
        )
        super().__init__(message)



# Lambda Exceptions


class InvalidInvocationsError(Exception):
    """Raised when Lambda invocation count is zero or negative."""
    def __init__(self, invocations):
        self.invocations = invocations
        message = (
            f"\n  [LAMBDA ERROR] Invalid invocations: '{invocations}'"
            f"\n  Invocation count must be greater than 0."
        )
        super().__init__(message)


class InvalidMemorySizeError(Exception):
    """Raised when Lambda memory size is outside 128MB - 10240MB range."""
    def __init__(self, memory):
        self.memory = memory
        message = (
            f"\n  [LAMBDA ERROR] Invalid memory size: '{memory} MB'"
            f"\n  Memory must be between 128 MB and 10240 MB."
        )
        super().__init__(message)


class InvalidDurationError(Exception):
    """Raised when Lambda duration is zero or negative."""
    def __init__(self, duration):
        self.duration = duration
        message = (
            f"\n  [LAMBDA ERROR] Invalid duration: '{duration} ms'"
            f"\n  Duration must be greater than 0."
        )
        super().__init__(message)



# DynamoDB Exceptions


class InvalidReadUnitsError(Exception):
    """Raised when DynamoDB read units entered are zero or negative."""
    def __init__(self, reads):
        self.reads = reads
        message = (
            f"\n  [DYNAMODB ERROR] Invalid read units: '{reads}'"
            f"\n  Read units must be greater than 0."
        )
        super().__init__(message)


class InvalidWriteUnitsError(Exception):
    """Raised when DynamoDB write units entered are zero or negative."""
    def __init__(self, writes):
        self.writes = writes
        message = (
            f"\n  [DYNAMODB ERROR] Invalid write units: '{writes}'"
            f"\n  Write units must be greater than 0."
        )
        super().__init__(message)



# General / Shared Exceptions


class InvalidInputError(Exception):
    """Raised when user enters a non-numeric or empty value."""
    def __init__(self, field, value):
        self.field = field
        self.value = value
        message = (
            f"\n  [INPUT ERROR] Invalid value for '{field}': '{value}'"
            f"\n  Please enter a valid positive number."
        )
        super().__init__(message)


class NegativeValueError(Exception):
    """Raised when any numeric input is negative."""
    def __init__(self, field, value):
        self.field = field
        self.value = value
        message = (
            f"\n  [VALUE ERROR] '{field}' cannot be negative: '{value}'"
            f"\n  Please enter a value greater than 0."
        )
        super().__init__(message)


class EmptyReportError(Exception):
    """Raised when user tries to generate a report with no resources added."""
    def __init__(self):
        message = (
            f"\n  [REPORT ERROR] No resources added yet."
            f"\n  Please add at least one AWS resource before generating a report."
        )
        super().__init__(message)


class ReportSaveError(Exception):
    """Raised when report file cannot be saved to disk."""
    def __init__(self, filename, reason):
        self.filename = filename
        self.reason = reason
        message = (
            f"\n  [REPORT ERROR] Could not save report to '{filename}'"
            f"\n  Reason: {reason}"
        )
        super().__init__(message)


class PricingConfigError(Exception):
    """Raised when pricing.json cannot be loaded or is missing keys."""
    def __init__(self, reason):
        self.reason = reason
        message = (
            f"\n  [CONFIG ERROR] Failed to load pricing configuration."
            f"\n  Reason: {reason}"
            f"\n  Make sure pricing.json exists in the project folder."
        )
        super().__init__(message)