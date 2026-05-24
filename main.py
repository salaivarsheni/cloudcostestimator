# =============================================================
# main.py — CLI Menu
# AWS Cloud Resource Cost Estimator
# Region: ap-south-1 (Mumbai)
# =============================================================

from resources import (
    EC2Instance, S3Bucket, RDSInstance,
    LambdaFunction, CloudFrontDistribution,
    Route53, DynamoDB, APIGateway,
    EKSCluster, ELB, NATGateway,
    VPCEndpoint, VPNConnection
)
from calculator import CostCalculator
from report import ReportGenerator
from exceptions import (
    InvalidInstanceTypeError, InvalidHoursError,
    InvalidStorageTypeError, NegativeStorageError,
    InvalidInvocationsError, InvalidMemorySizeError,
    InvalidDurationError, InvalidReadUnitsError,
    InvalidWriteUnitsError, NegativeValueError,
    EmptyReportError, ReportSaveError, PricingConfigError
)


# =============================================================
# HELPER — get valid number from user
# =============================================================

def get_number(prompt, num_type=float):
    while True:
        try:
            return num_type(input(prompt))
        except ValueError:
            print("  Please enter a valid number.")


# =============================================================
# ADD RESOURCE FUNCTIONS
# =============================================================

def add_ec2(calc):
    print("\n--- Add EC2 Instance ---")
    print("  Types: t2.micro, t2.small, t2.medium, t2.large")
    print("         t3.micro, t3.small, t3.medium, t3.large")
    try:
        t = input("  Instance type: ").strip().lower()
        h = get_number("  Hours used (1-744): ", int)
        calc.add_resource(EC2Instance(t, h))
    except (InvalidInstanceTypeError, InvalidHoursError) as e:
        print(e)


def add_s3(calc):
    print("\n--- Add S3 Bucket ---")
    print("  Types: standard, infrequent, glacier")
    try:
        t  = input("  Storage type: ").strip().lower()
        gb = get_number("  Storage size (GB): ", float)
        calc.add_resource(S3Bucket(gb, t))
    except (InvalidStorageTypeError, NegativeStorageError) as e:
        print(e)


def add_rds(calc):
    print("\n--- Add RDS Instance ---")
    print("  Types: db.t2.micro, db.t2.small, db.t2.medium")
    print("         db.t3.micro, db.t3.small, db.t3.medium, db.t3.large")
    try:
        t = input("  Instance type: ").strip().lower()
        h = get_number("  Hours used (1-744): ", int)
        calc.add_resource(RDSInstance(t, h))
    except (InvalidInstanceTypeError, InvalidHoursError) as e:
        print(e)


def add_lambda(calc):
    print("\n--- Add Lambda Function ---")
    print("  Memory: 128 MB to 10240 MB")
    try:
        inv = get_number("  Invocations: ", int)
        mem = get_number("  Memory (MB): ", int)
        dur = get_number("  Duration per invocation (ms): ", float)
        calc.add_resource(LambdaFunction(inv, mem, dur))
    except (InvalidInvocationsError, InvalidMemorySizeError, InvalidDurationError) as e:
        print(e)


def add_cloudfront(calc):
    print("\n--- Add CloudFront ---")
    try:
        gb = get_number("  Data transferred (GB): ", float)
        calc.add_resource(CloudFrontDistribution(gb))
    except NegativeValueError as e:
        print(e)


def add_route53(calc):
    print("\n--- Add Route53 ---")
    try:
        zones   = get_number("  Hosted zones: ", int)
        queries = get_number("  DNS queries (millions): ", float)
        calc.add_resource(Route53(zones, queries))
    except NegativeValueError as e:
        print(e)


def add_dynamodb(calc):
    print("\n--- Add DynamoDB ---")
    try:
        reads  = get_number("  Read units: ", int)
        writes = get_number("  Write units: ", int)
        gb     = get_number("  Storage (GB): ", float)
        calc.add_resource(DynamoDB(reads, writes, gb))
    except (InvalidReadUnitsError, InvalidWriteUnitsError, NegativeValueError) as e:
        print(e)


def add_apigateway(calc):
    print("\n--- Add API Gateway ---")
    try:
        calls = get_number("  API calls: ", int)
        calc.add_resource(APIGateway(calls))
    except NegativeValueError as e:
        print(e)


def add_eks(calc):
    print("\n--- Add EKS Cluster ---")
    try:
        h = get_number("  Cluster hours (1-744): ", int)
        calc.add_resource(EKSCluster(h))
    except InvalidHoursError as e:
        print(e)


def add_elb(calc):
    print("\n--- Add Load Balancer ---")
    try:
        h   = get_number("  Hours used (1-744): ", int)
        lcu = get_number("  LCU hours: ", float)
        calc.add_resource(ELB(h, lcu))
    except (InvalidHoursError, NegativeValueError) as e:
        print(e)


def add_natgateway(calc):
    print("\n--- Add NAT Gateway ---")
    try:
        h  = get_number("  Hours used (1-744): ", int)
        gb = get_number("  Data processed (GB): ", float)
        calc.add_resource(NATGateway(h, gb))
    except (InvalidHoursError, NegativeValueError) as e:
        print(e)


def add_vpcendpoint(calc):
    print("\n--- Add VPC Endpoint ---")
    try:
        h  = get_number("  Hours used (1-744): ", int)
        gb = get_number("  Data processed (GB): ", float)
        calc.add_resource(VPCEndpoint(h, gb))
    except (InvalidHoursError, NegativeValueError) as e:
        print(e)


def add_vpnconnection(calc):
    print("\n--- Add VPN Connection ---")
    try:
        h  = get_number("  Hours used (1-744): ", int)
        gb = get_number("  Data transferred (GB): ", float)
        calc.add_resource(VPNConnection(h, gb))
    except (InvalidHoursError, NegativeValueError) as e:
        print(e)


# =============================================================
# SERVICE MENU
# =============================================================

def service_menu(calc):
    print("\n--- Select AWS Service ---")
    print("  1.  EC2          2.  S3           3.  RDS")
    print("  4.  Lambda       5.  CloudFront   6.  Route53")
    print("  7.  DynamoDB     8.  API Gateway  9.  EKS")
    print("  10. ELB          11. NAT Gateway  12. VPC Endpoint")
    print("  13. VPN          0.  Back")

    services = {
        "1": add_ec2,        "2": add_s3,
        "3": add_rds,        "4": add_lambda,
        "5": add_cloudfront, "6": add_route53,
        "7": add_dynamodb,   "8": add_apigateway,
        "9": add_eks,        "10": add_elb,
        "11": add_natgateway,"12": add_vpcendpoint,
        "13": add_vpnconnection
    }

    choice = input("\n  Choice: ").strip()

    if choice == "0":
        return
    elif choice in services:
        services[choice](calc)
    else:
        print("  Invalid choice.")


# =============================================================
# VIEW RESOURCES
# =============================================================

def view_resources(calc):
    print("\n--- Current Resources ---")
    resources = calc.get_resources()

    if not resources:
        print("  No resources added yet.")
        return

    for i, r in enumerate(resources, 1):
        print(f"  {i}. {r}")

    print(f"\n  Total: {len(calc)} resource(s)")


# =============================================================
# REMOVE RESOURCE
# =============================================================

def remove_resource(calc):
    print("\n--- Remove Resource ---")
    resources = calc.get_resources()

    if not resources:
        print("  No resources to remove.")
        return

    for i, r in enumerate(resources, 1):
        print(f"  {i}. {r.service_name}")

    index = get_number("\n  Enter number to remove: ", int)
    calc.remove_resource(index - 1)


# =============================================================
# GENERATE REPORT
# =============================================================

def generate_report(calc):
    print("\n--- Generate Report ---")
    try:
        report = ReportGenerator(calc)
        report.display()

        choice = input("\n  Save report? (y/n): ").strip().lower()
        if choice == "y":
            filename = input("  Filename (Enter for auto): ").strip()
            report.save(filename if filename else None)

    except EmptyReportError as e:
        print(e)
    except ReportSaveError as e:
        print(e)


# =============================================================
# MAIN
# =============================================================

def main():
    print("\n  AWS COST ESTIMATOR — ap-south-1 (Mumbai)")
    print("  ==========================================")

    try:
        calc = CostCalculator()

        while True:
            print("\n  1. Add Resource")
            print("  2. View Resources")
            print("  3. Remove Resource")
            print("  4. Generate Report")
            print("  5. Exit")

            choice = input("\n  Choice: ").strip()

            if choice == "1":
                service_menu(calc)
            elif choice == "2":
                view_resources(calc)
            elif choice == "3":
                remove_resource(calc)
            elif choice == "4":
                generate_report(calc)
            elif choice == "5":
                print("\n  Goodbye!\n")
                break
            else:
                print("  Invalid choice. Enter 1-5.")

    except PricingConfigError as e:
        print(e)
        print("  Make sure pricing.json is in the project folder.")


if __name__ == "__main__":
    main()