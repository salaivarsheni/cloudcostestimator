
# resources.py — AWS Resource Classes
# AWS Cloud Resource Cost Estimator
# Region: ap-south-1 (Mumbai)

# OOP Concepts Used:
#   - Abstraction     : CloudResource is Abstract Base Class
#   - Inheritance     : All resources inherit CloudResource
#   - Polymorphism    : Every class has its own calculate_cost()
#   - Encapsulation   : Private __pricing data, @property access
#   - @classmethod    : load_pricing() loads JSON config
#   - @staticmethod   : validate_positive() shared utility
#   - super()         : Child constructors call parent __init__
#   - __str__         : Clean display for each resource
#   - __repr__        : Debug display for each resource
#   - Custom Exceptions: Raised on invalid input


import json
import os
from abc import ABC, abstractmethod

from exceptions import (
    InvalidInstanceTypeError,
    InvalidHoursError,
    InvalidStorageTypeError,
    NegativeStorageError,
    InvalidInvocationsError,
    InvalidMemorySizeError,
    InvalidDurationError,
    InvalidReadUnitsError,
    InvalidWriteUnitsError,
    NegativeValueError,
    PricingConfigError
)



# ABSTRACT BASE CLASS — CloudResource


class CloudResource(ABC):
    """
    Abstract base class for all AWS resources.
    Every subclass MUST implement calculate_cost().
    This enforces a contract — no resource can exist
    without a cost calculation method.
    """

    # Class variable — shared pricing data loaded once
    _pricing = None

    @classmethod
    def load_pricing(cls, filepath="pricing.json"):
        """
        Loads pricing.json once and stores in class variable.
        @classmethod — belongs to class, not instance.
        Called automatically when first resource is created.
        """
        if cls._pricing is None:
            try:
                base_dir = os.path.dirname(os.path.abspath(__file__))
                full_path = os.path.join(base_dir, filepath)
                with open(full_path, "r") as f:
                    cls._pricing = json.load(f)
            except FileNotFoundError:
                raise PricingConfigError(f"'{filepath}' not found.")
            except json.JSONDecodeError as e:
                raise PricingConfigError(f"Invalid JSON format — {e}")

    @staticmethod
    def validate_positive(value, field_name):
        """
        @staticmethod — utility method, no need for self or cls.
        Reused across all subclasses to validate positive numbers.
        """
        if value <= 0:
            raise NegativeValueError(field_name, value)

    def __init__(self, service_name):
        """
        Parent constructor — loads pricing and sets service name.
        Every child calls super().__init__() to trigger this.
        """
        CloudResource.load_pricing()
        self.service_name = service_name

    @abstractmethod
    def calculate_cost(self):
        """
        Abstract method — every subclass MUST implement this.
        This is Abstraction + Polymorphism working together.
        Same method name, different formula per resource.
        """
        pass

    @abstractmethod
    def __str__(self):
        """Every resource must define its own display format."""
        pass

    def __repr__(self):
        return f"{self.__class__.__name__}(service='{self.service_name}')"



# EC2 INSTANCE


class EC2Instance(CloudResource):
    """
    Represents an AWS EC2 virtual machine.
    Cost = instance_type_rate × hours_used
    """

    def __init__(self, instance_type, hours):
        super().__init__("EC2")

        # Encapsulation — private pricing data
        self.__pricing = self._pricing["ec2"]
        valid_types = [k for k in self.__pricing.keys() if k != "comment"]
        # Validation — raises custom exceptions on bad input
        if instance_type not in valid_types:
            raise InvalidInstanceTypeError(instance_type, valid_types)

        if hours <= 0 or hours > 744:
            raise InvalidHoursError(hours)

        self.instance_type = instance_type
        self.hours = hours

    def calculate_cost(self):
        """Polymorphism — EC2 specific cost formula."""
        rate = self.__pricing[self.instance_type]
        return round(rate * self.hours, 4)

    def __str__(self):
        return (
            f"EC2 Instance    | Type: {self.instance_type:<12} "
            f"| Hours: {self.hours:<6} "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"EC2Instance(type='{self.instance_type}', hours={self.hours})"



# S3 BUCKET


class S3Bucket(CloudResource):
    """
    Represents an AWS S3 storage bucket.
    Cost = storage_gb × rate_per_gb (based on storage class)
    """

    def __init__(self, storage_gb, storage_type="standard"):
        super().__init__("S3")

        self.__pricing = self._pricing["s3"]
        valid_types = [k for k in self.__pricing.keys() if k != "comment"]

        if storage_type not in valid_types:
            raise InvalidStorageTypeError(storage_type, valid_types)

        if storage_gb <= 0:
            raise NegativeStorageError(storage_gb)

        self.storage_gb = storage_gb
        self.storage_type = storage_type

    def calculate_cost(self):
        """Polymorphism — S3 specific cost formula."""
        rate = self.__pricing[self.storage_type]
        return round(rate * self.storage_gb, 4)

    def __str__(self):
        return (
            f"S3 Bucket       | Type: {self.storage_type:<12} "
            f"| Size: {self.storage_gb} GB      "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"S3Bucket(storage_gb={self.storage_gb}, type='{self.storage_type}')"



# RDS INSTANCE


class RDSInstance(CloudResource):
    """
    Represents an AWS RDS managed database instance.
    Cost = instance_type_rate × hours_used
    """

    def __init__(self, instance_type, hours):
        super().__init__("RDS")

        self.__pricing = self._pricing["rds"]
        valid_types = [k for k in self.__pricing.keys() if k != "comment"]

        if instance_type not in valid_types:
            raise InvalidInstanceTypeError(instance_type, valid_types)

        if hours <= 0 or hours > 744:
            raise InvalidHoursError(hours)

        self.instance_type = instance_type
        self.hours = hours

    def calculate_cost(self):
        """Polymorphism — RDS specific cost formula."""
        rate = self.__pricing[self.instance_type]
        return round(rate * self.hours, 4)

    def __str__(self):
        return (
            f"RDS Instance    | Type: {self.instance_type:<12} "
            f"| Hours: {self.hours:<6} "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"RDSInstance(type='{self.instance_type}', hours={self.hours})"



# LAMBDA FUNCTION


class LambdaFunction(CloudResource):
    """
    Represents an AWS Lambda serverless function.
    Cost = (invocations / 1M × request_rate)
         + (invocations × duration_ms/1000 × memory_gb × gb_second_rate)
    """

    def __init__(self, invocations, memory_mb, duration_ms):
        super().__init__("Lambda")

        self.__pricing = self._pricing["lambda"]

        # Validate invocations
        if invocations <= 0:
            raise InvalidInvocationsError(invocations)

        # Validate memory (AWS allows 128MB to 10240MB)
        if memory_mb < 128 or memory_mb > 10240:
            raise InvalidMemorySizeError(memory_mb)

        # Validate duration
        if duration_ms <= 0:
            raise InvalidDurationError(duration_ms)

        self.invocations = invocations
        self.memory_mb = memory_mb
        self.duration_ms = duration_ms

    def calculate_cost(self):
        """
        Polymorphism — Lambda has a unique two-part pricing model:
        1. Request cost  = invocations / 1,000,000 × price_per_million
        2. Duration cost = invocations × (duration_s) × memory_gb × price_per_gb_second
        """
        p = self.__pricing

        # Part 1: Request cost
        request_cost = (self.invocations / 1_000_000) * p["price_per_million_requests"]

        # Part 2: Duration cost
        duration_seconds = self.duration_ms / 1000
        memory_gb = self.memory_mb / 1024
        duration_cost = (
            self.invocations
            * duration_seconds
            * memory_gb
            * p["price_per_gb_second"]
        )

        return round(request_cost + duration_cost, 4)

    def __str__(self):
        return (
            f"Lambda Function | Invocations: {self.invocations:<10} "
            f"| Memory: {self.memory_mb} MB "
            f"| Duration: {self.duration_ms} ms "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return (
            f"LambdaFunction(invocations={self.invocations}, "
            f"memory_mb={self.memory_mb}, duration_ms={self.duration_ms})"
        )



# CLOUDFRONT DISTRIBUTION


class CloudFrontDistribution(CloudResource):
    """
    Represents an AWS CloudFront CDN distribution.
    Cost = data_transferred_gb × price_per_gb
    """

    def __init__(self, data_gb):
        super().__init__("CloudFront")

        self.__pricing = self._pricing["cloudfront"]
        CloudResource.validate_positive(data_gb, "data_gb")

        self.data_gb = data_gb

    def calculate_cost(self):
        """Polymorphism — CloudFront cost formula."""
        rate = self.__pricing["price_per_gb_india"]
        return round(rate * self.data_gb, 4)

    def __str__(self):
        return (
            f"CloudFront      | Data: {self.data_gb} GB          "
            f"                  | Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"CloudFrontDistribution(data_gb={self.data_gb})"



# ROUTE 53


class Route53(CloudResource):
    """
    Represents AWS Route53 DNS service.
    Cost = (hosted_zones × rate_per_zone)
         + (dns_queries / 1M × rate_per_million)
    """

    def __init__(self, hosted_zones, dns_queries_millions):
        super().__init__("Route53")

        self.__pricing = self._pricing["route53"]

        CloudResource.validate_positive(hosted_zones, "hosted_zones")
        CloudResource.validate_positive(dns_queries_millions, "dns_queries_millions")

        self.hosted_zones = hosted_zones
        self.dns_queries_millions = dns_queries_millions

    def calculate_cost(self):
        """Polymorphism — Route53 two-part cost formula."""
        p = self.__pricing
        zone_cost  = self.hosted_zones * p["price_per_hosted_zone"]
        query_cost = self.dns_queries_millions * p["price_per_million_queries"]
        return round(zone_cost + query_cost, 4)

    def __str__(self):
        return (
            f"Route53         | Zones: {self.hosted_zones:<6} "
            f"| Queries: {self.dns_queries_millions}M         "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return (
            f"Route53(hosted_zones={self.hosted_zones}, "
            f"dns_queries_millions={self.dns_queries_millions})"
        )



# DYNAMODB TABLE


class DynamoDB(CloudResource):
    """
    Represents an AWS DynamoDB NoSQL table (on-demand mode).
    Cost = (reads / 1M × read_rate)
         + (writes / 1M × write_rate)
         + (storage_gb × storage_rate)
    """

    def __init__(self, read_units, write_units, storage_gb):
        super().__init__("DynamoDB")

        self.__pricing = self._pricing["dynamodb"]

        if read_units <= 0:
            raise InvalidReadUnitsError(read_units)

        if write_units <= 0:
            raise InvalidWriteUnitsError(write_units)

        CloudResource.validate_positive(storage_gb, "storage_gb")

        self.read_units  = read_units
        self.write_units = write_units
        self.storage_gb  = storage_gb

    def calculate_cost(self):
        """Polymorphism — DynamoDB three-part cost formula."""
        p = self.__pricing
        read_cost    = (self.read_units  / 1_000_000) * p["price_per_million_reads"]
        write_cost   = (self.write_units / 1_000_000) * p["price_per_million_writes"]
        storage_cost = self.storage_gb * p["price_per_gb_storage"]
        return round(read_cost + write_cost + storage_cost, 4)

    def __str__(self):
        return (
            f"DynamoDB        | Reads: {self.read_units:<8} "
            f"| Writes: {self.write_units:<8} "
            f"| Storage: {self.storage_gb} GB "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return (
            f"DynamoDB(reads={self.read_units}, "
            f"writes={self.write_units}, storage_gb={self.storage_gb})"
        )



# API GATEWAY


class APIGateway(CloudResource):
    """
    Represents AWS API Gateway (REST API).
    Cost = api_calls / 1M × price_per_million
    """

    def __init__(self, api_calls):
        super().__init__("API Gateway")

        self.__pricing = self._pricing["apigateway"]
        CloudResource.validate_positive(api_calls, "api_calls")

        self.api_calls = api_calls

    def calculate_cost(self):
        """Polymorphism — API Gateway cost formula."""
        rate = self.__pricing["price_per_million_calls"]
        return round((self.api_calls / 1_000_000) * rate, 4)

    def __str__(self):
        return (
            f"API Gateway     | Calls: {self.api_calls:<12} "
            f"                  | Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"APIGateway(api_calls={self.api_calls})"



# EKS CLUSTER


class EKSCluster(CloudResource):
    """
    Represents an AWS EKS Kubernetes cluster.
    Cost = cluster_hours × price_per_hour
    (Control plane cost only — worker nodes billed as EC2)
    """

    def __init__(self, cluster_hours):
        super().__init__("EKS")

        self.__pricing = self._pricing["eks"]

        if cluster_hours <= 0 or cluster_hours > 744:
            raise InvalidHoursError(cluster_hours)

        self.cluster_hours = cluster_hours

    def calculate_cost(self):
        """Polymorphism — EKS cost formula."""
        rate = self.__pricing["price_per_cluster_hour"]
        return round(rate * self.cluster_hours, 4)

    def __str__(self):
        return (
            f"EKS Cluster     | Hours: {self.cluster_hours:<6} "
            f"                        | Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"EKSCluster(cluster_hours={self.cluster_hours})"



# ELASTIC LOAD BALANCER


class ELB(CloudResource):
    """
    Represents AWS Application Load Balancer.
    Cost = (hours × price_per_hour)
         + (lcu_hours × price_per_lcu_hour)
    """

    def __init__(self, hours, lcu_hours):
        super().__init__("ELB")

        self.__pricing = self._pricing["elb"]

        if hours <= 0 or hours > 744:
            raise InvalidHoursError(hours)

        CloudResource.validate_positive(lcu_hours, "lcu_hours")

        self.hours     = hours
        self.lcu_hours = lcu_hours

    def calculate_cost(self):
        """Polymorphism — ELB two-part cost formula."""
        p = self.__pricing
        hour_cost = self.hours * p["price_per_hour"]
        lcu_cost  = self.lcu_hours * p["price_per_lcu_hour"]
        return round(hour_cost + lcu_cost, 4)

    def __str__(self):
        return (
            f"Load Balancer   | Hours: {self.hours:<6} "
            f"| LCU Hours: {self.lcu_hours:<6} "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"ELB(hours={self.hours}, lcu_hours={self.lcu_hours})"



# NAT GATEWAY


class NATGateway(CloudResource):
    """
    Represents an AWS NAT Gateway.
    Cost = (hours × price_per_hour)
         + (data_gb × price_per_gb)
    """

    def __init__(self, hours, data_gb):
        super().__init__("NAT Gateway")

        self.__pricing = self._pricing["natgateway"]

        if hours <= 0 or hours > 744:
            raise InvalidHoursError(hours)

        CloudResource.validate_positive(data_gb, "data_gb")

        self.hours   = hours
        self.data_gb = data_gb

    def calculate_cost(self):
        """Polymorphism — NAT Gateway two-part cost formula."""
        p = self.__pricing
        hour_cost = self.hours   * p["price_per_hour"]
        data_cost = self.data_gb * p["price_per_gb"]
        return round(hour_cost + data_cost, 4)

    def __str__(self):
        return (
            f"NAT Gateway     | Hours: {self.hours:<6} "
            f"| Data: {self.data_gb} GB           "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"NATGateway(hours={self.hours}, data_gb={self.data_gb})"



# VPC ENDPOINT


class VPCEndpoint(CloudResource):
    """
    Represents an AWS VPC Interface Endpoint.
    Cost = (hours × price_per_hour)
         + (data_gb × price_per_gb)
    """

    def __init__(self, hours, data_gb):
        super().__init__("VPC Endpoint")

        self.__pricing = self._pricing["vpcendpoint"]

        if hours <= 0 or hours > 744:
            raise InvalidHoursError(hours)

        CloudResource.validate_positive(data_gb, "data_gb")

        self.hours   = hours
        self.data_gb = data_gb

    def calculate_cost(self):
        """Polymorphism — VPC Endpoint two-part cost formula."""
        p = self.__pricing
        hour_cost = self.hours   * p["price_per_hour"]
        data_cost = self.data_gb * p["price_per_gb"]
        return round(hour_cost + data_cost, 4)

    def __str__(self):
        return (
            f"VPC Endpoint    | Hours: {self.hours:<6} "
            f"| Data: {self.data_gb} GB           "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"VPCEndpoint(hours={self.hours}, data_gb={self.data_gb})"



# VPN CONNECTION


class VPNConnection(CloudResource):
    """
    Represents an AWS Site-to-Site VPN Connection.
    Cost = (hours × price_per_hour)
         + (data_gb × price_per_gb)
    """

    def __init__(self, hours, data_gb):
        super().__init__("VPN Connection")

        self.__pricing = self._pricing["vpnconnection"]

        if hours <= 0 or hours > 744:
            raise InvalidHoursError(hours)

        CloudResource.validate_positive(data_gb, "data_gb")

        self.hours   = hours
        self.data_gb = data_gb

    def calculate_cost(self):
        """Polymorphism — VPN Connection two-part cost formula."""
        p = self.__pricing
        hour_cost = self.hours   * p["price_per_hour"]
        data_cost = self.data_gb * p["price_per_gb"]
        return round(hour_cost + data_cost, 4)

    def __str__(self):
        return (
            f"VPN Connection  | Hours: {self.hours:<6} "
            f"| Data: {self.data_gb} GB           "
            f"| Cost: ${self.calculate_cost():.4f}"
        )

    def __repr__(self):
        return f"VPNConnection(hours={self.hours}, data_gb={self.data_gb})"