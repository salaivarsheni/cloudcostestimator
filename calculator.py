# =============================================================
# calculator.py — Cost Calculator Class
# AWS Cloud Resource Cost Estimator
# Region: ap-south-1 (Mumbai)
# =============================================================
# OOP Concepts Used:
#   - Encapsulation  : Private __resources list
#   - Composition    : CostCalculator HAS-A list of CloudResources
#   - Polymorphism   : calculate_cost() called on any resource type
#   - Duck Typing    : Works on any object that has calculate_cost()
#   - __len__        : len(calculator) returns resource count
#   - __str__        : Clean summary display
#   - __repr__       : Debug display
#   - __add__        : Merge two calculators with +
#   - __iadd__       : Merge two calculators with +=
#   - Custom Exception: EmptyReportError when no resources added
# =============================================================

from exceptions import EmptyReportError


class CostCalculator:
    """
    Aggregates multiple AWS resources and calculates total cost.

    Composition — CostCalculator HAS-A list of CloudResource objects.
    It doesn't inherit CloudResource — it USES them.

    Duck Typing — doesn't care what TYPE of resource is added.
    As long as the object has calculate_cost() — it works.
    """

    def __init__(self):
        # Encapsulation — private list, controlled via methods
        self.__resources = []

    
    # ADD RESOURCE
    

    def add_resource(self, resource):
        """
        Adds any CloudResource to the calculator.
        Duck Typing — works for EC2, S3, RDS, Lambda — any resource.
        No type checking — if it has calculate_cost(), it works.
        """
        self.__resources.append(resource)
        print(f"  ✅ Added: {resource.service_name}")

    
    # REMOVE RESOURCE
    

    def remove_resource(self, index):
        """
        Removes a resource by its index position.
        Validates index before removing.
        """
        if index < 0 or index >= len(self.__resources):
            print(f"  ❌ Invalid index: {index}. "
                  f"Valid range: 0 to {len(self.__resources) - 1}")
            return
        removed = self.__resources.pop(index)
        print(f"  🗑️  Removed: {removed.service_name}")

    
    # VIEW ALL RESOURCES
    

    def get_resources(self):
        """
        Returns the private resource list.
        Controlled access — Encapsulation.
        """
        return self.__resources

    
    # CALCULATE INDIVIDUAL COSTS
    

    def get_breakdown(self):
        """
        Returns a list of (service_name, cost) tuples.
        Polymorphism — calls calculate_cost() on every resource.
        Each resource type computes it differently — same method call.
        """
        if not self.__resources:
            raise EmptyReportError()

        breakdown = []
        for resource in self.__resources:
            cost = resource.calculate_cost()   # Polymorphism here
            breakdown.append((resource.service_name, cost, str(resource)))
        return breakdown

    
    # CALCULATE TOTAL COST
    

    def get_total(self):
        """
        Sums up cost of all resources.
        Raises EmptyReportError if no resources added yet.
        """
        if not self.__resources:
            raise EmptyReportError()

        total = sum(
            resource.calculate_cost()
            for resource in self.__resources
        )
        return round(total, 4)

    
    # MOST EXPENSIVE RESOURCE
    

   def get_most_expensive(self):
    if not self.__resources:
        raise EmptyReportError()

    most_expensive = self.__resources[0]  # assume first is biggest

    for resource in self.__resources:
        if resource.calculate_cost() > most_expensive.calculate_cost():
            most_expensive = resource   # update if found bigger

    return most_expensive
    
    # COST BY SERVICE NAME
    

   def get_cost_by_service(self, service_name):
    total = 0.0
    found = False

    for resource in self.__resources:
        if resource.service_name.lower() == service_name.lower():
            total += resource.calculate_cost()
            found = True

    if not found:
        print(f"  ⚠️  No '{service_name}' resources found.")
        return 0.0

    return round(total, 4)
    
    # DUNDER METHODS
    

    def __len__(self):
        """
        len(calculator) → returns number of resources added.
        Example: len(calc) → 5
        """
        return len(self.__resources)

    def __str__(self):
        """
        Clean summary when you print(calculator).
        Shows resource count + total cost.
        """
        if not self.__resources:
            return "CostCalculator | No resources added yet."

        try:
            total = self.get_total()
            return (
                f"CostCalculator | "
                f"Resources: {len(self.__resources)} | "
                f"Total Cost: ${total:.4f}"
            )
        except EmptyReportError:
            return "CostCalculator | Empty"

    def __repr__(self):
        """Debug display — shows all resource repr strings."""
        resource_reprs = [repr(r) for r in self.__resources]
        return f"CostCalculator(resources={resource_reprs})"

    def __add__(self, other):
    if not isinstance(other, CostCalculator):
        return NotImplemented

    merged = CostCalculator()

    for resource in self.__resources:
        merged.__resources.append(resource)

    for resource in other.__resources:
        merged.__resources.append(resource)

    return merged

    def __iadd__(self, other):
    if not isinstance(other, CostCalculator):
        return NotImplemented

    for resource in other.__resources:
        self.__resources.append(resource)

    return self  # CRITICAL — always return self for +=