# =============================================================
# report.py — Report Generator Class
# AWS Cloud Resource Cost Estimator
# Region: ap-south-1 (Mumbai)
# =============================================================
# OOP Concepts Used:
#   - Composition    : ReportGenerator HAS-A CostCalculator
#   - Encapsulation  : Private __calculator, controlled access
#   - __str__        : Full report as string
#   - __repr__       : Debug display
#   - __len__        : Number of resources in report
#   - Custom Exception: ReportSaveError on file write failure
# =============================================================

import os
from datetime import datetime
from exceptions import ReportSaveError


class ReportGenerator:
    """
    Formats and saves the cost report.
    Composition — ReportGenerator HAS-A CostCalculator.
    It doesn't calculate — it only formats and saves.
    Single Responsibility — one job only: reporting.
    """

    def __init__(self, calculator):
        # Encapsulation — private reference to calculator
        self.__calculator = calculator

   
    # DISPLAY REPORT ON SCREEN
   

    def display(self):
        """Prints the full cost report to the terminal."""
        print(self.__build_report())

   
    # SAVE REPORT TO FILE
   

    def save(self, filename=None):
        """
        Saves the report to a .txt file.
        If no filename given — auto-generates using timestamp.
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"aws_report_{timestamp}.txt"

        try:
            # Save in same folder as this script
            base_dir = os.path.dirname(os.path.abspath(__file__))
            full_path = os.path.join(base_dir, filename)

            with open(full_path, "w") as f:
                f.write(self.__build_report())

            print(f"\n  ✅ Report saved to: {full_path}")
            return full_path

        except OSError as e:
            raise ReportSaveError(filename, str(e))

   
    # BUILD THE REPORT STRING (private)
   

    def __build_report(self):
        """
        Private method — builds the full report string.
        Called by both display() and save().
        Private because outside world doesn't need to call this directly.
        """
        breakdown  = self.__calculator.get_breakdown()
        total      = self.__calculator.get_total()
        most_exp   = self.__calculator.get_most_expensive()
        count      = len(self.__calculator)
        generated  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Build report line by line
        lines = []

        # Header
        lines.append("=" * 65)
        lines.append("       AWS CLOUD RESOURCE COST ESTIMATOR — REPORT")
        lines.append("       Region : ap-south-1 (Mumbai)")
        lines.append(f"       Generated : {generated}")
        lines.append("=" * 65)

        # Resource breakdown
        lines.append("\n  RESOURCE BREAKDOWN")
        lines.append("  " + "-" * 62)

        for i, (service_name, cost, display_str) in enumerate(breakdown, 1):
            lines.append(f"  {i}. {display_str}")

        # Summary
        lines.append("\n  " + "-" * 62)
        lines.append(f"  Total Resources    : {count}")
        lines.append(f"  Most Expensive     : {most_exp.service_name} "
                     f"(${most_exp.calculate_cost():.4f})")
        lines.append("  " + "-" * 62)
        lines.append(f"  TOTAL COST         : ${total:.4f}")
        lines.append("  " + "=" * 62)

        # Footer
        lines.append("\n  Note: Prices based on AWS ap-south-1 On-Demand rates.")
        lines.append("  Actual costs may vary based on usage and billing cycle.")
        lines.append("\n" + "=" * 65)

        return "\n".join(lines)

   
    # DUNDER METHODS
   

    def __str__(self):
        """print(report) → shows the full report."""
        return self.__build_report()

    def __repr__(self):
        return (
            f"ReportGenerator("
            f"resources={len(self.__calculator)}, "
            f"total=${self.__calculator.get_total():.4f})"
        )

    def __len__(self):
        """len(report) → number of resources in the report."""
        return len(self.__calculator)